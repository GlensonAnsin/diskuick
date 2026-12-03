"""Filipino (Tagalog) strings. Best-effort translation - please have a native speaker review.

Keys are the exact English UI strings; anything missing simply shows in English.
Keep {placeholders} unchanged.
"""
from i18n import FIL

FIL.update({
    # tabs / headings
    "Dashboard": "Dashboard", "Games": "Mga Laro", "Tools": "Mga Gamit", "Settings": "Mga Setting",
    "Keeps your drive awake while you play": "Pinapanatiling gising ang drive mo habang naglalaro",
    "Recent stalls": "Mga kamakailang pagtigil", "Drive health": "Kalusugan ng drive",
    "Lag check": "Pagsusuri ng lag", "Benchmark & auto-tune": "Benchmark at auto-tune",
    "Behaviour": "Pag-uugali", "Appearance": "Itsura", "When to run": "Kailan tatakbo",
    "Default intensity": "Default na lakas", "Live read latency": "Live na bilis ng pagbasa",
    # status
    "Active": "Aktibo", "Waiting": "Naghihintay", "Off": "Patay", "Error": "Error",
    "Disabled": "Naka-disable", "Idle": "Walang ginagawa", "Starting": "Nagsisimula",
    "Paused while on battery": "Naka-pause habang naka-baterya",
    "Choose a drive in Settings": "Pumili ng drive sa Settings",
    "Add games in the Games tab": "Magdagdag ng laro sa tab na Mga Laro",
    "Waiting for a game to start": "Naghihintay na magsimula ang laro",
    "Waiting for a game window to be in focus": "Naghihintay na nasa harapan ang window ng laro",
    # dashboard
    "Kept awake": "Oras na gising", "Sessions": "Mga session", "Stalls logged": "Naitalang pagtigil",
    "Enabled": "Naka-on", "No stalls recorded yet.": "Wala pang naitalang pagtigil.",
    "Each point is the slowest read in that second. Spikes above the red line are stalls - moments the drive hesitated.":
        "Ang bawat tuldok ay ang pinakamabagal na pagbasa sa segundong iyon. Ang pagtaas sa itaas ng pulang linya ay pagtigil - mga sandaling nag-atubili ang drive.",
    "Start a game (or choose “Always on”) to see live latency.":
        "Magsimula ng laro (o piliin ang “Laging naka-on”) para makita ang live na bilis.",
    "Waiting for data...": "Naghihintay ng datos...", "stall": "tigil", "now": "ngayon",
    "Update available": "May bagong bersyon", "Download": "I-download",
    # games
    "Detect installed games": "Hanapin ang mga naka-install na laro", "Scanning...": "Naghahanap...",
    "Add running program…": "Magdagdag ng tumatakbong programa",
    "or type a program name, e.g. game.exe": "o i-type ang pangalan ng programa, hal. game.exe",
    "Add": "Idagdag", "Drive": "Drive", "Intensity": "Lakas", "Default": "Default",
    "No games yet.\nClick “Detect installed games” to find them automatically.":
        "Wala pang laro.\nI-click ang “Hanapin ang mga naka-install na laro” para awtomatikong makita ang mga ito.",
    "Pick a running program": "Pumili ng tumatakbong programa",
    "Open your game first, then pick it here.": "Buksan muna ang laro mo, saka piliin dito.",
    "Search...": "Maghanap...", "Nothing found": "Walang nakita", "Detected games": "Mga nakitang laro",
    "No new games found.": "Walang bagong larong nakita.",
    "Looked in Steam, Epic Games and GOG. You can still add a game with “Add running program” or by typing its exe name.":
        "Hinanap sa Steam, Epic Games at GOG. Maaari mo pa ring idagdag ang laro gamit ang “Magdagdag ng tumatakbong programa” o sa pag-type ng pangalan ng exe nito.",
    "Choose the games to keep your drive awake for.": "Piliin ang mga larong gusto mong panatilihing gising ang drive.",
    "The program name is a best guess - check it if a game doesn't trigger.":
        "Hula lang ang pangalan ng programa - suriin ito kung hindi gumana ang isang laro.",
    "Select all": "Piliin lahat", "Add selected": "Idagdag ang napili", "Close": "Isara",
    # tools
    "Drive to inspect": "Drive na susuriin", "Refresh": "I-refresh", "Restart as administrator": "I-restart bilang administrator", "Reading drive info...": "Binabasa ang impormasyon ng drive...",
    "What Windows knows about this drive, with plain-language advice.":
        "Ang alam ng Windows tungkol sa drive na ito, kasama ang simpleng payo.",
    "Health": "Kalusugan", "Temperature": "Temperatura", "Wear": "Pagkasira", "Powered on": "Oras na bukas",
    "n/a": "wala", "{free} GB free of {total} GB": "{free} GB ang libre sa {total} GB",
    "Measures how long the first read takes after the drive has been idle, with and without keep-alive, then picks the lightest setting that helps. Takes about 2 minutes. Don't run a game meanwhile.":
        "Sinusukat kung gaano katagal ang unang pagbasa pagkatapos magpahinga ng drive, mayroon at walang keep-alive, saka pipiliin ang pinakamagaan na setting na nakakatulong. Tumatagal ng mga 2 minuto. Huwag munang maglaro habang tumatakbo ito.",
    "Run auto-tune": "Patakbuhin ang auto-tune", "Preparing…": "Naghahanda…", "Cancel": "Kanselahin",
    "Cancelled.": "Nakansela.", "Test failed": "Pumalya ang pagsusuri", "Keep-alive": "Keep-alive",
    "avg ms": "avg ms", "p95 ms": "p95 ms", "max ms": "max ms", "None": "Wala",
    "Keep-alive removes the idle stalls. Recommended setting: {p}.":
        "Inaalis ng keep-alive ang mga pagtigil kapag idle. Inirerekomendang setting: {p}.",
    "No idle stalls detected on this drive - it wakes up fast. Keep-alive probably won't help here.":
        "Walang nakitang pagtigil sa drive na ito - mabilis itong magising. Malamang hindi makakatulong ang keep-alive dito.",
    "This drive hesitates after idling, but keep-alive didn't clearly help. The cause may be elsewhere - try the Lag check.":
        "Nag-aatubili ang drive na ito pagkatapos mag-idle, pero hindi malinaw na nakatulong ang keep-alive. Maaaring nasa iba ang sanhi - subukan ang Pagsusuri ng lag.",
    "Use {p} as default": "Gamitin ang {p} bilang default", "Saved.": "Na-save.",
    "Switch to your game right after pressing Start. After 10 seconds Diskuick watches your real disk, CPU and memory for 30 seconds and tells you what looks wrong.":
        "Lumipat sa laro mo pagkatapos pindutin ang Start. Pagkalipas ng 10 segundo, babantayan ng Diskuick ang totoong disk, CPU at memory mo sa loob ng 30 segundo at sasabihin kung ano ang mukhang may problema.",
    "Start lag check": "Simulan ang pagsusuri ng lag",
    "Starting in {s}s - switch to your game now…": "Magsisimula sa {s}s - lumipat na sa laro mo…",
    "Measuring… keep playing": "Sumusukat… ituloy ang paglalaro",
    "Indicative only - network isn't measured.": "Pahiwatig lang - hindi nasusukat ang network.",
    # settings
    "Only while gaming": "Habang naglalaro lang", "Always on": "Laging naka-on",
    "Starts automatically when one of your games opens and stops when it closes. Add games in the Games tab.":
        "Awtomatikong nagsisimula kapag may nabuksang laro at humihinto kapag isinara ito. Magdagdag ng laro sa tab na Mga Laro.",
    "Runs the whole time Diskuick is open. Simple, but keeps the drive busy even when idle.":
        "Tumatakbo habang bukas ang Diskuick. Simple, pero laging may ginagawa ang drive kahit idle.",
    "Drives to keep awake": "Mga drive na papanatilihing gising",
    "How hard to nudge the drive. Games can override this.": "Gaano kalakas gigisingin ang drive. Maaaring baguhin ito ng bawat laro.",
    "Light": "Magaan", "Balanced": "Katamtaman", "Heavy": "Mabigat",
    "Tiny random reads, about 10 per second. Least overhead - try this first.":
        "Maliliit na random na pagbasa, mga 10 kada segundo. Pinakamagaan - subukan ito muna.",
    "Light sequential reads, about 20 per second. For drives that need a bit more.":
        "Magagaan na sunud-sunod na pagbasa, mga 20 kada segundo. Para sa mga drive na kailangan ng kaunti pa.",
    "Non-stop reads. Strongest effect, but the drive is always busy.":
        "Tuloy-tuloy na pagbasa. Pinakamalakas ang epekto, pero laging abala ang drive.",
    "Seconds between reads (advanced)": "Segundo sa pagitan ng pagbasa (advanced)", "default": "default",
    "Enter a positive number, or leave empty for the default.": "Maglagay ng positibong numero, o iwanang blangko para sa default.",
    "Pause on battery": "I-pause kapag naka-baterya", "Laptops: don't keep the drive busy when unplugged.":
        "Para sa laptop: huwag panatilihing abala ang drive kapag hindi nakasaksak.",
    "Only while the game is focused": "Kapag nasa harapan lang ang laro",
    "Pauses when you alt-tab away from the game.": "Napo-pause kapag nag-alt-tab ka palayo sa laro.",
    "Notify when a game starts": "Magpaalam kapag nagsimula ang laro", "A small tray notification.": "Maliit na abiso sa tray.",
    "Start with Windows": "Magsimula kasabay ng Windows", "Runs quietly in the tray at login.": "Tahimik na tumatakbo sa tray pag-login.",
    "Theme": "Tema", "System": "Sistema", "Dark": "Madilim", "Light theme": "Maliwanag", "Language": "Wika",
    "Check for updates": "Tingnan kung may update",
    "Only the repository name is contacted; nothing about you is sent.":
        "Pangalan lang ng repository ang kinokontak; walang ipinapadalang impormasyon tungkol sa iyo.",
    "Update checks are off until a release repository is set.": "Naka-off ang pagtingin ng update hanggang may nakatakdang release repository.",
    "Open data folder": "Buksan ang folder ng datos", "Open stall log": "Buksan ang log ng pagtigil",
    "Smart intensity is on: it picks the level for you. Turn it off to choose one yourself.":
        "Naka-on ang Smart intensity: ito na ang pipili ng antas. I-off ito para ikaw ang pumili.",
    "Smart": "Smart",
    "Restart as administrator for a fast scan": "I-restart bilang administrator para sa mabilis na scan",
    "Shows what is taking up space, biggest first. Nothing is changed or deleted here. Running as administrator reads the drive's file table directly (like WizTree), which takes seconds; otherwise it reads folders one by one, which can take a minute or two.":
        "Ipinapakita kung ano ang pinakamalaki sa space. Walang binabago o binubura dito. Kapag naka-administrator, direktang binabasa ang file table ng drive (tulad ng WizTree) at ilang segundo lang; kung hindi, isa-isang binabasa ang mga folder, na maaaring umabot ng isa o dalawang minuto.",
    "Took {s} s.": "Tumagal ng {s} s.",
    # game rename
    "Rename game": "Palitan ang pangalan ng laro", "Name to show for": "Pangalang ipapakita para sa",
    # overlay
    "Latency overlay": "Overlay ng latency",
    "A small live readout in a screen corner while the drive is being kept awake (a game is running, or Always on). It's a separate window that never touches the game, and shows over windowed and borderless games. It can't show over exclusive fullscreen (for example Battlefield 3): switch that game to borderless or windowed.":
        "Maliit na live na pagbasa sa sulok ng screen habang pinapanatiling gising ang drive (may tumatakbong laro, o naka-Always on). Hiwalay itong window na hindi ginagalaw ang laro, at lumalabas sa windowed at borderless na laro. Hindi ito lalabas sa exclusive fullscreen (halimbawa, Battlefield 3): ilipat ang laro sa borderless o windowed.",
    "Show overlay while a game runs": "Ipakita ang overlay habang may laro", "Position": "Posisyon", "Preview": "Pasilip",
    "Top left": "Kaliwang itaas", "Top right": "Kanang itaas", "Bottom left": "Kaliwang ibaba", "Bottom right": "Kanang ibaba",
    # updates
    "Update now": "I-update na", "Downloading… {p}%": "Dina-download… {p}%", "Update failed": "Pumalya ang update",
    "Retry": "Subukan muli", "Check now": "Tingnan ngayon", "Checking…": "Tinitingnan…",
    "You're up to date.": "Napapanahon na ang bersyon mo.", "Couldn't check for updates.": "Hindi nakapag-check ng update.",
    "Update available: {v}": "May bagong bersyon: {v}",
    # tray
    "Open Diskuick": "Buksan ang Diskuick", "Quit": "Isara", "Keeping drive {d}: awake": "Pinapanatiling gising ang drive {d}:",
    "Could not change startup setting": "Hindi mabago ang setting ng pagsisimula",
    # 1.3 features (best-effort)
    "Last sessions": "Mga huling session",
    "Was it the drive? A summary of your last play sessions.":
        "Drive ba ang may sala? Buod ng mga huli mong session ng paglalaro.",
    "No sessions recorded yet. A report appears when a game closes.":
        "Wala pang naitalang session. May lalabas na ulat kapag nagsara ang laro.",
    "Worst read": "Pinakamabagal na read", "stalls": "pagtigil", "peak": "pinakamataas", "ping": "ping",
    "Lag marks": "Mga markang lag",
    "Press Ctrl+Alt+L (or use the tray menu) the moment a game lags. Diskuick saves what the PC was doing right then.":
        "Pindutin ang Ctrl+Alt+L (o gamitin ang tray menu) sa mismong oras na nag-lag ang laro. "
        "Sine-save ng Diskuick ang ginagawa ng PC sa sandaling iyon.",
    "No lag marked yet.": "Wala pang namarkahang lag.",
    "Mark lag now": "Markahan ang lag ngayon", "Lag marked": "Namarkahan ang lag",
    "Session ended": "Natapos ang session", "Closed to free resources": "Isinara para magkaroon ng espasyo",
    "Smart intensity": "Matalinong lakas",
    "Starts Light and steps up only while the drive keeps stalling, then steps back down when it's calm. "
    "Ignores the choice above (a game's own setting still wins).":
        "Nagsisimula sa Light at tumataas lang habang patuloy na tumitigil ang drive, saka bumababa kapag "
        "kalmado na. Hindi pinapansin ang pinili sa itaas (mas mataas pa rin ang setting ng mismong laro).",
    "Drive alerts": "Mga babala sa drive",
    "Tell me when the game drive is nearly full or no longer healthy.":
        "Sabihan ako kapag halos puno na ang drive ng laro o hindi na malusog.",
    "Keyboard shortcuts": "Mga shortcut sa keyboard",
    "Ctrl+Alt+L marks a lag moment. Ctrl+Alt+O shows or hides the overlay.":
        "Minamarkahan ng Ctrl+Alt+L ang sandali ng lag. Ipinapakita o itinatago ng Ctrl+Alt+O ang overlay.",
    "Show overlay while the drive is kept awake": "Ipakita ang overlay habang gising ang drive",
    "Also show CPU and GPU load": "Ipakita rin ang load ng CPU at GPU",
    "Also show FPS": "Ipakita rin ang FPS",
    "Needs PresentMon.exe next to Diskuick.exe and Diskuick running as administrator.":
        "Kailangan ng PresentMon.exe sa tabi ng Diskuick.exe at ng Diskuick na tumatakbo bilang administrator.",
    "Network check (optional)": "Pagsusuri ng network (opsyonal)",
    "Adds ping and packet loss to the Lag check and lag marks. Type a server you play on, or any host such as "
    "1.1.1.1. Diskuick only opens a normal connection to it, a few times a second during a check. Leave empty "
    "to keep it off.":
        "Nagdaragdag ng ping at packet loss sa Lag check at mga markang lag. Mag-type ng server na nilalaro mo, "
        "o anumang host tulad ng 1.1.1.1. Normal na koneksyon lang ang binubuksan ng Diskuick, ilang beses "
        "bawat segundo habang may pagsusuri. Iwanang walang laman para patayin.",
    "Host": "Host",
    "Enter a host name or address, optionally with :port.":
        "Maglagay ng pangalan o address ng host, maaaring may :port.",
    "Game mode (optional)": "Game mode (opsyonal)",
    "When one of your games starts, politely ask these programs to close (they can still ask you to save), and "
    "reopen them when the game ends. Nothing is force-closed.":
        "Kapag nagsimula ang isa sa mga laro mo, magalang na hihilingin sa mga programang ito na magsara "
        "(maaari pa rin silang magtanong kung ise-save), at bubuksan muli pagkatapos ng laro. "
        "Walang pwersahang isinasara.",
    "No programs chosen.": "Walang napiling programa.", "Remove": "Alisin",
    "That program is protected and can't be closed.": "Protektado ang programang iyon at hindi maisasara.",
    "Reopen them afterwards": "Buksan muli pagkatapos",
})

FIL.update({
    "Disk": "Disk", "Drive to analyze": "Drive na susuriin", "Scan": "I-scan", "Stop": "Ihinto",
    "Stopping...": "Hinihinto...", "Up": "Pataas", "Name": "Pangalan", "Size": "Laki", "Files": "Mga file",
    "% of parent": "% ng parent", "Open in Explorer": "Buksan sa Explorer",
    "Open this folder here": "Buksan ang folder na ito dito",
    "Disk space analyzer": "Taga-suri ng espasyo sa disk",
    "Shows what is taking up space, biggest first. It reads folders one by one, so a big drive takes a minute "
    "or two. Nothing is changed or deleted here.":
        "Ipinapakita kung ano ang kumakain ng espasyo, pinakamalaki muna. Isa-isang binabasa ang mga folder, kaya "
        "isa hanggang dalawang minuto ang malaking drive. Walang binabago o binubura rito.",
    "Press Scan to start.": "Pindutin ang I-scan para magsimula.",
    "Scan a drive to see its map here.": "Mag-scan ng drive para makita ang mapa nito rito.",
    "Scanning {drive}: ...": "Sina-scan ang {drive}: ...",
    "Scanning {drive}: {files} files, {size} so far": "Sina-scan ang {drive}: {files} file, {size} pa lang",
    "Found {size} in {files} files and {folders} folders.":
        "Nakita ang {size} sa {files} file at {folders} folder.",
    "Drive used: {used}.": "Gamit na sa drive: {used}.",
    "Stopped early, so this is partial.": "Huminto nang maaga, kaya hindi kumpleto ito.",
    "Some folders are protected; run as administrator to include them.":
        "May mga protektadong folder; patakbuhin bilang administrator para maisama ang mga ito.",
    "File types": "Mga uri ng file",
    "Which kinds of files use the most space on this drive.": "Anong mga uri ng file ang pinakamalaki sa drive na ito.",
    "Disk cleanup": "Paglilinis ng disk",
    "Removes only safe, regenerable leftovers: temporary files, caches and crash reports. Your own files are "
    "never touched. Tick what you want, check the sizes, then clean.":
        "Ligtas at nabubuo-muling tira lang ang inaalis: temporary file, cache at crash report. Hindi ginagalaw ang "
        "sarili mong mga file. Piliin ang gusto mo, tingnan ang laki, saka maglinis.",
    "Check sizes": "Tingnan ang laki", "Checking sizes...": "Tinitingnan ang laki...",
    "Clean selected": "Linisin ang napili", "Cleaning...": "Naglilinis...",
    "Tick at least one item first.": "Pumili muna ng kahit isa.",
    "Ticked items would free about {size}.": "Makakapagbakante ang mga napili ng mga {size}.",
    "The Recycle Bin is emptied permanently.": "Permanenteng iwawalan ng laman ang Recycle Bin.",
    "Remove about {size} from:\n\n{names}{note}\n\nContinue?":
        "Aalisin ang mga {size} mula sa:\n\n{names}{note}\n\nIpagpatuloy?",
    "Freed {size} ({files} files). Items in use were skipped.":
        "Nabakante ang {size} ({files} file). Nilaktawan ang mga ginagamit pa.",
    # cleanup categories
    "Temporary files": "Mga temporary file",
    "Left behind by programs in your Temp folder.": "Naiwan ng mga programa sa iyong Temp folder.",
    "Windows temporary files": "Mga temporary file ng Windows",
    "Windows' own Temp folder. Run as admin to clear all of it.":
        "Mismong Temp folder ng Windows. Patakbuhin bilang admin para malinis lahat.",
    "Thumbnail cache": "Cache ng thumbnail",
    "Explorer rebuilds the picture previews when needed.": "Binubuo ulit ng Explorer ang mga preview kapag kailangan.",
    "Crash dumps and error reports": "Mga crash dump at error report",
    "Diagnostic files from programs that crashed.": "Mga diagnostic file mula sa mga programang nag-crash.",
    "Browser caches": "Mga cache ng browser",
    "Chrome, Edge and Brave caches. Sites load a little slower once.":
        "Mga cache ng Chrome, Edge at Brave. Medyo babagal nang minsan ang pag-load ng mga site.",
    "Shader caches": "Mga cache ng shader",
    "GPU shader caches. Games may stutter briefly the next time they start while these are rebuilt.":
        "Mga cache ng shader ng GPU. Maaaring mag-stutter sandali ang mga laro sa susunod na bukas habang binubuo ito.",
    "Recycle Bin": "Recycle Bin",
    "Permanently deletes what is in the Recycle Bin.": "Permanenteng binubura ang laman ng Recycle Bin.",
})

FIL.update({
    "Move to Recycle Bin": "Ilipat sa Recycle Bin", "folder": "folder", "file": "file",
    "Move this {kind} to the Recycle Bin?\n\n{path}\n{size}\n\nYou can restore it from the Recycle Bin.":
        "Ilipat ang {kind} na ito sa Recycle Bin?\n\n{path}\n{size}\n\nMaibabalik mo ito mula sa Recycle Bin.",
    "Moving to the Recycle Bin...": "Inililipat sa Recycle Bin...",
    "Could not move it to the Recycle Bin (in use, protected or cancelled).":
        "Hindi mailipat sa Recycle Bin (ginagamit, protektado o kinansela).",
    "Moved {size} to the Recycle Bin. Scan again to refresh the file types.":
        "Nailipat ang {size} sa Recycle Bin. Mag-scan ulit para ma-refresh ang mga uri ng file.",
})

FIL.update({
    "Fast scan (NTFS file table).": "Mabilis na scan (NTFS file table).",
    "Run Diskuick as administrator for a much faster scan.":
        "Patakbuhin ang Diskuick bilang administrator para sa mas mabilis na scan.",
})

FIL.update({"Folders": "Mga Folder", "Free": "Libre"})
FIL.update({
    "Checks whether your internet could be behind the lag. Type 1.1.1.1 to check your general connection, or the address of a server you play on (the :port is optional and defaults to 443). During a Lag check (and when you mark a lag) Diskuick measures ping (how long the server takes to answer) and packet loss (answers that never arrive), so you can tell a network problem from a drive problem. Only a normal connection is opened, a few times a second, and nothing about you is sent. Leave empty to keep it off.":
        "Sinusuri kung ang internet mo ang dahilan ng lag. I-type ang 1.1.1.1 para suriin ang pangkalahatang koneksyon mo, o ang address ng server na nilalaruan mo (opsyonal ang :port at 443 ang default). Habang may Lag check (at kapag nagmarka ka ng lag), sinusukat ng Diskuick ang ping (gaano katagal sumagot ang server) at packet loss (mga sagot na hindi dumarating), para malaman mo kung problema ng network o ng drive. Normal na koneksyon lang ang binubuksan, ilang beses kada segundo, at walang ipinapadala tungkol sa iyo. Iwanang walang laman para panatilihing naka-off.",
    "e.g. 1.1.1.1": "hal. 1.1.1.1",
})

# Recover tab
FIL.update({
    "Recover": "I-recover",
    "Recover files and partitions": "I-recover ang mga file at partition",
    "Finds deleted files (like Recuva) and lost partitions (like DiskGenius). Scanning only reads the disk. Save recovered files to a DIFFERENT drive, and stop using the drive you are recovering from: anything written to it can overwrite what you want back. On an SSD, deleted data is usually wiped within minutes (TRIM), so recovery from one often finds only names.": "Hinahanap ang mga nabura na file (tulad ng Recuva) at nawalang partition (tulad ng DiskGenius). Binabasa lang ng pag-scan ang disk. I-save ang mga na-recover na file sa IBANG drive at itigil ang paggamit sa drive na ni-re-recover: anumang isulat dito ay maaaring mag-overwrite sa gusto mong maibalik. Sa SSD, karaniwang nabubura ang mga nabura na data sa loob ng ilang minuto (TRIM), kaya madalas na pangalan lang ang nakikita.",
    "Reading a raw disk needs administrator rights.": "Kailangan ng karapatan ng administrator para direktang basahin ang isang disk.",
    "Also list files that still exist": "Ilista rin ang mga file na nandoon pa",
    "Search every sector (slow, finds more)": "Hanapin sa bawat sector (mabagal, mas maraming nahahanap)",
    "Choose a drive or disk, pick what to look for and press Scan.": "Pumili ng drive o disk, piliin kung ano ang hahanapin at pindutin ang I-scan.",
    "Results": "Mga resulta",
    "Filter by name or type": "I-filter ayon sa pangalan o uri",
    "Likely recoverable only": "Mga posibleng ma-recover lang",
    "Save to:": "I-save sa:",
    "Browse": "Mag-browse",
    "Recover selected": "I-recover ang mga napili",
    "Open folder": "Buksan ang folder",
    "Browse files in it": "Tingnan ang mga file nito",
    "Restore partition": "I-restore ang partition",
    "Undo last restore": "I-undo ang huling pag-restore",
    "Disk {n}  ·  {size}  (whole disk)": "Disk {n}  ·  {size}  (buong disk)",
    "{what}: {pct}%  ·  {found} found": "{what}: {pct}%  ·  {found} ang nahanap",
    "Run Diskuick as administrator to read a raw disk.": "Patakbuhin ang Diskuick bilang administrator para direktang basahin ang isang disk.",
    "Deleted-file listing needs an NTFS drive. Use Deep scan for other drives, or Lost partitions on a whole disk.": "Kailangan ng NTFS drive para sa listahan ng mga nabura na file. Gamitin ang Malalim na scan para sa ibang drive, o Mga nawalang partition para sa buong disk.",
    "Choose a whole disk (\"Disk N\") to search for lost partitions.": "Pumili ng buong disk (\"Disk N\") para maghanap ng mga nawalang partition.",
    "Starting...": "Sinisimulan...",
    "{n} files found, {good} likely to recover intact.": "{n} file ang nahanap, {good} dito ang malamang na ma-recover nang buo.",
    "Stopped early.": "Maagang huminto.",
    "Nothing found: this drive may have been cleared by TRIM.": "Walang nahanap: maaaring nilinis na ng TRIM ang drive na ito.",
    "{n} files found by their contents.": "{n} file ang nahanap batay sa nilalaman.",
    "Names and folders are not stored for these. Fragmented files may be damaged.": "Hindi sine-save ang pangalan at folder ng mga ito. Maaaring sira ang mga pira-pirasong file.",
    "This disk has a {scheme} partition table with {n} partition(s).": "May {scheme} partition table ang disk na ito na may {n} partition.",
    "This disk has no partition table.": "Walang partition table ang disk na ito.",
    "{n} missing partition(s) found.": "{n} nawawalang partition ang nahanap.",
    "No missing partitions found.": "Walang nawawalang partition na nahanap.",
    "Try \"Search every sector\".": "Subukan ang \"Hanapin sa bawat sector\".",
    "showing {shown} of {total}": "ipinapakita ang {shown} sa {total}",
    "Select the files to recover first (Select all, or click rows).": "Piliin muna ang mga file na ire-recover (Piliin lahat, o i-click ang mga hilera).",
    "Save to a different drive than {drive}: it is the one being recovered.": "Mag-save sa drive na hindi {drive}: iyon ang drive na ni-re-recover.",
    "Choose a folder to save to.": "Pumili ng folder na pagse-save-an.",
    "Recovered {n} file(s) to {dest}.": "{n} file ang na-recover sa {dest}.",
    "{n} were already wiped (zeros), typical after an SSD ran TRIM; nothing to save.": "{n} ang burado na (puro zero), karaniwan pagkatapos mag-TRIM ng SSD; walang mase-save.",
    "{n} compressed or encrypted files are not supported.": "Hindi sinusuportahan ang {n} file na naka-compress o naka-encrypt.",
    "{n} could not be saved (disk full or access denied).": "{n} ang hindi na-save (puno ang disk o tinanggihan ang access).",
    "Select one partition to browse.": "Pumili ng isang partition na titingnan.",
    "Browsing deleted files works on NTFS partitions. Use Deep scan for others.": "Gumagana ang pagtingin sa mga nabura na file sa mga NTFS partition. Gamitin ang Malalim na scan para sa iba.",
    "Reading the partition's file table...": "Binabasa ang file table ng partition...",
    "Select the partitions to restore first.": "Piliin muna ang mga partition na ire-restore.",
    "Add {names} back to this disk's {scheme} partition table?\n\nOnly the partition table is written, nothing inside any partition. The old table is saved first and \"Undo last restore\" puts it back.\n\nContinue?": "Idagdag muli ang {names} sa {scheme} partition table ng disk na ito?\n\nPartition table lang ang isusulat, walang gagalawin sa loob ng anumang partition. Sine-save muna ang lumang table at ibabalik ito ng \"I-undo ang huling pag-restore\".\n\nTumuloy?",
    "Could not write the partition table: {err}": "Hindi maisulat ang partition table: {err}",
    "Restored {n} partition(s). Windows may take a moment (or need Disk Management > Rescan Disks) to show them. Backup of the old table: {path}": "{n} partition ang na-restore. Maaaring matagalan nang kaunti bago ipakita ng Windows (o kailangan ng Disk Management > Rescan Disks). Backup ng lumang table: {path}",
    "Put the previous partition table back?": "Ibalik ang dating partition table?",
    "Could not undo: {err}": "Hindi ma-undo: {err}",
    "The previous partition table was put back.": "Naibalik na ang dating partition table.",
    "Deleted files": "Mga nabura na file",
    "Deep scan": "Malalim na scan",
    "Lost partitions": "Mga nawalang partition",
    "Good": "Maayos",
    "Partly overwritten": "Bahagyang na-overwrite",
    "Overwritten": "Na-overwrite",
    "Not supported": "Hindi suportado",
    "Unknown": "Hindi alam",
    "Found by type": "Nahanap ayon sa uri",
    "Lists files that were deleted from an NTFS drive, with their folders and how likely each is to come back intact.": "Inililista ang mga file na nabura mula sa isang NTFS drive, kasama ang mga folder nila at kung gaano kalamang bumalik nang buo ang bawat isa.",
    "Reads the unused space looking for files by their contents (photos, documents, videos, archives, databases, programs). Slower, but works when the file table is gone, and on FAT/exFAT drives. File names are not recovered.": "Binabasa ang hindi nagagamit na espasyo para maghanap ng mga file ayon sa nilalaman (mga litrato, dokumento, video, archive, database, program). Mas mabagal, pero gumagana kapag wala na ang file table, at sa mga FAT/exFAT drive. Hindi nare-recover ang mga pangalan ng file.",
    "Searches a whole disk for partitions that are missing from its partition table (deleted, or lost after the table was wiped) and can put them back.": "Hinahanap sa buong disk ang mga partition na wala sa partition table nito (nabura, o nawala pagkatapos mabura ang table) at maaaring ibalik ang mga ito.",
    "Folder": "Folder",
    "Modified": "Binago",
    "Condition": "Kalagayan",
    "Partition": "Partition",
    "Starts at": "Nagsisimula sa",
    "Type": "Uri",
    "Notes": "Mga tala",
    "Reading the file table": "Binabasa ang file table",
    "Searching": "Naghahanap",
    "Recovering": "Nire-recover",
    "The primary GPT is damaged; the backup copy is used.": "Sira ang pangunahing GPT; ginagamit ang backup na kopya.",
    "Both GPT copies are damaged.": "Sira ang parehong kopya ng GPT.",
    "found from the backup boot sector": "nahanap mula sa backup na boot sector",
    "boot sector only; the MFT was not found": "boot sector lang; hindi nahanap ang MFT",
    "unverified": "hindi pa napatutunayan",
    "Nothing to restore.": "Walang ire-restore.",
    "A partition does not fit on this disk.": "Hindi kasya sa disk na ito ang isang partition.",
    "A partition overlaps one that is already in the table.": "May partition na nagsasapawan sa isang nasa table na.",
    "The MBR has no free primary entries for these partitions.": "Walang bakanteng primary entry ang MBR para sa mga partition na ito.",
    "A partition cannot start inside the first sector.": "Hindi puwedeng magsimula ang partition sa loob ng unang sector.",
    "The disk is too small for a GPT.": "Masyadong maliit ang disk para sa GPT.",
    "The GPT has no free entries for these partitions.": "Walang bakanteng entry ang GPT para sa mga partition na ito.",
    "A partition lies outside the area a GPT disk can use.": "May partition na nasa labas ng lugar na magagamit ng GPT disk.",
    "Cannot restore a partition of unknown type.": "Hindi maibabalik ang partition na hindi alam ang uri.",
    "This partition is too big or too far into the disk for an MBR table.": "Masyadong malaki ang partition na ito o masyadong malayo sa disk para sa MBR table.",
    "Access denied. Run Diskuick as administrator to read raw disks.": "Tinanggihan ang access. Patakbuhin ang Diskuick bilang administrator para direktang magbasa ng mga disk.",
    "not an NTFS volume": "hindi NTFS volume",
})
