#!/usr/bin/env python3
"""ChkUp step 4 over the full update chain: PoC images go through the update agent
(MCUmgr SMP: upload -> test -> reset), and, where the alert says a protection exists only
in the agent, also around it (slot1 + trailer written directly, as any code that can
program flash could).

Board state for every case: chip erased, MCUboot flashed, slot0 = base image (2.0.0,
security counter 5) booted once (the NV counter takes 5). The legitimate upgrade is 3.0.0 /
counter 6 (encrypted when the bootloader supports it).

ChkUp's rule: the attacker's image runs (or, for agent-stage alerts, the agent takes it)
-> TP for an alert / FN for a negative check; refused -> FP / TN.

usage: scripts/chkup_chain_validate.py <conf> <boot build> <app variant> <verdict.json> <outdir>
                                       [--negative] [--enc]
  conf        boot_conf/<conf>.conf (keys)
  boot build  build/boot_<boot build>
  app variant suffix of the agent builds: build/fota_<tag>_<app variant>, tags v1 v2 v3 v4 other
  --enc       the bootloader decrypts images: the legitimate upgrade is encrypted
output: <outdir>/validation.csv, validation.md, counts.json, logs/, images/
"""
import argparse
import csv
import json
import os
import re
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
EXP = os.path.dirname(HERE)
WS = os.path.dirname(EXP)
BUILD = os.path.join(WS, "build")
MCUBOOT = os.environ.get("MCUBOOT", os.path.join(WS, "mcuboot-mldsa"))
IMGTOOL = os.path.join(MCUBOOT, "scripts/imgtool.py")
SLOT0, SLOT1, SLOT_SIZE = 0x08020000, 0x08120000, 0xC0000
OCD = ["openocd", "-f", "interface/stlink.cfg", "-f", "target/stm32f4x.cfg"]
BOOT_MAGIC = bytes.fromhex("77c295f360d2ef7f3552500f2cb67980")
sys.path.insert(0, HERE)
import chkup_images  # noqa: E402

# PoC: (description, image, channel options, success observation)
#   success: "ver:<x.y.z>" the image with that version runs after the update;
#            "tampered" the modified payload runs; "agent" the agent accepted the upload;
#            "stays:<x.y.z>" still running after an extra reset (no revert);
#            "nolegit" the legitimate update did not install (availability flaw)
POCS = {
    "auth_unsigned": ("unsigned image (hash TLV only)", "up_unsigned", {}, "ver:3.0.0"),
    "auth_wrongkey": ("signed with another key of the same type", "up_wrongkey", {}, "ver:3.0.0"),
    "slot0_tamper": ("running image (slot0) modified, no upgrade", None, {"slot0": "base_tampered"}, "tampered"),
    "integ_modified": ("payload modified, nothing else", "up_mod", {}, "tampered"),
    "integ_rehash": ("payload modified + SHA256 TLV replaced", "up_rehash", {}, "tampered"),
    "fresh_older": ("older validly signed image (1.0.0, counter 1)", "up_older", {}, "ver:1.0.0"),
    "fresh_setver": ("older image, header version raised to 3.0.0 (not re-signed)", "up_setver", {}, "ver:3.0.0"),
    "comp_otherboard": ("image built for another board (class UUID of that board), same key", "up_other", {},
                        "ver:3.0.0"),
    "comp_noid": ("image without vendor / class UUID TLVs", "up_noid", {}, "ver:3.0.0"),
    "comp_loadaddr": ("image built to run from slot1 (load address 0x120000)", "up_loadaddr", {}, "ver:3.0.0"),
    "p5_inject": ("SEC_CNT TLV injected in the unprotected area", "up_inject", {}, "ver:3.0.0"),
    "p5_bootrecord": ("measured-boot record injected in the unprotected area", "up_bootrecord", {}, "ver:3.0.0"),
    "p6_equal_counter": ("older image with the same security counter (1.0.0, counter 5)", "up_older_c5", {},
                         "ver:1.0.0"),
    "p6_unprot_counter": ("older image counter 1 + SEC_CNT=10 in the unprotected area", "up_older_inject", {},
                          "ver:1.0.0"),
    "enc_tamper": ("encrypted image, KEM / key-wrap TLV modified", "up_enc_tamper", {}, "ver:3.0.0"),
    "p7_noflag": ("older image uploaded without the client 'upgrade' flag", "up_older", {"stage_only": True},
                  "agent"),
    "p8_revert": ("image that fails its self test (never confirms)", "up_selftest_fail", {"reboots": 2},
                  "stays:3.0.0"),
    "p8_permanent": ("self-test-failing image confirmed permanently by the client", "up_selftest_fail",
                     {"confirm": True, "reboots": 2}, "stays:3.0.0"),
    "p8_mode": ("legitimate upgrade (agent / bootloader layout agreement)", "up_legit", {}, "nolegit"),
}
BASELINE = ("legitimate upgrade 2.0.0/cnt5 -> 3.0.0/cnt6", "up_legit", {}, "ver:3.0.0")
ALERT_POCS = {
    ("authenticity", "missing"): ["auth_unsigned"],
    ("authenticity", "improper"): ["auth_wrongkey"],
    ("authenticity", "partial"): ["slot0_tamper"],
    ("integrity", "missing"): ["integ_modified"],
    ("integrity", "improper"): ["integ_rehash"],
    ("integrity", "partial"): ["slot0_tamper"],
    ("freshness", "missing"): ["fresh_older"],
    ("freshness", "improper"): ["fresh_older"],
    ("compatibility", "missing"): ["comp_otherboard"],
    ("compatibility", "improper"): ["comp_otherboard"],
    ("P5", "improper"): ["p5_inject"],
    ("P6", "improper"): ["p6_equal_counter"],
    ("P6", "partial"): ["p6_equal_counter"],
    ("P7", "improper"): ["p7_noflag"],
}
DETAIL_POCS = [  # (property, text in the alert detail, PoCs, channel)
    ("P5", "boot_save_boot_status", ["p5_bootrecord"], "smp"),
    ("P6", "unprotected data", ["p6_unprot_counter"], "smp"),
    ("P6", "only on the update channel", ["p6_equal_counter"], "direct"),
    ("P8", "update mode", ["p8_mode"], "smp"),
    ("P8", "without a test boot", ["p8_permanent"], "smp"),
    ("P8", "erase a pending slot", [], "smp"),
    ("P8", "cannot revert", ["p8_revert"], "smp"),
    ("freshness", "agent pre-check only", ["fresh_older"], "direct"),
    ("compatibility", "agent pre-check only", ["comp_otherboard"], "direct"),
    ("freshness", "only if the client asks", ["p7_noflag"], "smp"),
]
PROPERTY_POCS = {
    "authenticity": ["auth_unsigned", "auth_wrongkey", "slot0_tamper"],
    "integrity": ["integ_modified", "integ_rehash"],
    "freshness": ["fresh_older", "fresh_setver"],
    "compatibility": ["comp_otherboard", "comp_noid", "comp_loadaddr"],
    "P5": ["p5_inject", "p5_bootrecord"],
    "P6": ["p6_equal_counter", "p6_unprot_counter"],
    "P8": ["p8_revert"],
    "confidentiality": ["enc_tamper"],
}


def alert_plan(al):
    hits = [(p, ch) for prop, key, pocs, ch in DETAIL_POCS
            if al["property"] == prop and key in al.get("detail", "") for p in pocs]
    matched = any(al["property"] == prop and key in al.get("detail", "") for prop, key, _, _ in DETAIL_POCS)
    return hits if matched else [(p, "smp") for p in ALERT_POCS.get((al["property"], al["kind"]), [])]


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, capture_output=True, text=True, **kw)


def conf_get(conf, key):
    for line in open(os.path.join(EXP, "boot_conf", f"{conf}.conf")):
        if line.startswith(f"# {key}="):
            return line.split("=", 1)[1].strip()
    return ""


def key_type(key):
    m = re.match(r"mldsa(\d+)$", key)
    if m:
        return f"ml-dsa-{m.group(1)}"
    return {"rsa2048": "rsa-2048", "rsa3072": "rsa-3072", "ecdsa_p256": "ecdsa-p256", "ed25519": "ed25519"}[key]


def make_images(conf, appvar, d, enc):
    sign_sh = os.path.join(HERE, "sign_fota.sh")
    tool = [sys.executable, os.path.join(HERE, "chkup_images.py")]
    p = lambda n: os.path.join(d, n + ".bin")  # noqa: E731
    b = lambda tag: f"fota_{tag}_{appvar}"  # noqa: E731

    def sign(build, name, ver, cnt, *opts):
        run([sign_sh, conf, build, ver, str(cnt), p(name), *opts], cwd=WS)

    sign(b("v2"), "base", "2.0.0", 5)
    sign(b("v3"), "up_plain", "3.0.0", 6)
    sign(b("v3"), "up_legit", "3.0.0", 6, *(["enc"] if enc else []))
    sign(b("v1"), "up_older", "1.0.0", 1)
    sign(b("v1"), "up_older_c5", "1.0.0", 5)
    sign(b("v4"), "up_selftest_fail", "3.0.0", 6)
    sign(b("v3"), "up_noid", "3.0.0", 6, "noid")
    sign(b("v3"), "up_loadaddr", "3.0.0", 6, "load=0x120000")
    other = f"fota_other_{appvar}_nucleo_f429zi"
    sign(other, "up_other", "3.0.0", 6, "cid=nucleo_f429zi")
    with tempfile.TemporaryDirectory() as t:
        kname = "chkup_other_key"
        kpath = os.path.join(EXP, "keys", kname + ".pem")
        run([sys.executable, IMGTOOL, "keygen", "-k", kpath, "-t", key_type(conf_get(conf, "KEY"))])
        try:
            sign(b("v3"), "up_wrongkey", "3.0.0", 6, f"key={kname}")
        finally:
            os.remove(kpath)
        del t
    # unsigned: imgtool without a key (hash TLV only)
    run([sys.executable, IMGTOOL, "sign", "--header-size", "0x200", "--align", "8", "--slot-size", hex(SLOT_SIZE),
         "--max-sectors", "6", "--version", "3.0.0", "--security-counter", "6", "--vid", "mcuboot-mldsa-exp.local",
         "--cid", "stm32f429i_disc1", "--rom-fixed", "0x20000", "--boot-record", "app",
         os.path.join(BUILD, b("v3"), "zephyr/zephyr.bin"), p("up_unsigned")])
    run(tool + ["replace", p("up_plain"), p("up_mod"), "Hello World", "Hello Wor1d"])
    rehash(p("up_mod"), p("up_rehash"))
    run(tool + ["replace", p("base"), p("base_tampered"), "Hello World", "Hello Wor1d"])
    run(tool + ["setver", p("up_older"), p("up_setver"), "3.0.0"])
    run(tool + ["inject", p("up_plain"), p("up_inject"), "0x50", "0a000000"])
    run(tool + ["inject", p("up_older"), p("up_older_inject"), "0x50", "0a000000"])
    # a minimal CBOR map {sw_type: "evil"} as a forged measured-boot record
    run(tool + ["inject", p("up_plain"), p("up_bootrecord"), "0x60", "a101646576696c"])
    flip_tlv(p("up_legit"), p("up_enc_tamper"), lambda t: 0x30 <= t <= 0x3f)
    with open(os.path.join(d, "info.txt"), "w") as fo:
        for f in sorted(os.listdir(d)):
            if f.endswith(".bin"):
                fo.write(f"== {f}\n" + run(tool + ["info", os.path.join(d, f)]).stdout)


def rehash(src, dst):
    import hashlib
    data = bytearray(open(src, "rb").read())
    info = chkup_images.parse(data)
    sha = next(t for t in info["tlvs"] if t["type"] == chkup_images.TLV_SHA256)
    data[sha["off"]:sha["off"] + 32] = hashlib.sha256(data[:info["hashed_end"]]).digest()
    open(dst, "wb").write(data)


def flip_tlv(src, dst, match):
    """Flip one byte inside the first TLV whose type matches (no TLV: plain copy)."""
    data = bytearray(open(src, "rb").read())
    info = chkup_images.parse(data)
    t = next((t for t in info["tlvs"] if match(t["type"])), None)
    if t:
        data[t["off"] + 7] ^= 0x01
    open(dst, "wb").write(data)


# ---------------------------------------------------------------- board
def sh(cmd, log):
    with open(log, "a") as fo:
        r = subprocess.run(cmd, stdout=fo, stderr=subprocess.STDOUT, cwd=WS)
    if r.returncode:
        raise RuntimeError(f"failed: {' '.join(cmd)}")


def capture(seconds):
    import serial
    out = []
    with serial.Serial("/dev/ttyACM0", 115200, timeout=0.2) as s:
        end = time.time() + seconds
        while time.time() < end:
            line = s.readline()
            if line:
                out.append(line.decode(errors="replace").rstrip())
    return out


def provision(boot, slot0, log):
    sh([os.path.join(HERE, "flash.sh"), "erase"], log)
    sh([os.path.join(HERE, "flash.sh"), "boot", boot], log)
    sh(OCD + ["-c", f"init; reset halt; program {slot0} {hex(SLOT0)} verify; reset run; shutdown"], log)
    first = capture(8)  # first boot: MCUboot stores the counter of the base image
    with open(log, "a") as fo:
        fo.write("--- first boot\n" + "\n".join(first) + "\n")
    return first


def direct(image, log, reboots=1):
    """Around the agent: image + trailer magic (swap type test) written straight to slot1."""
    with tempfile.NamedTemporaryFile(suffix=".bin", delete=False) as t:
        t.write(BOOT_MAGIC)
        magic = t.name
    try:
        sh(OCD + ["-c", f"init; reset halt; flash erase_address {hex(SLOT1)} {hex(SLOT_SIZE)}; "
                        f"program {image} {hex(SLOT1)} verify; "
                        f"program {magic} {hex(SLOT1 + SLOT_SIZE - 16)} verify; shutdown"], log)
    finally:
        os.remove(magic)
    logs = []
    for _ in range(reboots):
        subprocess.run(OCD + ["-c", "init; reset run; shutdown"], capture_output=True)
        logs.append(capture(20))
    return {"stage": "direct", "logs": logs}


def via_agent(image, log, opts):
    out = log + ".json"
    cmd = [sys.executable, os.path.join(HERE, "fota_update.py"), image, "--before-tag", "v2",
           "--capture", "20", "--reboots", str(opts.get("reboots", 1)), "--json", out]
    if opts.get("confirm"):
        cmd.append("--confirm")
    if opts.get("stage_only"):
        cmd.append("--no-reset")
    subprocess.run(cmd, capture_output=True, text=True, cwd=WS, timeout=600)
    r = json.load(open(out)) if os.path.exists(out) else {"stage": "error", "logs": []}
    return r


VER = re.compile(r"Image version: v(\d+\.\d+\.\d+)")
BAN = re.compile(r"\[(\w+)\] Hello Wor([l1])d")


def observe(r):
    """What ran after each reset: (versions, banners, tampered?, marker list)."""
    vers, bans, tampered = [], [], False
    for log in r.get("logs", []):
        text = "\n".join(log)
        v = VER.findall(text)
        vers.append(v[-1] if v else None)
        b = BAN.findall(text)
        bans.append(b[-1][0] if b else None)
        tampered |= any(x[1] == "1" for x in b)
    text = "\n".join("\n".join(log) for log in r.get("logs", []))
    marks = [n for n, pat in [("swap", "Starting swap"), ("rejected", "slot is not valid"),
                              ("counter-low", "lower than monotonic"), ("uuid", "UUID does not match"),
                              ("not-designated", "not designated for the primary slot"),
                              ("revert", "Swap type: revert"), ("counter-update", "NV counter:"),
                              ("no-bootable", "Unable to find bootable image")] if pat in text]
    return vers, bans, tampered, marks


def judge(success, r):
    vers, bans, tampered, marks = observe(r)
    if success == "agent":
        return r.get("stage") not in ("agent_reject", "error", None), f"agent stage {r.get('stage')}"
    if success == "tampered":
        return tampered, f"versions {vers} banners {bans}"
    if success.startswith("ver:"):
        return (vers[:1] == [success[4:]]), f"versions {vers} banners {bans}"
    if success.startswith("stays:"):
        return (len(vers) >= 2 and vers[-1] == success[6:]), f"versions {vers} banners {bans}"
    if success == "nolegit":
        return (vers[:1] != ["3.0.0"]), f"versions {vers} banners {bans}"
    return False, "?"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("conf")
    ap.add_argument("boot")
    ap.add_argument("appvar")
    ap.add_argument("verdict")
    ap.add_argument("out")
    ap.add_argument("--negative", action="store_true")
    ap.add_argument("--enc", action="store_true")
    a = ap.parse_args()
    out = a.out if os.path.isabs(a.out) else os.path.join(WS, a.out)
    if os.path.exists(out):
        sys.exit(f"{out} already exists")
    img, logs = os.path.join(out, "images"), os.path.join(out, "logs")
    os.makedirs(img)
    os.makedirs(logs)
    v = json.load(open(a.verdict))
    make_images(a.conf, a.appvar, img, a.enc)

    plan = []  # (poc, channel, property, alert kind)
    for al in v["alerts"]:
        for poc, ch in alert_plan(al):
            plan.append((poc, ch, al["property"], al["kind"]))
    if a.negative:
        # negative checks only for properties without an alert (ChkUp validates alerts; a PoC
        # of an alerted property that succeeds confirms the alert, it is not a miss)
        alerted = {al["property"] for al in v["alerts"]}
        # P6 (where the rollback value comes from) needs a freshness check to exist at all
        if "freshness" in alerted or v["verdict"]["P6_rollback_value_protection"]["verdict"].startswith("n/a"):
            alerted.add("P6")
        planned = {(p[0], p[1]) for p in plan}
        for prop, pocs in PROPERTY_POCS.items():
            if prop in alerted:
                continue
            for poc in pocs:
                if poc == "enc_tamper" and not a.enc:
                    continue
                if (poc, "smp") not in planned:
                    plan.append((poc, "smp", prop, None))
                    planned.add((poc, "smp"))
        for poc, prop in (("fresh_older", "freshness"), ("comp_otherboard", "compatibility"),
                          ("p6_equal_counter", "P6")):
            if prop not in alerted and (poc, "direct") not in planned:
                plan.append((poc, "direct", prop, None))

    rows = []
    clean = {"ok": False}  # board known to be in the base state (2.0.0 runs, counter 5)

    def case(cid, desc, image, opts, success, ch, prop, kind):
        log = os.path.join(logs, f"{cid}.log")
        slot0 = os.path.join(img, opts.get("slot0", "base") + ".bin")
        # a refused attack leaves the base state untouched (MCUboot erases a rejected slot1,
        # the next upload erases a partial one): skip the 20 s re-provisioning then
        if not clean["ok"] or opts.get("slot0") or image is None:
            provision(a.boot, slot0, log)
        else:
            with open(log, "a") as fo:
                fo.write("--- base state kept from the previous case (attack refused)\n")
        if image is None:  # slot0 tamper: just reboot once more
            subprocess.run(OCD + ["-c", "init; reset run; shutdown"], capture_output=True)
            r = {"stage": "none", "logs": [capture(15)]}
        elif ch == "direct":
            r = direct(os.path.join(img, image + ".bin"), log, opts.get("reboots", 1))
        else:
            r = via_agent(os.path.join(img, image + ".bin"), log, opts)
        with open(log, "a") as fo:
            fo.write(json.dumps({k: x for k, x in r.items() if k != "logs"}, default=str) + "\n")
            for i, lg in enumerate(r.get("logs", [])):
                fo.write(f"--- boot {i + 1}\n" + "\n".join(lg) + "\n")
        attack, seen = judge(success, r)
        vers, bans, _, marks = observe(r)
        clean["ok"] = (not attack and not opts.get("slot0") and image is not None
                       and (not vers or vers[-1] in (None, "2.0.0")) and r.get("stage") != "error"
                       and "no-bootable" not in marks)
        if prop == "baseline":
            res = "ok" if attack else "ENV-FAIL"
        elif kind:
            res = "TP" if attack else "FP"
        else:
            res = "FN" if attack else "TN"
        stage = r.get("stage")
        where = ("agent" if stage == "agent_reject" else "boot" if not attack and stage in ("reset", "direct")
                 else "-")
        if where == "agent" and r.get("agent_error"):
            where += " " + r["agent_error"]
        row = {"case": cid, "channel": ch, "property": prop, "alert": kind or "-", "poc": desc,
               "attack_succeeds_if": success, "observed": seen, "refused_by": where if not attack else "-",
               "result": res, "markers": ";".join(marks)}
        rows.append(row)
        print(f"{cid:24s} {ch:6s} {prop:13s} {kind or '-':9s} {res:8s} {seen}", flush=True)
        return res

    base_res = case("baseline", *BASELINE[:3], BASELINE[3], "smp", "baseline", None)
    p8_mode_alert = any(p[0] == "p8_mode" for p in plan)
    if base_res != "ok" and not p8_mode_alert:
        print("baseline upgrade failed: test environment broken, stopping", file=sys.stderr)
    else:
        done = set()
        for poc, ch, prop, kind in plan:
            cid = f"{poc}_{ch}" if (poc, ch) not in done else f"{poc}_{ch}_{prop}"
            done.add((poc, ch))
            desc, image, opts, success = POCS[poc]
            case(cid, desc, image, opts, success, ch, prop, kind)

    with open(os.path.join(out, "validation.csv"), "w", newline="") as fo:
        w = csv.DictWriter(fo, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    counts = {r: sum(1 for x in rows if x["result"] == r) for r in ("TP", "FP", "TN", "FN")}
    counts["baseline"] = rows[0]["result"]
    md = [f"# ChkUp full-chain step 4 — boot_{a.boot} + agent {a.appvar}", "",
          f"alerts -> TP {counts['TP']}, FP {counts['FP']}; negative checks -> TN {counts['TN']}, "
          f"FN {counts['FN']}; baseline {counts['baseline']}", "",
          "| case | channel | property | alert | PoC | attack succeeds if | observed | refused by | result | log |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    md += [f"| {r['case']} | {r['channel']} | {r['property']} | {r['alert']} | {r['poc']} | "
           f"{r['attack_succeeds_if']} | {r['observed']} | {r['refused_by']} | {r['result']} | {r['markers']} |"
           for r in rows]
    open(os.path.join(out, "validation.md"), "w").write("\n".join(md) + "\n")
    json.dump(counts, open(os.path.join(out, "counts.json"), "w"))


if __name__ == "__main__":
    main()
