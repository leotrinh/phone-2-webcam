"""Detect and install the OBS Virtual Camera driver that Teams sees as a webcam."""

import shutil
import subprocess
import sys
import webbrowser

OBS_VIRTUALCAM_CLSID = "{A3FCE0F5-3493-419F-958A-ABA1250EC20B}"
OBS_DOWNLOAD_URL = "https://obsproject.com/download"
NO_WINDOW = subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0


def is_installed():
    import winreg
    try:
        winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, rf"CLSID\{OBS_VIRTUALCAM_CLSID}\InprocServer32").Close()
        return True
    except OSError:
        return False


def install():
    """Install OBS Studio (ships the driver) via winget; falls back to opening the download page. Returns (ok, message)."""
    winget = shutil.which("winget")
    if not winget:
        webbrowser.open(OBS_DOWNLOAD_URL)
        return False, "Máy không có winget. Đã mở trang tải OBS, cài xong bấm 'Kiểm tra lại'."
    result = subprocess.run(
        [winget, "install", "--id", "OBSProject.OBSStudio", "-e", "--silent", "--accept-package-agreements", "--accept-source-agreements"],
        capture_output=True, text=True, creationflags=NO_WINDOW,
    )
    if is_installed():
        return True, "Đã cài driver. Nếu Teams đang mở, hãy Quit hẳn Teams rồi mở lại."
    return False, "Cài OBS chưa thành công." + (f"\n{result.stdout.strip()[-300:]}" if result.stdout else "")
