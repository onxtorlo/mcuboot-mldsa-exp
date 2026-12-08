"""Print the expected image UUIDs as C initialisers: vendor = uuid5(NAMESPACE_DNS, vid),
class = uuid5(vendor, cid), the values imgtool sign --vid/--cid writes."""
import sys
import uuid

vid = uuid.uuid5(uuid.NAMESPACE_DNS, sys.argv[1])
cid = uuid.uuid5(vid, sys.argv[2])


def c_bytes(u):
    return ", ".join(f"0x{b:02x}" for b in u.bytes)


print(f"#define APP_UUID_VID_BYTES {{ {c_bytes(vid)} }}")
print(f"#define APP_UUID_CID_BYTES {{ {c_bytes(cid)} }}")
