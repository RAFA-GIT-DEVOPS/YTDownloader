<div align="center">

<img src="assets/icon_preview.png" alt="YTDownloader" width="96" height="96">

# YTDownloader

**A friendly, modern Windows app for downloading video & audio from the web.**

Built on [yt-dlp](https://github.com/yt-dlp/yt-dlp) with a clean PySide6 (Qt)
GUI. Paste a link, pick a quality, hit download. Ships as a one-click installer.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Made with Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org)
[![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-support-FFDD00?logo=buymeacoffee&logoColor=black)](https://www.buymeacoffee.com/rafhl)

</div>

---

## ✨ Features

- **Paste a URL → Fetch → Download.** Preview the title, uploader and duration
  before you commit.
- **Quality presets:** Best, 1080p, 720p, 480p, and **Audio-only (MP3)**.
- **Playlist support** — tick a box to grab a whole playlist into its own
  numbered folder.
- **Plays everywhere** — prefers AAC audio so files work in any player (not just
  VLC).
- **Live progress** — speed, ETA, per-item playlist counter, cancel button, log.
- **Remembers** your save folder and settings between runs.
- **Works with 1800+ sites** (YouTube, Vimeo, TikTok, Instagram, X, Twitch,
  SoundCloud, Facebook and more — anything yt-dlp supports).
- **Self-contained installer** — bundles yt-dlp, ffmpeg and Deno; nothing to set
  up on a clean machine.

<div align="center">
  <img src="docs/screenshot.png" alt="YTDownloader screenshot" width="640">
</div>

---

## 📥 Install (for users)

Grab the latest **`YTDownloader-Setup-x.x.x.exe`** from the
[Releases page](../../releases) and run it. That's it — Start-menu shortcut,
optional desktop icon, and a normal uninstaller are included.

> **Heads-up:** because the app is new and not code-signed, Windows SmartScreen
> may show *"Windows protected your PC."* Click **More info → Run anyway**. (This
> is normal for indie apps; it goes away as more people download it.)

---

## 🛠️ Run from source (developers)

You can develop on any OS, but the **Windows installer must be built on Windows**.

```bash
python -m venv .venv
# Windows:  .venv\Scripts\activate   |   macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt
python run.py
```

**Two runtime dependencies** — put them on your PATH, or drop them in `assets/`:

- **Deno** — *required for YouTube.* yt-dlp uses it to solve YouTube's JavaScript
  challenges; without it you get limited formats and **HTTP 403** errors. Get it
  from <https://deno.com> (or `winget install denoland.deno`). On the first
  YouTube download yt-dlp also fetches a small EJS solver script and caches it.
- **ffmpeg** — needed to merge high-res video+audio and to create MP3s.

See [`assets/README.txt`](assets/README.txt) for bundling both into the installer.

---

## 📦 Build the Windows app + installer

On Windows (PowerShell, **not** WSL). Python 3.10+ required (`py -3 --version`).

1. **(Recommended) add bundled binaries + icon.** Drop `deno.exe`, `ffmpeg.exe`
   and `icon.ico` into `assets\` — see [`assets/README.txt`](assets/README.txt).
   These are *not* checked into the repo; the build picks them up automatically.
2. **Build the executable:**
   ```bat
   build.bat
   ```
   → `dist\YTDownloader\YTDownloader.exe` (a self-contained folder you can run).
3. **Build the installer:** install [Inno Setup](https://jrsoftware.org/isdl.php),
   then open `installer.iss` and click **Build** (or `iscc installer.iss`).
   → `installer_output\YTDownloader-Setup-1.0.0.exe`.

---

## 🗂️ Project layout

```
YTDownloader/
├─ ytdownloader/
│  ├─ main.py          # QApplication entry (theme, icon)
│  ├─ main_window.py   # the GUI
│  ├─ downloader.py    # yt-dlp workers (background threads)
│  └─ style.py         # dark theme (QSS)
├─ tools/              # icon + platform-logo generators
├─ run.py              # dev launcher + PyInstaller entry
├─ requirements.txt
├─ YTDownloader.spec   # PyInstaller build config
├─ build.bat           # one-shot build (run on Windows)
├─ installer.iss       # Inno Setup installer script
├─ docs/               # notes (incl. feasibility analysis)
└─ assets/             # icon, logos; drop deno.exe/ffmpeg.exe here to build
```

---

## ☕ Support

YTDownloader is **free and open-source**. If it saved you time and you'd like to
say thanks, you can [**buy me a coffee**](https://www.buymeacoffee.com/rafhl) —
it helps cover the time spent keeping it working as sites change. Totally
optional, and a ⭐ on the repo is just as appreciated!

---

## ⚖️ Legal & responsible use

This tool is provided for **personal use with content you have the right to
download** (your own uploads, Creative-Commons / public-domain media, or where
the rights-holder permits it).

- **Respect the Terms of Service** of every site you use and all applicable
  **copyright law** in your country.
- Downloading copyrighted material without permission may be illegal where you
  live. **You are solely responsible** for how you use this software.
- The author provides this software "as is", without warranty, and accepts no
  liability for misuse (see the [LICENSE](LICENSE)).

This project is not affiliated with, endorsed by, or sponsored by YouTube,
Google, or any other platform.

---

## 📄 License

[MIT](LICENSE) © 2026 rafhl. Bundled third-party components (yt-dlp, FFmpeg,
Deno, Qt) keep their own licenses — see the note at the bottom of
[LICENSE](LICENSE).
