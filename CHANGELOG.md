# Changelog

All notable changes to YTDownloader are documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

_Nothing yet._

## [1.0.0] — 2026-06-16

First public release. 🎉

### Added
- Modern PySide6 (Qt) desktop GUI with a dark theme: **paste → Fetch → Download**.
- Quality presets: **Best**, **1080p**, **720p**, **480p**, and **Audio-only (MP3)**.
- **Whole-playlist download** — saves items into their own numbered subfolder,
  with a per-item progress counter and tolerance for failed entries.
- **Live progress** — speed, ETA, cancel button, and a log panel.
- Remembers the chosen save folder and settings between runs.
- Header strip showing supported-platform logos (1800+ sites via yt-dlp).
- Self-contained Windows installer (Inno Setup) bundling **yt-dlp**, **ffmpeg**,
  and **Deno**; app and installer icons included.

### Fixed
- **AAC audio preference** — downloads now pick AAC (m4a) over Opus so merged
  MP4s play in every player (including Windows' built-in player), not just VLC.
- **Layout no longer clips** on smaller windows or fractional DPI scaling —
  content scrolls in a width-capped, centered column instead of squishing the
  cards.

### Notes
- Requires a JavaScript runtime (**Deno**) for YouTube; bundled in the installer.
  On the first YouTube download, yt-dlp fetches and caches a small EJS solver
  script (needs internet).
- The installer is unsigned, so Windows SmartScreen may warn on first run
  ("More info → Run anyway").

[Unreleased]: https://github.com/RAFA-GIT-DEVOPS/YTDownloader/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/RAFA-GIT-DEVOPS/YTDownloader/releases/tag/v1.0.0
