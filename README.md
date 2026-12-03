<div align="center">

<img src="assets/diskuick.png" alt="Diskuick logo" width="128" height="128">

# Diskuick

### Keep your game drive awake, so your games stop stuttering.

A tiny Windows tray app that gives your SSD a gentle, read-only nudge while you play,<br>
so it never falls asleep right when a game needs data.<br>
Also: a disk space analyzer, safe cleanup, and a **Recover** tab for deleted files and lost partitions.

<br>

[![Platform](https://img.shields.io/badge/platform-Windows%2010%20%7C%2011-0078D4?style=flat-square&logo=windows&logoColor=white)](#)
[![Python](https://img.shields.io/badge/built%20with-Python%203.12-3776AB?style=flat-square&logo=python&logoColor=white)](#)
[![Release](https://img.shields.io/github/v/release/GlensonAnsin/diskuick?style=flat-square&color=2ECC71&label=release)](https://github.com/GlensonAnsin/diskuick/releases/latest)
[![Read only](https://img.shields.io/badge/disk%20scans-read--only-2ECC71?style=flat-square)](#-faq)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue?style=flat-square)](LICENSE)

<br>

[![Download](https://img.shields.io/badge/%E2%AC%87%20%20Download%20for%20Windows-2ECC71?style=for-the-badge&logoColor=white)](https://github.com/GlensonAnsin/diskuick/releases/latest)

<br>

<img src="docs/screenshots/dashboard.png" alt="Diskuick dashboard (dark)" width="340">&nbsp;&nbsp;<img src="docs/screenshots/dashboard-light.png" alt="Diskuick dashboard (light)" width="340">

<sub>Dashboard in dark and light themes (sample data).</sub>

</div>

<br>

## 🎯 Why Diskuick?

Some SSDs, especially budget **DRAM-less SATA** models, drop into a low-power idle state and are slow to
respond to the *first* reads after sitting idle. In a game that shows up as hitches while textures and
levels stream in. Many people notice that running a disk scanner in the
background makes the stutter vanish, because the drive is kept continuously busy.

**Diskuick does the same thing, but gently and only when needed:** a tiny, steady, read-only load on the
drive while your game is running, and nothing the rest of the time.

> [!IMPORTANT]
> **This is a workaround, not a cure, and it only helps if idle wake-up is your actual problem.**
> That's what the built-in **Benchmark & auto-tune** and **Lag check** are for: they measure *your* drive
> instead of asking you to take this on faith. If your drive is nearly full, failing or overheating, or the
> bottleneck is your CPU, RAM or GPU, Diskuick won't fix it, and the app will tell you when it spots those.

<br>

## ⚙️ How it works

```mermaid
flowchart LR
    A([🎮 You launch a game]) --> B[Diskuick notices<br/>the game process]
    B --> C[Tiny read-only nudges<br/>keep the drive awake]
    C --> D([✨ Assets stream in<br/>without wake-up stalls])
    C -.-> E[(📈 Live latency graph<br/>+ stall log)]
    A2([Game closes]) --> F[Nudging stops<br/>automatically]
```

Diskuick reads a small random-data **probe file** with unbuffered I/O (so reads really hit the disk, not
the cache). It never touches your game files, and it only looks at the *names* of running programs.

<br>

## ✨ Features

<table>
<tr>
<td width="50%" valign="top">

### 🚀 Keep-alive engine
- Three intensities: **Light**, **Balanced**, **Heavy**
- **Smart intensity**: starts Light, steps up only while the drive keeps stalling, steps back down when calm
- Starts and stops with your game, automatically
- **Multi-drive** support and **per-game profiles**
- Pause on battery, or only while the game is focused

</td>
<td width="50%" valign="top">

### 🔍 Proves it works
- **Benchmark & auto-tune** finds the lightest setting that actually helps *your* drive
- **Live latency graph** with a red stall line
- **Stall log** and **session reports**: when a game closes, a plain answer to "was it the drive?"
- **Lag marks**: press `Ctrl+Alt+L` the moment a game lags and Diskuick saves what the PC was doing
- **Lag check**: 30 s of real disk, CPU, RAM and GPU sampling, plus optional network ping/loss, and which
  other programs were hammering the drive

</td>
</tr>
<tr>
<td width="50%" valign="top">

### 🎮 Effortless setup
- **Auto-detects games** from Steam, Epic Games and GOG
- Or pick any running program with one click
- Drive health, free-space and temperature tips, with **alerts** when a drive is nearly full or unhealthy
- Optional **game mode**: politely closes programs you choose while you play, reopens them afterwards
- Tray notifications when a game starts or ends

</td>
<td width="50%" valign="top">

### 🎨 Polished
- Modern dark / light / system theme
- 15 languages: English, Filipino, Spanish, French, German, Portuguese (Brazil), Italian, Russian, Chinese (Simplified), Japanese, Korean, Indonesian, Turkish, Vietnamese and Hindi
- Optional on-screen **latency overlay** (can also show CPU, GPU load and FPS), `Ctrl+Alt+O` to toggle it
- **Disk tab**: a WizTree-style space analyzer (folder tree, colour treemap, file types), a safe **disk cleanup** for temp files, caches and crash reports, and a restorable "move to Recycle Bin" for anything big you find
- **Recover tab**: undelete files (like Recuva), deep-scan by file type, and find and restore lost partitions (like DiskGenius). [Details below](#-recover-tab-deleted-files-and-lost-partitions)
- One-click **updates**, checksum-verified
- Installer, portable build, start with Windows

</td>
</tr>
</table>

### Intensity guide

| | What it does | Use it when |
|---|---|---|
| **Light** (default) | Tiny random reads, ~10 per second | Almost always. Least overhead, try this first |
| **Balanced** | Light sequential reads, ~20 per second | Light isn't quite enough on your drive |
| **Heavy** | Continuous, non-stop reads | Last resort. Strongest, but the drive is always busy |

<br>

## 🛟 Recover tab: deleted files and lost partitions

Open the **Recover** tab (run Diskuick as administrator, because reading a raw disk needs it), pick a drive or a
whole disk, choose what to look for and press **Scan**. The tab is translated into all 15 languages.

| Mode | Use it for | What you get |
|---|---|---|
| **Deleted files** | Files you deleted from an **NTFS** drive | Names, folders, sizes and dates, plus a **condition** per file |
| **Deep scan** | When the file table is gone, a quick-formatted drive, or **FAT / exFAT** drives | Files found by their contents, in the unused space. File names are not stored for these |
| **Lost partitions** | A deleted partition, or a disk whose partition table was wiped | The missing partitions, which you can browse or restore |

### Deleted files (like Recuva)
- Lists every deleted file with its original folder, size and date. Tick **Also list files that still exist** to
  include the rest of the drive.
- Each file gets a **condition**: *Good* (nothing has been written over its space), *Partly overwritten*,
  *Overwritten*, or *Not supported* (compressed or encrypted NTFS files).
- Filter by name, show only files likely to be recoverable, select some or **Select all**, and **Recover
  selected**. Files keep their folder structure, dates and are never overwritten (a name clash gets `(2)`).
- If a file has already been zeroed (what an SSD leaves after TRIM), Diskuick says so instead of saving an empty file.

### Deep scan (file carving)
Reads the unused space of a drive (or the whole disk) and recognises files by their structure, working out where
each one ends: **JPEG, PNG, GIF, BMP, PDF, Word/Excel/PowerPoint (docx/xlsx/pptx), ZIP/JAR/APK, ODT, MP4/MOV/M4A,
WAV/AVI/WebP, SQLite, 7z and EXE/DLL**. On an NTFS drive it skips space that is still in use, so it lists
deleted files only. Files come out as `carved_<n>_<offset>.<ext>`. A file stored in several pieces may come out
damaged.

### Lost partitions (like DiskGenius)
- Reads the disk's **MBR or GPT** (including extended/logical partitions and the GPT backup copy) and shows what
  the table already lists.
- Searches for the boot sectors of **NTFS, FAT16/32, exFAT and ext2/3/4** partitions and cross-checks them: an
  NTFS partition counts as confirmed when its file table is where the boot sector says. **Quick** mode looks where
  partitions normally start; **Search every sector** also finds a partition whose first sector was wiped, by using
  its backup boot sector.
- **Browse files in it** opens a lost NTFS partition and lists its files, so you can copy data off without
  touching the disk's layout.
- **Restore partition** adds the selected partitions back to the table. It never changes anything inside a
  partition and never removes or alters existing entries: the old sectors are saved first (in
  `%USERPROFILE%\Diskuick recovered\partition backups`), the write is read back and verified, an
  overlap or range error stops it before anything is written, and **Undo last restore** puts the old table back.
  Windows may need a moment, or Disk Management > Rescan Disks, to show the partition.

### Safety and honest limits
- **Scanning only reads.** The only thing Recover ever writes to a disk is the partition table, and only when you
  press **Restore partition** and confirm.
- **Save to a different drive.** Diskuick refuses to save onto the drive it is recovering from, because that can
  overwrite the data you want back. Stop using that drive until you are done.
- **SSDs and TRIM:** Windows tells an SSD which blocks a deleted file used, and the drive usually erases them
  within seconds to minutes. After that there is nothing to recover, with Diskuick or any other tool. Recovery works
  best on hard disks, USB sticks, SD cards, and on very recently deleted files.
- Not supported: compressed or encrypted NTFS files, BitLocker volumes, and disks with 4K sectors. Recovering the
  boot partition of a disk Windows is running from should be done from another computer.
- Test on a USB stick or an old drive first. Do not experiment with **Restore partition** on your system disk.

---

## 🖼️ Screenshots

<table>
<tr>
<td align="center" width="50%">
<img src="docs/screenshots/games.png" alt="Games tab"><br>
<sub><b>Games</b>: auto-detect, per-game drive and intensity</sub>
</td>
<td align="center" width="50%">
<img src="docs/screenshots/tools.png" alt="Tools tab"><br>
<sub><b>Tools</b>: drive health and auto-tune, measured live</sub>
</td>
</tr>
<tr>
<td align="center" width="50%">
<img src="docs/screenshots/settings.png" alt="Settings tab"><br>
<sub><b>Settings</b>: changes apply instantly, no Save button</sub>
</td>
<td align="center" width="50%" valign="middle">
<img src="docs/screenshots/overlay.png" alt="Latency overlay" width="220"><br>
<sub><b>Optional overlay</b>: a small live readout in a screen corner (off by default)</sub>
</td>
</tr>
</table>

<sub>Game names and usage stats in the screenshots are sample data. Drive health and the benchmark were measured live on the author's PC, whose SSD happens not to stall, so the auto-tune result there says "no idle stalls detected".</sub>

<br>

## 🚀 Quick start

1. **Download** the installer from [Releases](https://github.com/GlensonAnsin/diskuick/releases/latest) and run it (no admin rights needed), or grab the portable zip.
2. Diskuick opens on the **Games** tab. Click **Detect installed games** and tick yours, or use **Add running program…**.
3. *(Recommended)* Open **Tools → Run auto-tune** to find the best intensity for your drive.
4. Close the window. Diskuick keeps working quietly from the **system tray**.

> [!NOTE]
> The app isn't code-signed yet, so Windows SmartScreen may show a warning the first time. Click
> **More info → Run anyway**.

<br>

## ❓ FAQ

<details>
<summary><b>🛡️ Is it safe?</b></summary>

<br>

Yes. Diskuick **only reads**, and only from one small file it creates itself:
`<drive>:\.diskuick\probe.bin` (256 MB of random data, written once). Reads don't wear flash. It never
modifies, scans or reads your game files, and it never injects into or inspects game processes, so it
doesn't interact with anti-cheat. The optional overlay is a separate click-through window, not a hook, so
it appears over windowed and borderless games but not exclusive fullscreen.

The **Recover** tab also only reads your disks while it scans. The one exception is **Restore partition**, which writes the partition table only, after saving the old one and asking you to confirm ([details](#-recover-tab-deleted-files-and-lost-partitions)).

</details>

<details>
<summary><b>🛟 Why did Recover find my files' names but they come out empty or damaged?</b></summary>

<br>

On an SSD, Windows sends TRIM when you delete a file and the drive wipes those blocks, usually within minutes.
The file's name is still in the file table, but its data is zeros. Diskuick reports such files as already wiped. It
works much better on hard disks, USB sticks and SD cards, and the sooner you scan after deleting, the better. A
**Partly overwritten** or **Overwritten** condition means new files were written over the space.

</details>

<details>
<summary><b>🧩 Can I recover a whole deleted partition?</b></summary>

<br>

Often, yes. Choose the **whole disk** (for example "Disk 1"), then **Lost partitions**. If it is not listed, try
**Search every sector**. You can first **Browse files in it** to confirm it is the right one, then **Restore
partition**. The old partition table is backed up and you can undo the restore. Do not write anything to the
disk before restoring.

</details>

<details>
<summary><b>🌐 Does it use the internet?</b></summary>

<br>

Only to check GitHub for a newer release (you can turn this off in Settings). Nothing about you or your PC
is sent. Updates install only when you click **Update now**, only from GitHub's own HTTPS hosts, and only
if the download matches the release's SHA-256 checksum.

The one other case is the **optional network check**: if you type a host in Settings, the Lag check and lag
marks open a normal TCP connection to it to time the ping. It's empty (off) by default.

</details>

<details>
<summary><b>🤔 Will it fix my game's lag?</b></summary>

<br>

Only if the cause is your drive waking from idle. Run **Tools → Run auto-tune**: if the *None* row shows
slow first reads and a keep-alive row shows fast ones, it will help. If not, try the **Lag check** while
playing: it tells you whether the disk, CPU, memory or GPU looks like the bottleneck (network isn't
measured).

</details>

<details>
<summary><b>🎮 Is "game mode" safe? What does it close?</b></summary>

<br>

Only programs **you** add in Settings → Game mode, and only when one of your listed games starts. Diskuick
asks their windows to close the same way clicking the X would, so a program with unsaved work can still show
its "save changes?" prompt. Nothing is force-closed, system programs are on a built-in block list, and only
programs that really closed are reopened when the game ends. If Diskuick itself quits mid-game, they are not
reopened. It's off until you add a program.

</details>

<details>
<summary><b>⌨️ What are the keyboard shortcuts?</b></summary>

<br>

`Ctrl+Alt+L` marks a lag moment (also in the tray menu: **Mark lag now**), and `Ctrl+Alt+O` shows or hides the
overlay. They work while a game has focus and need no admin rights. Turn them off in Settings if another
program uses the same keys.

</details>

<details>
<summary><b>📁 Where does it store data? How do I uninstall?</b></summary>

<br>

Settings, stats, the stall log, session reports and lag marks live in `%APPDATA%\diskuick\`. Uninstall from **Windows Settings → Apps**
(or the Start menu); it also removes that folder. For the portable build, delete the exe and, if you want,
the `.diskuick` folder on each drive (or run `python diskuick.py clean D`).

</details>

<details>
<summary><b>🌡️ Why are temperature and wear "n/a"?</b></summary>

<br>

Windows only exposes them to Administrators on most PCs. Run Diskuick as administrator if you want them.

</details>

<br>

## 🧰 For developers

<details>
<summary><b>Command line</b></summary>

<br>

```powershell
python diskuick.py bench D                    # idle-latency test with and without keep-alive
python diskuick.py run D --process game.exe   # keep a drive awake while a program runs
python diskuick.py clean D                    # delete the probe file
```

</details>

<details>
<summary><b>Build from source</b></summary>

<br>

Requires Python 3.12+ on Windows.

```powershell
.\build.ps1             # runs the tests, then builds dist\Diskuick.exe + portable zip (+ installer)
.\build.ps1 -SkipTests
python -m unittest discover -s tests
python docs\make_screenshots.py   # regenerate the README screenshots
```

The installer needs [Inno Setup 6](https://jrsoftware.org/isinfo.php) (free). Optional code signing:
set `DISKUICK_SIGN_PFX` / `DISKUICK_SIGN_PASSWORD` before building (needs `signtool.exe`).

</details>

<details>
<summary><b>Project layout</b></summary>

<br>

| File | Purpose |
|---|---|
| `diskuick.py` | Engine: unbuffered reads, keep-alive thread, benchmark, CLI |
| `controller.py` | Decides which drives to keep awake (games, drives, battery, focus) |
| `games.py` | Steam / Epic / GOG game detection |
| `diskscan.py`, `mftscan.py`, `cleanup.py`, `disk_ui.py` | Disk analyzer (folder walk, NTFS file-table scan, treemap layout), safe cleanup categories, and the Disk tab |
| `health.py`, `lagcheck.py`, `sysmon.py`, `netcheck.py` | Drive health, the "why am I lagging" analysis, GPU/disk-user sampling, optional ping |
| `adaptive.py`, `alerts.py`, `gamemode.py`, `hotkeys.py` | Smart intensity, drive alerts, game mode, global shortcuts |
| `rawdisk.py`, `undelete.py`, `carve.py`, `partscan.py`, `recover_ui.py`, `recover_text.py` | Recover tab: read-only raw disk access, NTFS undelete, file carving, partition-table reading / search / restore, and the tab itself |
| `app_ui.py`, `widgets.py`, `overlay.py` | The window (CustomTkinter) and the optional overlay |
| `diskuick_tray.py` | Entry point: tray icon, config, autostart, updates |
| `updater.py` | Release check and checksum-verified one-click update |
| `logo.py`, `make_icon.py` | The one logo, used for exe, tray and window icons |
| `installer.iss`, `build.ps1` | Inno Setup script and the build pipeline |

</details>

<details>
<summary><b>Publishing a release</b></summary>

<br>

1. Bump `VERSION` in `version.py`, then run `.\build.ps1`.
2. Create a GitHub release tagged `v<version>` and attach **all** of
   `dist\Diskuick-Setup-<version>.exe`, `dist\Diskuick-Setup-<version>.exe.sha256` and
   `dist\Diskuick-portable-<version>.zip`:
   ```powershell
   gh release create v1.4.1 dist\Diskuick-Setup-1.4.1.exe dist\Diskuick-Setup-1.4.1.exe.sha256 dist\Diskuick-portable-1.4.1.zip --title "Diskuick 1.4.1"
   ```
3. Installed copies then offer **Update now**; the portable exe offers **Download**.

</details>

<br>

## 🧭 Known limitations

- **Not code-signed**, so SmartScreen may warn (a certificate costs money).
- **Game detection** picks the largest non-installer `.exe` in a game folder, which is a best guess; fix it in the Games tab if a game doesn't trigger.
- **Lag check** measures the network only if you set a host, and the GPU only where Windows exposes its GPU counters (it doesn't read GPU temperature or clocks). The "other programs using the drive" list is partial without admin rights, because Windows hides some processes.
- **Overlay** doesn't show over exclusive-fullscreen games (for example Battlefield 3), because Windows draws nothing above them and Diskuick deliberately never injects into games. Switch the game to borderless or windowed (in BF3, press Alt+Enter) to see it.
- **FPS counter** (optional) needs Diskuick to run as administrator, because Windows only lets administrators read frame events.
- **Disk analyzer**: when Diskuick runs as administrator on an NTFS drive it reads the file table (MFT) directly, which also sees protected folders and counts hard-linked files once; any problem falls back to a normal multi-threaded folder walk. On a fast SSD both take roughly 10-20 seconds for ~1 million files; the file table pays off more on slower or busy drives. Without admin rights, protected folders are skipped. **Disk cleanup** only removes fixed categories (temp files, caches, crash dumps, Recycle Bin). The analyzer can move one chosen file or folder to the Recycle Bin (restorable); Windows folders, drive roots and user profiles are refused.
- **Recover** works from raw disk reads, so it needs administrator rights. After TRIM, an SSD has usually erased deleted data. Compressed/encrypted NTFS files, BitLocker volumes and 4K-sector disks are not supported, and carved files stored in pieces may be damaged. It has been tested on synthetic disk images, so try it on a spare drive before relying on it.
- **Game mode** only asks windows to close, so programs that live in the tray or ignore the request stay open.
- **Translations** are best-effort and would benefit from native speakers' review (`i18n_*.py`).

<br>

## 📄 License

Released under the [MIT License](LICENSE). Copyright © 2026 GlensonAnsin.

### Third-party software

Diskuick ships [PresentMon](https://github.com/GameTechDev/PresentMon) (`PresentMon.exe`), used for the overlay's
optional FPS counter. Copyright (C) 2017-2024 Intel Corporation, released under the
[MIT License](https://github.com/GameTechDev/PresentMon/blob/main/LICENSE.txt).

<div align="center">

Made for gamers with slow-waking SSDs. 💚

</div>
