#!/usr/bin/env python3
"""Debug helper: send the first image upload chunk over SMP and print every byte the
board writes back (console text, fatal error dumps and SMP frames alike).

usage: scripts/smp_raw_probe.py <image.bin> [--port /dev/ttyACM0] [--seconds 30] [--chunk 64]
"""
import argparse
import hashlib
import time

import serial
from smp import packet as smppacket
from smpclient.requests.image_management import ImageUploadWrite

ap = argparse.ArgumentParser()
ap.add_argument("image")
ap.add_argument("--port", default="/dev/ttyACM0")
ap.add_argument("--seconds", type=float, default=30)
ap.add_argument("--chunk", type=int, default=64)
args = ap.parse_args()

data = open(args.image, "rb").read()
req = ImageUploadWrite(off=0, data=data[:args.chunk], image=0, len=len(data),
                       sha=hashlib.sha256(data).digest())
with serial.Serial(args.port, 115200, timeout=0.2) as s:
    s.reset_input_buffer()
    for line in smppacket.encode(req.BYTES):
        s.write(line)
    end = time.time() + args.seconds
    buf = b""
    while time.time() < end:
        buf += s.read(4096)
    print(buf.decode(errors="replace"))
