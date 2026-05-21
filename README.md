# SystemFlow — Windows Auto Cleanup Tool

A lightweight Windows optimization utility built with Python and CustomTkinter. SystemFlow provides a modern dark-themed interface for cleaning temporary files, analyzing disk usage, managing startup applications, and running quick system maintenance tasks.

![Python](https://img.shields.io/badge/Python-3.9+-3776AB?logo=python&logoColor=white)
![Platform](https://img.shields.io/badge/Platform-Windows%207%2F8%2F10%2F11-0078D4?logo=windows&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)
![Version](https://img.shields.io/badge/Version-1.2.0-10B981)

---

## Overview

SystemFlow is a desktop utility designed for everyday system maintenance. It scans and removes junk files (temp data, browser caches, prefetch), provides real-time disk health insights, and offers one-click tools for common tasks like flushing DNS or restarting Explorer.

The goal is simple: keep your PC running clean without the bloat of enterprise cleanup suites.

---

## Features

**Cleanup Engine**
- Windows temp file removal
- User temp directory cleanup
- Browser cache clearing (Chrome, Edge, Firefox, Brave)
- Recycle Bin emptying
- Prefetch data cleanup

**Dashboard**
- System health score (0–100)
- Disk usage overview with per-drive breakdown
- CPU, RAM, and uptime monitoring
- Cleanup history and lifetime statistics

**Quick Tools**
- Flush DNS cache
- Clear icon/thumbnail caches
- Restart Windows Explorer
- Open Task Manager / Disk Cleanup
- Reset network stack
- Clear recent file history

**Analytics**
- Cleanup history tracking with daily breakdown
- Weekly/monthly summaries
- Storage trend insights
- Per-drive usage visualization

**Startup Viewer**
- Lists applications that launch at boot
- Reads from registry and startup folders
- Shows source (user/system) for each entry

**Report Generation**
- Automatic TXT cleanup reports
- Includes file counts, freed space, timestamps
- Optimization scan summaries

---

## Screenshots

> Screenshots will be added after first release build.

| Dashboard | Cleanup | Analytics |
|-----------|---------|-----------|
| *coming soon* | *coming soon* | *coming soon* |

---

## Technologies Used

| Technology | Purpose |
|------------|---------|
| Python 3.9+ | Core language |
| CustomTkinter | Modern UI framework |
| psutil | System metrics (CPU, RAM, disk) |
| Pillow | Image handling for icons |
| matplotlib | Chart rendering (optional) |
| pathlib / shutil | File system operations |
| subprocess | Windows shell commands |

---

## Installation

### Prerequisites
- Python 3.9 or higher
- Windows 7/8/10/11 (functionality degrades gracefully on other platforms)

### Setup

```bash
# Clone the repository
git clone https://github.com/sahilwadeaitech-art/windows-auto-cleanup-tool.git
cd windows-auto-cleanup-tool

# Create virtual environment (recommended)
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Run

```bash
python main.py
```

> **Note:** Some features (prefetch cleanup, network reset) require running as Administrator for full access.

---

## Usage

1. **Dashboard** — Check your system health score and disk usage at a glance.
2. **Cleanup** — Toggle categories on/off, scan for junk, then run cleanup with progress tracking.
3. **Analytics** — Review cleanup history and storage trends over time.
4. **Quick Tools** — Run one-click maintenance actions (DNS flush, cache clear, etc.).
5. **Settings** — Toggle report generation, confirmation prompts, and animation preferences.

Reports are saved to the `reports/` folder after each cleanup.

---

## Project Structure

```
windows-auto-cleanup-tool/
│
├── assets/
│   ├── icons/           # App icons
│   ├── screenshots/     # UI screenshots
│   └── themes/          # Theme assets
│
├── docs/                # Documentation
├── reports/             # Generated cleanup reports
│
├── src/
│   ├── ui/              # CustomTkinter panels and components
│   ├── cleanup/         # Temp, browser, recycle bin, prefetch cleaners
│   ├── optimization/    # Startup viewer, quick system actions
│   ├── analytics/       # Disk analysis, stats tracking
│   ├── services/        # Report generation, system info
│   ├── utils/           # Config, helpers, constants
│   └── animations/      # Smooth UI transition utilities
│
├── main.py              # Application entry point
├── requirements.txt     # Python dependencies
├── LICENSE              # MIT License
└── README.md
```

---

## Building Executable

To create a standalone `.exe` for distribution:

```bash
pip install pyinstaller

pyinstaller --onefile --windowed --name SystemFlow --icon=assets/icons/app_icon.ico main.py
```

The executable will be in the `dist/` folder.

For a portable build (no installation required):
```bash
pyinstaller --onedir --windowed --name SystemFlow main.py
```

---

## Future Improvements

- [ ] Scheduled cleanup (daily/weekly automation)
- [ ] System health scoring with trend analysis
- [ ] Startup app disable/enable toggle
- [ ] Smart cleanup recommendations based on usage patterns
- [ ] Advanced storage analytics with category breakdown
- [ ] Tray icon with background monitoring
- [ ] Auto-update mechanism
- [ ] Localization support

---

## Contributing

This is a personal project, but suggestions and bug reports are welcome via Issues.

---

## License

MIT License — see [LICENSE](LICENSE) for details.

---

Built by [Sahil Wade](https://github.com/sahilwadeaitech-art)
