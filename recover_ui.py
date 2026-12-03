"""The Recover tab: undelete files, deep-scan by file type, and find / restore lost partitions.

Everything here reads the disk only. The one thing that ever writes to a disk is "Restore partition", which
changes just the partition table, saves the old one first and can be undone.
"""
import os
import threading
import time
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import customtkinter as ctk

import carve
import diskscan
import mftscan
import partscan
import rawdisk
import sysutil
import undelete
from i18n import T
from recover_text import HINTS, MAX_ROWS, MODES, STATE_TEXT
from widgets import (ACCENT, BORDER, FIELD, FONT, MUTED, TEXT, btn_primary, btn_secondary, card, option_menu,
                     pick)



class RecoverTab:
    def __init__(self, win, body):
        self.win, self.body = win, body
        self._cancel = threading.Event()
        self._busy = False
        self.sources: dict[str, tuple] = {}
        self.items: list = []              # Found / Carved
        self.parts: list = []              # partscan.Part
        self.table: partscan.Table | None = None
        self.src = None                    # the open rawdisk.Source behind the current results
        self.scan = None                   # undelete.Scan
        self.disk_path = ""
        self.letter = ""
        self.last_backup = ""
        self._rows: dict[str, object] = {}
        self._build()

    # ------------------------------------------------------------------ layout ----
    def _build(self):
        c = card(self.body, T("Recover files and partitions"),
                 T("Finds deleted files (like Recuva) and lost partitions (like DiskGenius). Scanning only reads the "
                 "disk. Save recovered files to a DIFFERENT drive, and stop using the drive you are recovering "
                 "from: anything written to it can overwrite what you want back. On an SSD, deleted data is "
                 "usually wiped within minutes (TRIM), so recovery from one often finds only names."), wrap=560)
        if not mftscan.is_admin():
            row = ctk.CTkFrame(c, fg_color="transparent")
            row.pack(fill="x", padx=16, pady=(8, 0))
            ctk.CTkLabel(row, text=T("Reading a raw disk needs administrator rights."), font=(FONT, 12),
                         text_color=MUTED).pack(side="left")
            btn_secondary(row, T("Restart as administrator"), self.win.app.restart_as_admin, height=30).pack(
                side="left", padx=10)

        top = ctk.CTkFrame(c, fg_color="transparent")
        top.pack(fill="x", padx=16, pady=(10, 0))
        self.src_var = ctk.StringVar()
        self.src_menu = option_menu(top, self.src_var, ["-"], width=300)
        self.src_menu.pack(side="left")
        btn_secondary(top, T("Refresh"), self._load_sources, width=80, height=34).pack(side="left", padx=8)
        self.mode_var = ctk.StringVar(value=MODES[0])
        mrow = ctk.CTkFrame(c, fg_color="transparent")
        mrow.pack(fill="x", padx=16, pady=(8, 0))
        for m in MODES:
            ctk.CTkRadioButton(mrow, text=T(m), variable=self.mode_var, value=m, fg_color=ACCENT, border_color=BORDER,
                               text_color=TEXT, command=self._mode_changed).pack(side="left", padx=(0, 16))
        self.hint = ctk.CTkLabel(c, text="", font=(FONT, 11), text_color=MUTED, anchor="w", justify="left",
                                 wraplength=540)
        self.hint.pack(fill="x", padx=16, pady=(4, 0))
        opts = ctk.CTkFrame(c, fg_color="transparent")
        opts.pack(fill="x", padx=16, pady=(4, 0))
        self.live_var = ctk.BooleanVar(value=False)
        self.live_chk = ctk.CTkCheckBox(opts, text=T("Also list files that still exist"), variable=self.live_var,
                                        fg_color=ACCENT, border_color=BORDER, text_color=TEXT, checkbox_width=18,
                                        checkbox_height=18)
        self.full_var = ctk.BooleanVar(value=False)
        self.full_chk = ctk.CTkCheckBox(opts, text=T("Search every sector (slow, finds more)"), variable=self.full_var,
                                        fg_color=ACCENT, border_color=BORDER, text_color=TEXT, checkbox_width=18,
                                        checkbox_height=18)
        go = ctk.CTkFrame(c, fg_color="transparent")
        go.pack(fill="x", padx=16, pady=(8, 0))
        self.go_btn = btn_primary(go, T("Scan"), self._toggle, width=100, height=34)
        self.go_btn.pack(side="left")
        self.bar = ctk.CTkProgressBar(c, progress_color=ACCENT, fg_color=FIELD, height=8)
        self.bar.set(0)
        self.status = ctk.CTkLabel(c, text=T("Choose a drive or disk, pick what to look for and press Scan."),
                                   font=(FONT, 12), text_color=MUTED, anchor="w", justify="left", wraplength=540)
        self.status.pack(fill="x", padx=16, pady=(8, 12))

        self.results = card(self.body, T("Results"))
        flt = ctk.CTkFrame(self.results, fg_color="transparent")
        flt.pack(fill="x", padx=16, pady=(8, 0))
        self.find_var = ctk.StringVar()
        self.find_var.trace_add("write", lambda *_: self._refill())
        ctk.CTkEntry(flt, textvariable=self.find_var, placeholder_text=T("Filter by name or type"), width=220,
                     height=30).pack(side="left")
        self.good_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(flt, text=T("Likely recoverable only"), variable=self.good_var, command=self._refill,
                        fg_color=ACCENT, border_color=BORDER, text_color=TEXT, checkbox_width=18,
                        checkbox_height=18).pack(side="left", padx=14)
        self.count_lbl = ctk.CTkLabel(flt, text="", font=(FONT, 11), text_color=MUTED)
        self.count_lbl.pack(side="right")

        holder = ctk.CTkFrame(self.results, fg_color="transparent")
        holder.pack(fill="x", padx=12, pady=(6, 0))
        self.tree = ttk.Treeview(holder, columns=("folder", "size", "date", "state"), height=12,
                                 style="Disk.Treeview", selectmode="extended")
        for col, title, w, anchor in (("#0", "Name", 200, "w"), ("folder", "Folder", 140, "w"),
                                      ("size", "Size", 80, "e"), ("date", "Modified", 100, "w"),
                                      ("state", "Condition", 120, "w")):
            self.tree.heading(col, text=T(title))
            self.tree.column(col, width=w, anchor=anchor, stretch=(col == "#0"))
        self.ptree = ttk.Treeview(holder, columns=("start", "size", "fs", "label", "note"), height=8,
                                  style="Disk.Treeview", selectmode="extended")
        for col, title, w, anchor in (("#0", "Partition", 80, "w"), ("start", "Starts at", 90, "e"),
                                      ("size", "Size", 90, "e"), ("fs", "Type", 70, "w"),
                                      ("label", "Name", 110, "w"), ("note", "Notes", 200, "w")):
            self.ptree.heading(col, text=T(title))
            self.ptree.column(col, width=w, anchor=anchor, stretch=(col == "note"))
        self.tree.pack(side="left", fill="both", expand=True)

        act = ctk.CTkFrame(self.results, fg_color="transparent")
        act.pack(fill="x", padx=16, pady=(8, 4))
        self.dest_var = ctk.StringVar(value=os.path.join(os.path.expanduser("~"), "Diskuick recovered"))
        ctk.CTkLabel(act, text=T("Save to:"), font=(FONT, 12), text_color=TEXT).pack(side="left")
        ctk.CTkEntry(act, textvariable=self.dest_var, width=300, height=30).pack(side="left", padx=6)
        btn_secondary(act, T("Browse"), self._browse, width=70, height=30).pack(side="left")
        self.file_btns = ctk.CTkFrame(self.results, fg_color="transparent")
        self.file_btns.pack(fill="x", padx=16, pady=(0, 10))
        btn_secondary(self.file_btns, T("Select all"), self._select_all, width=90, height=32).pack(side="left")
        self.rec_btn = btn_primary(self.file_btns, T("Recover selected"), self._recover, width=150, height=34)
        self.rec_btn.pack(side="left", padx=8)
        self.open_btn = btn_secondary(self.file_btns, T("Open folder"), self._open_dest, width=100, height=32)
        self.open_btn.pack(side="left")
        self.part_btns = ctk.CTkFrame(self.results, fg_color="transparent")
        self.browse_btn = btn_secondary(self.part_btns, T("Browse files in it"), self._browse_partition, width=140,
                                        height=32)
        self.browse_btn.pack(side="left")
        self.restore_btn = btn_primary(self.part_btns, T("Restore partition"), self._restore, width=150, height=34)
        self.restore_btn.pack(side="left", padx=8)
        self.undo_btn = btn_secondary(self.part_btns, T("Undo last restore"), self._undo, width=140, height=32,
                                      state="disabled")
        self.undo_btn.pack(side="left")
        self._load_sources()
        self._mode_changed()

    # ------------------------------------------------------------------ sources ----
    def _load_sources(self):
        self.sources = {}
        for label, letter in (sysutil.drive_choices() or {}).items():
            self.sources[label] = ("volume", letter)
        if mftscan.is_admin():
            for path, size in rawdisk.physical_disks():
                n = path.removeprefix(rawdisk.PHYSICAL_PREFIX)
                self.sources[T("Disk {n}  ·  {size}  (whole disk)").format(n=n, size=diskscan.fmt_size(size))] = (
                    "disk", path)
        names = list(self.sources) or ["-"]
        self.src_menu.configure(values=names)
        self.src_var.set(names[0])

    def _mode_changed(self):
        mode = self.mode_var.get()
        self.hint.configure(text=T(HINTS[mode]))
        self.live_chk.pack_forget()
        self.full_chk.pack_forget()
        if mode == MODES[0]:
            self.live_chk.pack(side="left")
        if mode == MODES[2]:
            self.full_chk.pack(side="left")

    # ------------------------------------------------------------------ run ----
    def cancel(self):
        self._cancel.set()

    def _set_status(self, text: str):
        try:
            self.status.configure(text=text)
        except tk.TclError:
            pass

    def _progress(self, done, total, found, what):
        self.win.post(lambda: self._show_progress(done, total, found, what))

    def _show_progress(self, done, total, found, what):
        if not self._busy:
            return
        self.bar.set(done / total if total else 0)
        self._set_status(T("{what}: {pct}%  ·  {found} found").format(
            what=T(what), pct=done * 100 // max(total, 1), found=f"{found:,}"))

    def _toggle(self):
        if self._busy:
            self._cancel.set()
            self.go_btn.configure(text=T("Stopping..."), state="disabled")
            return
        kind, ref = self.sources.get(self.src_var.get(), (None, None))
        if kind is None:
            return
        if not mftscan.is_admin():
            self._set_status(T("Run Diskuick as administrator to read a raw disk."))
            return
        mode = self.mode_var.get()
        if mode == MODES[0] and (kind != "volume" or mftscan.filesystem(ref).upper() != "NTFS"):
            self._set_status(T("Deleted-file listing needs an NTFS drive. Use Deep scan for other drives, or Lost "
                               "partitions on a whole disk."))
            return
        if mode == MODES[2] and kind != "disk":
            self._set_status(T("Choose a whole disk (\"Disk N\") to search for lost partitions."))
            return
        self._close_src()
        self._cancel = threading.Event()
        cancel = self._cancel
        self._busy = True
        self.go_btn.configure(text=T("Stop"))
        self.bar.pack(fill="x", padx=16, pady=(6, 0), after=self.go_btn.master)
        self.bar.set(0)
        self._set_status(T("Starting..."))
        path = rawdisk.volume_path(ref) if kind == "volume" else ref
        self.disk_path, self.letter = path, ref if kind == "volume" else ""
        live, full = self.live_var.get(), self.full_var.get()

        def work():
            try:
                src = rawdisk.Source(path)
                if mode == MODES[0]:
                    result = undelete.scan(src, live, cancel, lambda *a: self._progress(*a, "Reading the file table"))
                    self.win.post(lambda: self._files_done(src, result, cancel.is_set()))
                elif mode == MODES[1]:
                    vb = undelete.volume_bitmap(src) if kind == "volume" else None
                    kw = {"bitmap": vb[0], "cluster": vb[1], "align": min(vb[1], 4096)} if vb else {}
                    found = carve.carve(src, cancel=cancel, progress=lambda *a: self._progress(*a, "Deep scan"), **kw)
                    self.win.post(lambda: self._carved_done(src, found, cancel.is_set()))
                else:
                    table = partscan.read_table(src)
                    found = partscan.find_lost(src, full, table.parts, cancel,
                                               lambda *a: self._progress(*a, "Searching"))
                    self.win.post(lambda: self._parts_done(src, table, found, cancel.is_set()))
            except (rawdisk.DiskError, undelete.MftError, OSError) as e:
                self.win.post(lambda: self._failed(T(str(e))))

        threading.Thread(target=work, daemon=True).start()

    def _finish_run(self):
        self._busy = False
        try:
            self.bar.pack_forget()
            self.go_btn.configure(text=T("Scan"), state="normal")
        except tk.TclError:
            pass

    def _failed(self, msg):
        self._finish_run()
        self._set_status(msg)

    def _close_src(self):
        if self.src is not None:
            try:
                self.src.close()
            except OSError:
                pass
            self.src = None

    # ------------------------------------------------------------------ results ----
    def _show_files_ui(self, files: bool):
        for w in (self.file_btns, self.part_btns):
            w.pack_forget()
        self.tree.pack_forget()
        self.ptree.pack_forget()
        if files:
            self.tree.pack(side="left", fill="both", expand=True)
            self.file_btns.pack(fill="x", padx=16, pady=(0, 10))
        else:
            self.ptree.pack(side="left", fill="both", expand=True)
            self.part_btns.pack(fill="x", padx=16, pady=(0, 10))

    def _files_done(self, src, result, cancelled):
        self._finish_run()
        self.src, self.scan, self.items = src, result, result.files
        self._show_files_ui(True)
        self._refill()
        good = sum(1 for f in result.files if f.state == "good")
        msg = T("{n} files found, {good} likely to recover intact.").format(n=f"{len(result.files):,}",
                                                                              good=f"{good:,}")
        if cancelled:
            msg += "  " + T("Stopped early.")
        if not result.files:
            msg += "  " + T("Nothing found: this drive may have been cleared by TRIM.")
        self._set_status(msg)

    def _carved_done(self, src, found, cancelled):
        self._finish_run()
        self.src, self.scan, self.items = src, None, found
        self._show_files_ui(True)
        self._refill()
        msg = T("{n} files found by their contents.").format(n=f"{len(found):,}")
        if cancelled:
            msg += "  " + T("Stopped early.")
        self._set_status(msg + "  " + T("Names and folders are not stored for these. Fragmented files may be "
                                          "damaged."))

    def _parts_done(self, src, table, found, cancelled):
        self._finish_run()
        self.src, self.table = src, table
        self.parts = partscan.recoverable(found, table)
        self._show_files_ui(False)
        self.ptree.delete(*self.ptree.get_children())
        self._rows = {}
        for i, p in enumerate(self.parts):
            iid = str(i)
            self.ptree.insert("", "end", iid=iid, text=f"#{i + 1}", values=(
                diskscan.fmt_size(p.start), diskscan.fmt_size(p.size), p.fs or "?", p.label,
                T(p.note or ("" if p.certain else "unverified"))))
        if table.scheme != "none":
            msg = T("This disk has a {scheme} partition table with {n} partition(s).").format(
                scheme=table.scheme, n=len(table.parts))
        else:
            msg = T("This disk has no partition table.")
        if self.parts:
            msg += " " + T("{n} missing partition(s) found.").format(n=len(self.parts))
        else:
            msg += " " + T("No missing partitions found.")
            if not self.full_var.get():
                msg += " " + T("Try \"Search every sector\".")
        if table.scheme != "none" and table.problems:
            msg += " " + " ".join(T(p) for p in table.problems)
        if cancelled:
            msg += "  " + T("Stopped early.")
        self._set_status(msg)

    def _refill(self):
        self.tree.delete(*self.tree.get_children())
        self._rows = {}
        needle = self.find_var.get().strip().lower()
        only_good = self.good_var.get()
        shown = 0
        for it in self.items:
            if isinstance(it, undelete.Found):
                state, name, folder, size, mtime = it.state, it.name, it.path, it.size, it.mtime
            else:
                state, name, folder, size, mtime = "carved", f"carved_{it.offset:x}.{it.ext}", "", it.size, 0
            if only_good and state not in ("good", "carved"):
                continue
            if needle and needle not in name.lower() and needle not in folder.lower():
                continue
            if shown >= MAX_ROWS:
                break
            iid = str(shown)
            self.tree.insert("", "end", iid=iid, text=name, tags=("odd",) if shown % 2 else (), values=(
                folder, diskscan.fmt_size(size), time.strftime("%Y-%m-%d", time.localtime(mtime)) if mtime else "",
                T(STATE_TEXT.get(state, state))))
            self._rows[iid] = it
            shown += 1
        self.count_lbl.configure(text=T("showing {shown} of {total}").format(shown=f"{shown:,}",
                                                                              total=f"{len(self.items):,}"))

    def _select_all(self):
        self.tree.selection_set(self.tree.get_children())

    def _browse(self):
        d = filedialog.askdirectory(parent=self.win, initialdir=self.dest_var.get() if os.path.isdir(
            self.dest_var.get()) else None)
        if d:
            self.dest_var.set(os.path.normpath(d))

    def _open_dest(self):
        d = self.dest_var.get()
        if os.path.isdir(d):
            os.startfile(d)

    # ------------------------------------------------------------------ recover files ----
    def _recover(self):
        if self._busy or self.src is None:
            return
        chosen = [self._rows[i] for i in self.tree.selection() if i in self._rows]
        if not chosen:
            self._set_status(T("Select the files to recover first (Select all, or click rows)."))
            return
        dest = self.dest_var.get().strip()
        problem = undelete.destination_problem(dest, self.disk_path)
        if not dest or problem:
            self._set_status(T("Save to a different drive than {drive}: it is the one being recovered.").format(
                drive=self.letter) if problem else T("Choose a folder to save to."))
            return
        self._cancel = threading.Event()
        cancel = self._cancel
        self._busy = True
        self.go_btn.configure(text=T("Stop"))
        self.rec_btn.configure(state="disabled")
        src, scan_result = self.src, self.scan

        def work():
            ok = wiped = failed = skipped = 0
            for n, it in enumerate(chosen):
                if cancel.is_set():
                    break
                try:
                    if isinstance(it, undelete.Found):
                        if it.state == "unsupported":
                            skipped += 1
                        elif undelete.looks_wiped(src, scan_result.boot, it):
                            wiped += 1
                        else:
                            undelete.recover(src, scan_result, it, dest, keep_tree=True)
                            ok += 1
                    else:
                        carve.extract(src, it, dest, n)
                        ok += 1
                except OSError:
                    failed += 1
                self._progress(n + 1, len(chosen), ok, "Recovering")
            self.win.post(lambda: self._recover_done(ok, wiped, failed, skipped, dest))

        threading.Thread(target=work, daemon=True).start()

    def _recover_done(self, ok, wiped, failed, skipped, dest):
        self._finish_run()
        self.rec_btn.configure(state="normal")
        parts = [T("Recovered {n} file(s) to {dest}.").format(n=f"{ok:,}", dest=dest)]
        if wiped:
            parts.append(T("{n} were already wiped (zeros), typical after an SSD ran TRIM; nothing to save.").format(
                n=f"{wiped:,}"))
        if skipped:
            parts.append(T("{n} compressed or encrypted files are not supported.").format(n=f"{skipped:,}"))
        if failed:
            parts.append(T("{n} could not be saved (disk full or access denied).").format(n=f"{failed:,}"))
        self._set_status(" ".join(parts))

    # ------------------------------------------------------------------ partitions ----
    def _picked_parts(self):
        return [self.parts[int(i)] for i in self.ptree.selection()]

    def _browse_partition(self):
        picked = self._picked_parts()
        if len(picked) != 1 or self.src is None:
            self._set_status(T("Select one partition to browse."))
            return
        p, disk = picked[0], self.disk_path
        if p.fs != "NTFS":
            self._set_status(T("Browsing deleted files works on NTFS partitions. Use Deep scan for others."))
            return
        self._cancel = threading.Event()
        cancel = self._cancel
        self._busy = True
        self.go_btn.configure(text=T("Stop"))
        self._set_status(T("Reading the partition's file table..."))

        def work():
            try:
                sub = rawdisk.Source(disk, p.start, p.size)
                result = undelete.scan(sub, True, cancel, lambda *a: self._progress(*a, "Reading the file table"))
                self.win.post(lambda: self._files_done(sub, result, cancel.is_set()))
            except (rawdisk.DiskError, undelete.MftError, OSError) as e:
                self.win.post(lambda: self._failed(T(str(e))))

        threading.Thread(target=work, daemon=True).start()

    def _restore(self):
        picked = self._picked_parts()
        if not picked or self.table is None or self.src is None:
            self._set_status(T("Select the partitions to restore first."))
            return
        try:
            scheme, writes = partscan.plan_restore(self.table, self.src.size, picked)
        except partscan.PartError as e:
            self._set_status(T(str(e)))
            return
        names = ", ".join(f"{p.fs} {diskscan.fmt_size(p.size)}" for p in picked)
        if not messagebox.askyesno("Diskuick", T(
                "Add {names} back to this disk's {scheme} partition table?\n\nOnly the partition table is written, "
                "nothing inside any partition. The old table is saved first and \"Undo last restore\" puts it "
                "back.\n\nContinue?").format(names=names, scheme=scheme), parent=self.win):
            return
        backup_root = os.path.join(os.path.expanduser("~"), "Diskuick recovered", "partition backups")
        try:
            self.last_backup = partscan.apply_writes(self.disk_path, writes, backup_root)
        except (partscan.PartError, OSError) as e:
            self._set_status(T("Could not write the partition table: {err}").format(err=e))
            return
        self.undo_btn.configure(state="normal")
        self._set_status(T("Restored {n} partition(s). Windows may take a moment (or need Disk Management > "
                           "Rescan Disks) to show them. Backup of the old table: {path}").format(
            n=len(picked), path=self.last_backup))

    def _undo(self):
        if not self.last_backup or not messagebox.askyesno(
                "Diskuick", T("Put the previous partition table back?"), parent=self.win):
            return
        try:
            partscan.undo_writes(self.last_backup)
        except (partscan.PartError, OSError) as e:
            self._set_status(T("Could not undo: {err}").format(err=e))
            return
        self.undo_btn.configure(state="disabled")
        self._set_status(T("The previous partition table was put back."))
