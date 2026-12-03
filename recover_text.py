"""Strings of the Recover tab that reach T() through variables (kept free of GUI imports so tests can read them)."""

MODES = ("Deleted files", "Deep scan", "Lost partitions")
STATE_TEXT = {"good": "Good", "partial": "Partly overwritten", "lost": "Overwritten", "unsupported": "Not supported",
              "unknown": "Unknown", "carved": "Found by type"}
HINTS = {
    MODES[0]: "Lists files that were deleted from an NTFS drive, with their folders and how likely each is "
              "to come back intact.",
    MODES[1]: "Reads the unused space looking for files by their contents (photos, documents, videos, "
              "archives, databases, programs). Slower, but works when the file table is gone, and on "
              "FAT/exFAT drives. File names are not recovered.",
    MODES[2]: "Searches a whole disk for partitions that are missing from its partition table (deleted, "
              "or lost after the table was wiped) and can put them back.",
}
COLUMNS = ("Name", "Folder", "Size", "Modified", "Condition", "Partition", "Starts at", "Type", "Notes")
PROGRESS = ("Reading the file table", "Searching", "Recovering")
# messages produced by partscan / rawdisk / undelete that are shown to the user
BACKEND = (
    "The primary GPT is damaged; the backup copy is used.",
    "Both GPT copies are damaged.",
    "found from the backup boot sector",
    "boot sector only; the MFT was not found",
    "unverified",
    "Nothing to restore.",
    "A partition does not fit on this disk.",
    "A partition overlaps one that is already in the table.",
    "The MBR has no free primary entries for these partitions.",
    "A partition cannot start inside the first sector.",
    "The disk is too small for a GPT.",
    "The GPT has no free entries for these partitions.",
    "A partition lies outside the area a GPT disk can use.",
    "Cannot restore a partition of unknown type.",
    "This partition is too big or too far into the disk for an MBR table.",
    "Access denied. Run Diskuick as administrator to read raw disks.",
    "not an NTFS volume",
)
MAX_ROWS = 5000

DYNAMIC = (list(MODES) + list(STATE_TEXT.values()) + list(HINTS.values()) + list(COLUMNS) + list(PROGRESS)
           + list(BACKEND))
