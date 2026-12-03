"""Builds a tiny synthetic NTFS volume image in memory for the recovery tests."""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from test_mft import RL, attr_data_nonres, attr_data_resident, attr_filename, record  # noqa: E402

CLUSTER = 512
TOTAL_CLUSTERS = 200
MFT_LCN = 4
MFT_RECORDS = 32
BITMAP_LCN = 70
DATA = b"hello" * 200          # 1000 bytes


def runs(lcn, count):
    return bytes([0x11, count, lcn, 0])


def boot_sector():
    b = bytearray(512)
    b[3:11] = b"NTFS    "
    struct.pack_into("<H", b, 0x0B, CLUSTER)
    b[0x0D] = 1
    struct.pack_into("<Q", b, 0x28, TOTAL_CLUSTERS)
    struct.pack_into("<Q", b, 0x30, MFT_LCN)
    b[0x40] = 0xF6                                   # 1024-byte records
    b[510:512] = b"\x55\xAA"
    return bytes(b)


def build(bitmap_used=(), wipe_boot=False, wipe_data=False):
    img = bytearray(CLUSTER * TOTAL_CLUSTERS + 512)
    img[0:512] = boot_sector()
    img[-512:] = boot_sector()
    if wipe_boot:
        img[0:512] = bytes(512)

    def put(idx, rec):
        o = MFT_LCN * CLUSTER + idx * RL
        img[o:o + RL] = rec

    put(0, record([attr_filename("$MFT", 5), attr_data_nonres(MFT_RECORDS * RL, runs(MFT_LCN, MFT_RECORDS * RL // CLUSTER))]))
    put(5, record([attr_filename(".", 5)], flags=3))
    put(6, record([attr_filename("$Bitmap", 5), attr_data_nonres(TOTAL_CLUSTERS // 8, runs(BITMAP_LCN, 1))]))
    put(24, record([attr_filename("docs", 5)], flags=3))
    put(25, record([attr_filename("gone.txt", 24, real=1000), attr_data_nonres(1000, runs(100, 2))], flags=0))
    put(26, record([attr_filename("tiny.txt", 5, real=5), attr_data_resident(5)], flags=0))
    put(27, record([attr_filename("reused.bin", 5, real=512), attr_data_nonres(512, runs(110, 1))], flags=0))
    put(28, record([attr_filename("live.txt", 5, real=7), attr_data_resident(7)], flags=1))
    put(29, record([attr_filename("half.bin", 5, real=1024), attr_data_nonres(1024, runs(120, 2))], flags=0))
    put(30, record([attr_filename("olddir", 5)], flags=2))
    put(31, record([attr_filename("inold.txt", 30, real=3), attr_data_resident(3)], flags=0))

    bitmap = bytearray(TOTAL_CLUSTERS // 8)
    for c in list(range(0, MFT_LCN + 65)) + [BITMAP_LCN, 110, 121] + list(bitmap_used):
        bitmap[c >> 3] |= 1 << (c & 7)
    img[BITMAP_LCN * CLUSTER:BITMAP_LCN * CLUSTER + len(bitmap)] = bitmap
    if not wipe_data:
        img[100 * CLUSTER:100 * CLUSTER + 1000] = DATA
        img[120 * CLUSTER:120 * CLUSTER + 1024] = b"A" * 1024
    return bytes(img)
