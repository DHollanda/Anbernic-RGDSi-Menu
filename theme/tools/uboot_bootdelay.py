#!/usr/bin/env python3
"""Anbernic RGDSi Menu: remove U-Boot's autoboot wait on the RG DS (ROCKNIX).

ROCKNIX's U-Boot has no saved environment ("nowhere"), so its built-in default
bootdelay=2 makes every power-on wait 2 s before loading Linux (the green LED only
lights once Linux starts). This patches that one byte inside u-boot.itb on the SD card
and updates the image's sha256 in the FIT header, which U-Boot SPL checks before
running it. Nothing else is touched.

usage: uboot_bootdelay.py check            show the current value (reads only)
       uboot_bootdelay.py set N [--yes]    set bootdelay to N (0-9); backs up first
       uboot_bootdelay.py restore FILE     write a backup made by "set" back

A backup of the whole area (sectors 64..32767, 16 MB) is saved in
/storage/.config/rgdsi-menu/uboot-backup-<date>.img before any write.
"""
import hashlib
import os
import struct
import sys
import time

DEV = "/dev/mmcblk1"
AREA_START = 64 * 512            # idbloader / SPL / u-boot.itb live in sectors 64..32767
AREA_SIZE = (32768 - 64) * 512
FIT_SECTOR = 16384               # u-boot.itb (CONFIG_SYS_MMCSD_RAW_MODE_U_BOOT_SECTOR = 0x4000)
FIT_OFF = FIT_SECTOR * 512 - AREA_START
BACKUP_DIR = "/storage/.config/rgdsi-menu"
KEY = b"bootdelay="


def die(msg):
    sys.exit("uboot_bootdelay: " + msg)


def read_area():
    with open(DEV, "rb") as f:
        f.seek(AREA_START)
        data = f.read(AREA_SIZE)
    if len(data) != AREA_SIZE:
        die("short read from " + DEV)
    return bytearray(data)


def parse_fit(d):
    """Return {node path: {prop: (offset in d, length)}} for the FIT at FIT_OFF."""
    base = FIT_OFF
    u32 = lambda o: struct.unpack(">I", d[o:o + 4])[0]
    if u32(base) != 0xD00DFEED:
        die("no FIT image at sector %d" % FIT_SECTOR)
    total, off_struct, off_strings = u32(base + 4), u32(base + 8), u32(base + 12)
    p, path, nodes = base + off_struct, [], {}
    while True:
        tag = u32(p)
        p += 4
        if tag == 1:                      # FDT_BEGIN_NODE
            end = d.index(b"\0", p)
            path.append(d[p:end].decode())
            p = (end + 4) & ~3
        elif tag == 2:                    # FDT_END_NODE
            path.pop()
        elif tag == 3:                    # FDT_PROP
            length, name_off = u32(p), u32(p + 4)
            p += 8
            s = base + off_strings + name_off
            name = d[s:d.index(b"\0", s)].decode()
            nodes.setdefault("/".join(path), {})[name] = (p, length)
            p = (p + length + 3) & ~3
        elif tag == 4:                    # FDT_NOP
            continue
        elif tag == 9:                    # FDT_END
            break
        else:
            die("unexpected FIT structure")
    return nodes, base + ((total + 3) & ~3)


def locate(d):
    nodes, data_base = parse_fit(d)
    img, hsh = nodes.get("/images/u-boot"), nodes.get("/images/u-boot/hash")
    if not img or not hsh or d[slice(*_span(hsh["algo"]))].rstrip(b"\0") != b"sha256":
        die("u-boot image or its sha256 hash not found in the FIT")
    off = data_base + struct.unpack(">I", d[slice(*_span(img["data-offset"]))])[0]
    size = struct.unpack(">I", d[slice(*_span(img["data-size"]))])[0]
    hash_at, hash_len = hsh["value"]
    if hash_len != 32 or hashlib.sha256(d[off:off + size]).digest() != bytes(d[hash_at:hash_at + 32]):
        die("u-boot sha256 does not match: unknown layout, nothing done")
    hits, i = [], d.find(KEY, off, off + size)
    while i != -1:
        if d[i - 1] == 0:  # start of an env entry ("...\0bootdelay=2\0...")
            hits.append(i)
        i = d.find(KEY, i + 1, off + size)
    if len(hits) != 1 or not chr(d[hits[0] + len(KEY)]).isdigit() or d[hits[0] + len(KEY) + 1] != 0:
        die("default bootdelay not found exactly once: nothing done")
    return off, size, hash_at, hits[0] + len(KEY)


def _span(prop):
    return prop[0], prop[0] + prop[1]


def write_sectors(orig, new):
    """Write only the 512-byte sectors that differ, then read them back."""
    changed = [i for i in range(0, len(new), 512) if new[i:i + 512] != orig[i:i + 512]]
    fd = os.open(DEV, os.O_WRONLY | os.O_SYNC)
    try:
        for i in changed:
            os.pwrite(fd, bytes(new[i:i + 512]), AREA_START + i)
        os.fsync(fd)
    finally:
        os.close(fd)
    os.system("echo 1 > /proc/sys/vm/drop_caches")
    back = read_area()
    if back != new:
        die("read-back differs after writing! Restore the backup with: %s restore <backup>" % sys.argv[0])
    return len(changed)


def main(argv):
    if not argv or argv[0] not in ("check", "set", "restore"):
        sys.exit(__doc__)
    if argv[0] == "restore":
        if len(argv) < 2:
            sys.exit(__doc__)
        backup = bytearray(open(argv[1], "rb").read())
        if len(backup) != AREA_SIZE:
            die("backup has the wrong size")
        n = write_sectors(read_area(), backup)
        print("restored (%d sectors written)" % n)
        return

    d = read_area()
    off, size, hash_at, digit_at = locate(d)
    print("u-boot.itb OK (sha256 verified); bootdelay=%s" % chr(d[digit_at]))
    if argv[0] == "check":
        return

    if len(argv) < 2 or not argv[1].isdigit() or len(argv[1]) != 1:
        die("bootdelay must be one digit (0-9)")
    if chr(d[digit_at]) == argv[1]:
        print("already bootdelay=%s, nothing to do" % argv[1])
        return
    if "--yes" not in argv:
        die("this writes to the SD card's boot area; run again with --yes")

    os.makedirs(BACKUP_DIR, exist_ok=True)
    backup = os.path.join(BACKUP_DIR, time.strftime("uboot-backup-%Y%m%d-%H%M%S.img"))
    with open(backup, "wb") as f:
        f.write(d)
        f.flush()
        os.fsync(f.fileno())
    print("backup: " + backup)

    new = bytearray(d)
    new[digit_at] = ord(argv[1])
    new[hash_at:hash_at + 32] = hashlib.sha256(new[off:off + size]).digest()
    locate(new)  # the patched image must pass the same check SPL does
    n = write_sectors(d, new)
    print("bootdelay=%s written (%d sectors), sha256 updated and verified" % (argv[1], n))


if __name__ == "__main__":
    main(sys.argv[1:])
