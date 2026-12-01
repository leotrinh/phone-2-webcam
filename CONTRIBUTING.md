# Contributing

Thanks for helping improve phone-2-webcam! Issues and pull requests in English or Vietnamese are both welcome.

## Reporting bugs

Open an [issue](https://github.com/leotrinh/phone-2-webcam/issues/new/choose) with:

- Windows version, phone model and Android version
- What you did, what you expected, what happened
- The status text shown at the bottom of the app (it contains the error and the scrcpy-server log)

## Development setup

1. Install Python 3.11+ and scrcpy (`winget install Genymobile.scrcpy`).
2. Install OBS Studio for the virtual camera driver (`winget install OBSProject.OBSStudio`).
3. Clone the repo and run `.\build.ps1` once — it fills `bundled/` with adb and scrcpy-server and builds the exe.
4. Run from source with `python phone_webcam.py`.

## Code layout

| File | Responsibility |
|---|---|
| `phone_stream.py` | adb + scrcpy-server session, H.264 decoding, rotation, virtual camera output |
| `virtual_camera_driver.py` | Detect and install the OBS Virtual Camera driver |
| `phone_webcam.py` | CustomTkinter UI |
| `build.ps1` | Copies adb/scrcpy-server into `bundled/` and builds `release/PhoneWebcam.exe` with PyInstaller |

## Pull requests

- Keep each PR focused on one change and describe how you tested it (phone model, which buttons you pressed).
- Use [Conventional Commits](https://www.conventionalcommits.org) messages, e.g. `feat: add mirror toggle`, `fix: reconnect after cable unplug`.
- UI text is Vietnamese today; if you add strings, keep them short and consistent with the existing ones.
- Add a line under `## [Unreleased]` in [CHANGELOG.md](CHANGELOG.md) for user-visible changes.

## Code of Conduct

This project follows the [Contributor Covenant](CODE_OF_CONDUCT.md). By participating you agree to uphold it.
