# phone-2-webcam

**English** · [Tiếng Việt](README.vi.md)

Turn an Android phone into a USB webcam for Microsoft Teams, Zoom, Google Meet, or any Windows app — with one click and no app installed on the phone.

![Phone Webcam app](docs/images/app.png)

## Features

- **One click:** plug in the phone, press **Bật webcam** (Start webcam), pick **OBS Virtual Camera** in your meeting app.
- **Nothing to install on the phone:** the camera is streamed over USB with [scrcpy](https://github.com/Genymobile/scrcpy)'s server, pushed automatically by the app.
- **Live preview** of what your meeting sees.
- **Front / back camera switch while streaming** — the virtual webcam stays open, so the call never loses video.
- **Rotate 0° / 90° / 180° / 270°** for a phone standing upright; portrait video is pillarboxed so the webcam size never changes.
- **Self-check:** shows whether the phone is connected/authorized and whether the virtual camera driver is installed, and offers to install it.
- adb and scrcpy-server are bundled inside the exe.

## Requirements

| | |
|---|---|
| PC | Windows 10/11 (64-bit) |
| Phone | Android **12 or newer** (scrcpy camera capture needs Android 12+) |
| Cable | USB cable with data |
| Driver | **OBS Virtual Camera** — comes with [OBS Studio](https://obsproject.com). The app detects it and offers to install it via `winget`. |

## Quick start

1. **Enable USB debugging on the phone:** *Settings → About phone → tap "Build number" 7 times*, then *Developer options → USB debugging* on. (On Xiaomi/POCO also enable *USB debugging (Security settings)* if present.)
2. Download `PhoneWebcam.exe` from [Releases](https://github.com/leotrinh/phone-2-webcam/releases) and run it.
3. Plug in the phone and tap **Allow** on the "Allow USB debugging?" prompt (tick *Always allow from this computer*).
4. If **Driver webcam** shows red, click **Cài driver** (Install driver) and accept the Windows admin prompt.
5. Press **▶ Bật webcam**. The preview shows your camera.
6. In Teams: *⋯ → Settings → Devices → Camera →* **OBS Virtual Camera**.

> If Teams was already open when the driver was installed, fully quit Teams (tray icon → *Quit*) and open it again — apps only list cameras at startup.

## Controls

| Control | What it does |
|---|---|
| Camera sau / Camera trước | Back / front camera. Works while streaming (~1.5 s switch). |
| ⟳ 0° | Rotates the picture 90° per click, live. Use 90°/270° when the phone stands upright. |
| 1280x720 ▾ | Output resolution. Choose before starting. |
| ▶ Bật webcam / ■ Tắt webcam | Start / stop the webcam. |

## Troubleshooting

| Problem | Fix |
|---|---|
| "Chưa cắm / chưa bật USB gỡ lỗi" | Check the cable carries data and USB debugging is on. |
| "Bấm 'Cho phép' trên điện thoại" | Unlock the phone and accept the USB debugging prompt. |
| Meeting app does not list *OBS Virtual Camera* | Quit the meeting app completely and reopen it. |
| "scrcpy-server thoát sớm" | The phone is older than Android 12, or the camera is used by another app. |
| Windows SmartScreen warns about the exe | The exe is not code-signed. Click *More info → Run anyway*, or build it yourself (below). |

## How it works

```
Phone camera ──H.264 over USB (adb + scrcpy-server)──► PyAV decoder ──► rotate/scale ──► OBS Virtual Camera ──► Teams / Zoom / Meet
```

- `phone_stream.py` — pushes `scrcpy-server` to the phone, starts it in camera mode with a raw H.264 stream, decodes it and feeds the virtual camera.
- `virtual_camera_driver.py` — detects / installs the OBS Virtual Camera driver.
- `phone_webcam.py` — the CustomTkinter UI.

## Build from source

Requirements: Python 3.11+ and scrcpy installed (`winget install Genymobile.scrcpy`) — the build copies `adb` and `scrcpy-server` from it into `bundled/`.

```powershell
git clone https://github.com/leotrinh/phone-2-webcam.git
cd phone-2-webcam
.\build.ps1                 # -> release\PhoneWebcam.exe
.\build.ps1 -RefreshScrcpy  # re-copy adb/scrcpy-server after upgrading scrcpy
```

Run without building: `pip install -r requirements.txt`, run `.\build.ps1` once (to fill `bundled/`), then `python phone_webcam.py`.

## Contributing

Issues and pull requests are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md). Security reports: [SECURITY.md](SECURITY.md).

## Third-party software

| Component | License | Notes |
|---|---|---|
| [scrcpy](https://github.com/Genymobile/scrcpy) server | Apache-2.0 | Bundled in the exe |
| adb (Android SDK Platform-Tools) | Android SDK license | Bundled in the exe, as shipped with scrcpy |
| [PyAV](https://github.com/PyAV-Org/PyAV) / FFmpeg | BSD-3 / LGPL-2.1 | Bundled in the exe |
| [pyvirtualcam](https://github.com/letmaik/pyvirtualcam) | GPL-2.0 | Bundled in the exe |
| [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) | MIT | Bundled in the exe |
| [OBS Studio](https://obsproject.com) virtual camera | GPL-2.0 | Not bundled — installed separately |

The source code in this repository is MIT. Because the release exe bundles pyvirtualcam (GPL-2.0), the exe as a whole is distributed under GPL-2.0 terms; its complete source is this repository.

## License

[MIT](LICENSE) © 2026 Leo ([tinhtd.info@gmail.com](mailto:tinhtd.info@gmail.com))
