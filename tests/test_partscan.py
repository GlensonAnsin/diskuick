import os
import struct
import sys
import tempfile
import threading
import unittest

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import ntfs_image  # noqa: E402
import partscan  # noqa: E402
import rawdisk  # noqa: E402

MIB = 1024 * 1024
DISK = 6 * MIB
NTFS_SIZE = 102912


def fat32_sector(total, label=b"MYDATA     "):
    b = bytearray(512)
    struct.pack_into("<HBHB", b, 0x0B, 512, 1, 32, 2)
    struct.pack_into("<I", b, 0x20, total)
    b[0x47:0x52] = label
    b[0x52:0x5A] = b"FAT32   "
    b[510:512] = b"\x55\xaa"
    return bytes(b)


def exfat_sector(sectors):
    b = bytearray(512)
    b[3:11] = b"EXFAT   "
    struct.pack_into("<QQ", b, 0x40, 0, sectors)
    b[0x6C] = 9
    b[510:512] = b"\x55\xaa"
    return bytes(b)


def ext_superblock(blocks=1024):
    sb = bytearray(1024)
    struct.pack_into("<IIIIIII", sb, 0, 256, blocks, 0, 0, 0, 1, 0)
    struct.pack_into("<HH", sb, 0x38, 0xEF53, 1)
    sb[0x78:0x7D] = b"rootx"
    return bytes(sb)


class Base(unittest.TestCase):
    def disk(self, items=(), size=DISK):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.dir = d.name
        self.path = os.path.join(d.name, "disk.img")
        img = bytearray(size)
        for off, data in items:
            img[off:off + len(data)] = data
        with open(self.path, "wb") as f:
            f.write(img)
        return self.reopen()

    def reopen(self):
        src = rawdisk.Source(self.path)
        self.addCleanup(src.close)
        return src

    def raw(self):
        with open(self.path, "rb") as f:
            return f.read()


class FindTests(Base):
    def test_finds_an_ntfs_partition_on_a_disk_with_no_table(self):
        src = self.disk([(MIB, ntfs_image.build())])
        (p,) = partscan.find_lost(src)
        self.assertEqual((p.start, p.size, p.fs, p.certain), (MIB, NTFS_SIZE, "NTFS", True))
        self.assertFalse(p.in_table)

    def test_wiped_first_sector_is_found_from_the_backup_in_a_full_scan(self):
        src = self.disk([(MIB, ntfs_image.build(wipe_boot=True))])
        self.assertEqual(partscan.find_lost(src), [])
        (p,) = partscan.find_lost(src, full=True)
        self.assertEqual((p.start, p.size), (MIB, NTFS_SIZE))
        self.assertIn("backup", p.note)

    def test_finds_fat32_exfat_and_ext(self):
        src = self.disk([(MIB, fat32_sector(2048)), (2 * MIB, exfat_sector(2048)),
                         (3 * MIB + 1024, ext_superblock())])
        for full in (False, True):
            got = {p.start: (p.fs, p.size) for p in partscan.find_lost(src, full=full)}
            self.assertEqual(got, {MIB: ("FAT32", MIB), 2 * MIB: ("exFAT", MIB), 3 * MIB: ("ext", MIB)}, full)

    def test_fat32_label(self):
        src = self.disk([(MIB, fat32_sector(2048))])
        self.assertEqual(partscan.find_lost(src)[0].label, "MYDATA")

    def test_partition_bigger_than_the_disk_is_not_reported(self):
        src = self.disk([(MIB, fat32_sector(10 ** 7))])
        self.assertEqual(partscan.find_lost(src), [])

    def test_random_data_with_the_boot_signature_is_not_a_partition(self):
        junk = bytearray(512)
        junk[510:512] = b"\x55\xaa"
        self.assertEqual(partscan.find_lost(self.disk([(MIB, bytes(junk))]), full=True), [])

    def test_contents_of_a_found_partition_are_not_searched(self):
        vol = bytearray(ntfs_image.build())
        vol[512 * 100:512 * 100 + 512] = fat32_sector(2048)      # a FAT boot sector inside the NTFS data
        src = self.disk([(MIB, bytes(vol))])
        self.assertEqual(len(partscan.find_lost(src, full=True)), 1)

    def test_cancel(self):
        ev = threading.Event()
        ev.set()
        self.assertEqual(partscan.find_lost(self.disk([(MIB, ntfs_image.build())]), cancel=ev), [])

    def test_in_table_flag_and_recoverable(self):
        src = self.disk([(MIB, ntfs_image.build()), (3 * MIB, fat32_sector(2048))])
        table = partscan.Table("MBR", [partscan.Part(MIB, NTFS_SIZE, in_table=True)])
        found = partscan.find_lost(src, known=table.parts)
        self.assertEqual([p.in_table for p in found], [True, False])
        self.assertEqual([p.start for p in partscan.recoverable(found, table)], [3 * MIB])


class RestoreTests(Base):
    def part(self, start=MIB, size=MIB, fs="NTFS"):
        return partscan.Part(start, size, fs)

    def apply(self, table, new, **kw):
        scheme, writes = partscan.plan_restore(table, DISK, new, **kw)
        partscan.apply_writes(self.path, writes, os.path.join(self.dir, "bk"))
        return scheme

    def table(self):
        return partscan.read_table(self.reopen())

    def test_creates_an_mbr_on_a_blank_disk_and_reads_it_back(self):
        self.disk()
        t = self.table()
        self.assertEqual(t.scheme, "none")
        self.assertEqual(self.apply(t, [self.part(), self.part(3 * MIB, MIB, "FAT32")], active_first=True), "MBR")
        t2 = self.table()
        self.assertEqual(t2.scheme, "MBR")
        self.assertEqual([(p.start, p.size, p.active) for p in t2.parts], [(MIB, MIB, True), (3 * MIB, MIB, False)])
        raw = self.raw()
        self.assertEqual(raw[510:512], b"\x55\xaa")
        self.assertEqual(raw[0x1BE + 4], 0x07)
        self.assertEqual(raw[0x1CE + 4], 0x0C)

    def test_only_the_table_sector_changes_on_mbr(self):
        self.disk([(MIB, ntfs_image.build())])
        before = self.raw()
        self.apply(self.table(), [self.part()])
        self.assertEqual(before[512:], self.raw()[512:])

    def test_existing_mbr_entries_and_boot_code_are_kept(self):
        mbr = bytearray(512)
        mbr[:4] = b"BOOT"
        mbr[0x1B8:0x1BC] = b"\x01\x02\x03\x04"
        mbr[0x1BE:0x1CE] = struct.pack("<B3sB3sII", 0x80, b"\xfe\xff\xff", 0x07, b"\xfe\xff\xff", 2048, 2048)
        mbr[510:512] = b"\x55\xaa"
        self.disk([(0, bytes(mbr))])
        self.apply(self.table(), [self.part(3 * MIB)])
        raw = self.raw()
        self.assertEqual(raw[:4], b"BOOT")
        self.assertEqual(raw[0x1B8:0x1BC], b"\x01\x02\x03\x04")
        self.assertEqual(raw[0x1BE:0x1CE], bytes(mbr[0x1BE:0x1CE]))
        self.assertEqual(len(self.table().parts), 2)

    def test_gpt_is_written_with_valid_checksums_and_a_backup(self):
        self.disk()
        self.assertEqual(self.apply(partscan.Table("GPT"), [self.part(), self.part(3 * MIB, MIB, "ext")]), "GPT")
        t = self.table()
        self.assertEqual(t.scheme, "GPT")
        self.assertEqual([(p.start, p.size, p.kind) for p in t.parts],
                         [(MIB, MIB, "Basic data"), (3 * MIB, MIB, "Linux")])
        self.assertEqual(t.problems, [])

    def test_a_damaged_primary_gpt_is_read_from_the_backup(self):
        self.disk()
        self.apply(partscan.Table("GPT"), [self.part()])
        with open(self.path, "r+b") as f:
            f.seek(512)
            f.write(bytes(512))
        t = self.table()
        self.assertEqual(len(t.parts), 1)
        self.assertTrue(any("backup" in p for p in t.problems))

    def test_adding_to_an_existing_gpt_keeps_what_is_there(self):
        self.disk()
        self.apply(partscan.Table("GPT"), [self.part()])
        t = self.table()
        self.apply(t, [self.part(3 * MIB, MIB)])
        t2 = self.table()
        self.assertEqual([p.start for p in t2.parts], [MIB, 3 * MIB])
        self.assertEqual(t2.gpt_guid, t.gpt_guid)

    def test_refuses_overlaps_and_out_of_range_partitions(self):
        t = partscan.Table("MBR", [partscan.Part(MIB, MIB, in_table=True)])
        for bad in (self.part(MIB + 512, MIB), self.part(5 * MIB + 512, 2 * MIB), self.part(MIB + 100, MIB)):
            with self.assertRaises(partscan.PartError):
                partscan.plan_restore(t, DISK, [bad])
        with self.assertRaises(partscan.PartError):
            partscan.plan_restore(t, DISK, [self.part(3 * MIB, MIB), self.part(3 * MIB + 512 * 100, MIB)])

    def test_refuses_when_the_mbr_is_full_or_the_type_is_unknown(self):
        mbr = bytearray(512)
        for i in range(4):
            mbr[0x1BE + 16 * i:0x1CE + 16 * i] = struct.pack("<B3sB3sII", 0, bytes(3), 0x07, bytes(3), 2048 * (i + 1), 2048)
        mbr[510:512] = b"\x55\xaa"
        t = partscan.Table("MBR", mbr=bytes(mbr))
        with self.assertRaises(partscan.PartError):
            partscan.plan_restore(t, DISK, [self.part(5 * MIB, 512)])
        with self.assertRaises(partscan.PartError):
            partscan.plan_restore(partscan.Table("none"), DISK, [self.part(fs="")])

    def test_backup_lets_you_undo(self):
        self.disk([(0, b"ORIGINAL" + bytes(504))])
        before = self.raw()
        _scheme, writes = partscan.plan_restore(partscan.Table("none"), DISK, [self.part()])
        bk = partscan.apply_writes(self.path, writes, os.path.join(self.dir, "bk"))
        self.assertNotEqual(self.raw(), before)
        partscan.undo_writes(bk)
        self.assertEqual(self.raw(), before)

    def test_write_must_be_whole_sectors(self):
        self.disk()
        with self.assertRaises(partscan.PartError):
            partscan.write_at(self.path, 100, bytes(512))

    def test_full_cycle_lost_partition_is_found_and_restored(self):
        src = self.disk([(MIB, ntfs_image.build())])
        table = partscan.read_table(src)
        found = partscan.recoverable(partscan.find_lost(src, known=table.parts), table)
        self.assertEqual(len(found), 1)
        self.apply(table, found)
        self.assertEqual([(p.start, p.size) for p in self.table().parts], [(MIB, NTFS_SIZE)])


if __name__ == "__main__":
    unittest.main()
