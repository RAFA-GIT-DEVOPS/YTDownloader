# Contributing

Thanks for your interest in improving YTDownloader! 🎉

## Getting set up

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate  |  macOS/Linux: source .venv/bin/activate
pip install -r requirements-dev.txt
python run.py
```

You'll also need **Deno** and **ffmpeg** available (on PATH or in `assets/`) —
see the [README](README.md#-run-from-source-developers).

## Where things live

- `ytdownloader/downloader.py` — yt-dlp integration + background threads.
- `ytdownloader/main_window.py` — the GUI.
- `ytdownloader/style.py` — the dark theme (Qt stylesheet).
- `tools/` — regenerate the icon (`make_icon.py`) and platform logos
  (`make_platform_logos.py`); both need Pillow.

## Guidelines

- Keep the UI responsive: anything that touches the network or yt-dlp must run
  in a worker thread (see the existing `QThread` workers), never on the GUI
  thread.
- Match the surrounding code style; keep changes focused.
- Test your change by running the app (`python run.py`) before opening a PR.

## Scope

Please keep contributions aligned with **responsible, lawful use** (see the
Legal section of the README). PRs aimed at circumventing paywalls/DRM or
enabling clearly infringing use won't be accepted.

## Bugs & ideas

Open an issue with steps to reproduce (and the **Log** panel output if it's a
download failure — that's usually where the real error is).
