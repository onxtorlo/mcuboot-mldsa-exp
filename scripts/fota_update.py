#!/usr/bin/env python3
"""Drive the full update chain on the board through the update agent (MCUmgr SMP over UART).

  upload  -> img_mgmt writes slot1 (agent pre-check hook may refuse chunks)
  test    -> image state write: slot1 pending (boot_request_upgrade)
  reset   -> os_mgmt reset; MCUboot validates (+ decrypts) and swaps, or refuses
  capture -> console log of the next boot; the new image confirms itself or not

usage: scripts/fota_update.py <image.bin> [--port /dev/ttyACM0] [--no-test] [--no-reset]
                              [--upgrade-flag] [--capture 12] [--reboots 1] [--json out.json]
  --upgrade-flag  set the client-side "upgrade" field (img_mgmt's own downgrade check)
  --reboots N     after the first boot, reset N-1 more times (shows revert / confirm)

Result (stdout, and --json): stage reached and verdict:
  agent_reject   the agent refused the upload or the test request (rc / group / rsn)
  boot_reject    uploaded and marked, but the old image still runs after the reset
  accepted       the new image runs (banner tag differs from the one before)
"""
import argparse
import asyncio
import hashlib
import json
import re
import sys
import time

import serial
from smpclient import SMPClient
from smpclient.generics import error, success
from smpclient.requests.image_management import ImageStatesRead, ImageStatesWrite
from smpclient.requests.os_management import ResetWrite
from smpclient.transport.serial import SMPSerialTransport

BANNER = re.compile(r"\[([^\]]+)\] Hello World!")

# Zephyr img_mgmt adds "off" to the error reply when an upload check hook refuses a chunk
# ({"err": {"group": 1, "rc": N}, "off": 0}); the smp models forbid extra fields and would
# reject the frame instead of reporting the error
import smp.image_management as _smpimg  # noqa: E402
for _c in (_smpimg.ImageManagementErrorV2, _smpimg.ImageManagementErrorV1):
    _c.model_config["extra"] = "ignore"
    _c.model_rebuild(force=True)


def image_hash(data):
    """SHA256 TLV of an MCUboot image (the hash img_mgmt uses to name an image)."""
    import struct

    hdr_size, prot = struct.unpack_from("<HH", data, 8)
    img_size = struct.unpack_from("<I", data, 12)[0]
    off = hdr_size + img_size
    for _ in range(2):
        magic, tot = struct.unpack_from("<HH", data, off)
        p = off + 4
        while p < off + tot:
            t, ln = struct.unpack_from("<HH", data, p)
            if t == 0x10:
                return bytes(data[p + 4:p + 4 + ln])
            p += 4 + ln
        off += tot
    return hashlib.sha256(bytes(data[:hdr_size + img_size + prot])).digest()


def describe(resp):
    d = resp.model_dump() if hasattr(resp, "model_dump") else {"resp": str(resp)}
    d.pop("header", None)
    return d


def capture(port, seconds, reset=False):
    """Read the console for `seconds` (optionally resetting with a DTR-less SMP-free method)."""
    out = []
    with serial.Serial(port, 115200, timeout=0.2) as s:
        end = time.time() + seconds
        while time.time() < end:
            line = s.readline()
            if line:
                out.append(line.decode(errors="replace").rstrip())
    return out


async def smp_steps(args, data, result):
    async with SMPClient(SMPSerialTransport(), args.port, timeout_s=10) as client:
        before = await client.request(ImageStatesRead())
        result["states_before"] = describe(before)
        try:
            async for off in client.upload(data, upgrade=args.upgrade_flag, use_sha=True):
                result["uploaded"] = off
        except Exception as e:  # SMPUploadError carries the error response
            result["stage"] = "agent_reject"
            result["step"] = "upload"
            result["error"] = repr(e)
            m = re.search(r"rc=<(\w+)\.(\w+): (\d+)>", repr(e))
            if m:
                result["agent_error"] = f"{m.group(1)}.{m.group(2)} ({m.group(3)})"
            return
        if args.no_test:
            result["stage"] = "uploaded"
            return
        resp = await client.request(ImageStatesWrite(hash=image_hash(data), confirm=args.confirm))
        if error(resp):
            result["stage"] = "agent_reject"
            result["step"] = "test"
            result["error"] = describe(resp)
            return
        result["states_after"] = describe(resp)
        if args.no_reset:
            result["stage"] = "marked"
            return
        resp = await client.request(ResetWrite())
        result["reset"] = "ok" if success(resp) else describe(resp)
        result["stage"] = "reset"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("--port", default="/dev/ttyACM0")
    ap.add_argument("--no-test", action="store_true")
    ap.add_argument("--no-reset", action="store_true")
    ap.add_argument("--upgrade-flag", action="store_true")
    ap.add_argument("--confirm", action="store_true", help="mark slot1 permanent instead of test")
    ap.add_argument("--capture", type=float, default=12.0)
    ap.add_argument("--reboots", type=int, default=1)
    ap.add_argument("--before-tag", default=None, help="tag running before the update")
    ap.add_argument("--json")
    args = ap.parse_args()

    data = open(args.image, "rb").read()
    result = {"image": args.image, "size": len(data), "stage": None}
    t0 = time.time()
    try:
        asyncio.run(smp_steps(args, data, result))
    except Exception as e:
        result.setdefault("stage", None)
        result["exception"] = repr(e)
    result["smp_seconds"] = round(time.time() - t0, 1)

    logs = []
    if result["stage"] == "reset":
        logs.append(capture(args.port, args.capture))
        # further resets: openocd reset keeps the serial port free for capture
        for _ in range(args.reboots - 1):
            import subprocess

            subprocess.run(["openocd", "-f", "interface/stlink.cfg", "-f", "target/stm32f4x.cfg",
                            "-c", "init; reset run; shutdown"], capture_output=True)
            logs.append(capture(args.port, args.capture))
        tags = [m.group(1) for log in logs for line in log for m in [BANNER.search(line)] if m]
        result["boot_tags"] = tags
        first = tags[0] if tags else None
        if first is None:
            result["verdict"] = "no_boot"
        elif args.before_tag is not None and first == args.before_tag:
            result["verdict"] = "boot_reject"
        else:
            result["verdict"] = "accepted"
    else:
        result["verdict"] = result["stage"]
    result["logs"] = logs
    print(json.dumps({k: v for k, v in result.items() if k != "logs"}, indent=1, default=str))
    for i, log in enumerate(logs):
        print(f"--- boot {i + 1}")
        print("\n".join(log))
    if args.json:
        with open(args.json, "w") as f:
            json.dump(result, f, indent=1, default=str)


if __name__ == "__main__":
    sys.exit(main())
