# Changelog

All notable changes to SystemFlow are documented here.

## [1.2.0] - 2025-01-15

### Added
- Analytics panel with cleanup history chart (14-day view)
- Startup manager — reads from registry and startup folders
- Quick actions: flush DNS, restart explorer, clear thumbnail/icon cache
- Cleanup report generation (saved to `reports/`)
- Disk health scoring (0–100 based on primary drive usage)
- System info panel with top memory processes

### Changed
- Improved card layout spacing in dashboard
- Better error handling for locked temp files
- Progress bar now animates smoothly during cleanup

## [1.1.0] - 2024-11-20

### Added
- Browser cache detection and cleanup (Chrome, Edge, Firefox, Brave)
- Storage summary across all drives
- Animated counters on dashboard cards

### Changed
- Refined dark mode colors (switched to emerald accent)
- Sidebar hover states feel more responsive
- Config now merges with defaults on version upgrade

### Fixed
- Crash when temp directory doesn't exist
- Permission errors no longer break the whole scan

## [1.0.0] - 2024-09-08

### Added
- Initial release
- Windows temp and user temp cleanup
- Prefetch folder cleanup (admin recommended)
- Recycle bin emptying via PowerShell
- Basic dashboard with CPU/RAM/uptime
- Dark themed UI with CustomTkinter
- JSON-based config and stats tracking
