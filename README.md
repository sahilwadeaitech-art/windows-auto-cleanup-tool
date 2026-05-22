<p align="center">
  <img src="assets/screenshots/banner.png" alt="SystemFlow Banner" width="800"/>
</p>

<h1 align="center">SystemFlow</h1>

<p align="center">
  <strong>Windows cleanup & optimization tool with a modern dashboard UI.</strong><br>
  Built with Python, CustomTkinter, and psutil.
</p>

<p align="center">
  <a href="#features">Features</a> •
  <a href="#screenshots">Screenshots</a> •
  <a href="#installation">Installation</a> •
  <a href="#usage">Usage</a> •
  <a href="#architecture">Architecture</a> •
  <a href="#roadmap">Roadmap</a> •
  <a href="#license">License</a>
</p>

---

## Overview

SystemFlow is a desktop utility for Windows that helps clean up temp files, browser caches, prefetch data, and recycle bin contents — all from a dark-themed dashboard with real-time disk analytics.

I built this because I wanted something lighter than CCleaner that I could actually understand and customize. The UI is designed to feel modern without being overwhelming — just a clean sidebar layout with animated stats.

## Features

- **One-click cleanup** — temp files, browser cache, prefetch data, recycle bin
- **Disk health scoring** — simple 0–100 score based on drive usage
- **Storage analytics** — per-drive breakdown with historical charts
- **Startup manager** — view programs that run on boot (registry + startup folders)
- **Quick actions** — flush DNS, restart explorer, clear icon/thumbnail caches
- **Cleanup reports** — auto-generated .txt summaries saved to `reports/`
- **System overview** — CPU, RAM, uptime, top processes
- **Dark mode UI** — emerald accent theme, card-based layout

## Screenshots

<p align="center">
  <img src="assets/screenshots/dashboard.png" alt="Dashboard" width="700"/>
</p>

<p align="center">
  <em>Main dashboard with health score and storage breakdown</em>
</p>

> More screenshots coming as UI matures.

## Technologies

| Component | Stack |
|-----------|-------|
| UI Framework | [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) |
| System Data | [psutil](https://github.com/giampaolo/psutil) |
| Charts | Matplotlib (embedded) |
| Language | Python 3.10+ |
| Platform | Windows 10/11 |

## Installation

```bash
# clone the repo
git clone https://github.com/Sahilwadeaitech/windows-auto-cleanup-tool.git
cd windows-auto-cleanup-tool

# set up virtual environment (recommended)
python -m venv venv
venv\Scripts\activate

# install dependencies
pip install -r requirements.txt
```

## Usage

```bash
python main.py
```

The app opens a dark-themed window with a sidebar. Navigate between panels:

- **Dashboard** — system stats + health score
- **Cleanup** — scan and remove junk files
- **Analytics** — storage trends and history
- **Optimization** — startup apps, quick actions
- **Reports** — view past cleanup summaries

> Some features (prefetch cleanup, network reset) require running as administrator.

## Architecture

```
windows-auto-cleanup-tool/
├── main.py                    # entry point
├── requirements.txt
├── assets/
│   ├── icons/
│   ├── screenshots/
│   └── themes/
├── reports/                   # generated cleanup reports
├── src/
│   ├── analytics/             # disk analysis, stats tracking
│   ├── animations/            # UI transition helpers
│   ├── cleanup/               # temp, browser, prefetch, recycle bin
│   ├── optimization/          # startup manager, quick actions
│   ├── services/              # system info, report generator
│   ├── ui/                    # panels, sidebar, widgets
│   └── utils/                 # config, constants, helpers
└── docs/
```

## Roadmap

Things I'm planning to add when I get around to it:

- [ ] Scheduled cleanup (task scheduler integration)
- [ ] Duplicate file finder
- [ ] Large file scanner
- [ ] Export analytics to CSV
- [ ] System tray mode
- [ ] Custom theme editor
- [ ] Portable .exe build with PyInstaller

## Changelog

### v1.2.0 (Current)
- Added analytics panel with cleanup history charts
- Startup manager with registry + folder scanning
- Quick actions (DNS flush, explorer restart, etc.)
- Cleanup report generation

### v1.1.0
- Browser cache detection (Chrome, Edge, Firefox, Brave)
- Disk health scoring
- Improved dark mode consistency
- Progress bar animations during cleanup

### v1.0.0
- Initial release
- Temp file and prefetch cleanup
- Basic dashboard with system stats
- Recycle bin emptying via PowerShell

## Contributing

Pull requests welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## License

[MIT License](LICENSE) — Sahil Wade

## Code of Conduct

This project follows a [Code of Conduct](CODE_OF_CONDUCT.md). Be respectful.

---

<p align="center">
  Made by <a href="https://github.com/Sahilwadeaitech">Sahil Wade</a>
</p>
