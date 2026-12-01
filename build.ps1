# Builds release\PhoneWebcam.exe. Refreshes bundled\ from the installed scrcpy when -RefreshScrcpy is passed or bundled\ is missing.
param([switch]$RefreshScrcpy)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

if ($RefreshScrcpy -or -not (Test-Path bundled\scrcpy-server)) {
    $scrcpy = Get-Command scrcpy -ErrorAction SilentlyContinue
    if (-not $scrcpy) { throw 'scrcpy not found. Run: winget install Genymobile.scrcpy' }
    $src = Split-Path $scrcpy.Source
    New-Item -ItemType Directory -Force bundled | Out-Null
    Copy-Item "$src\adb.exe", "$src\AdbWinApi.dll", "$src\AdbWinUsbApi.dll", "$src\scrcpy-server" bundled\
    Copy-Item "$src\LICENSE.txt" bundled\LICENSE-scrcpy.txt
    ((& $scrcpy.Source --version | Select-Object -First 1) -split ' ')[1] | Set-Content -NoNewline -Encoding ascii bundled\scrcpy-version.txt
}

# Native tools write progress to stderr, so failures are judged by exit code rather than by $ErrorActionPreference.
$ErrorActionPreference = 'Continue'
python -m pip install --quiet --disable-pip-version-check -r requirements.txt
if ($LASTEXITCODE) { throw 'pip install failed' }
python -m PyInstaller --noconfirm --onefile --windowed --name PhoneWebcam `
    --add-data "$PSScriptRoot\bundled;bundled" `
    --collect-all av --collect-all pyvirtualcam --collect-all customtkinter `
    --distpath release --workpath build --specpath build `
    phone_webcam.py
if ($LASTEXITCODE) { throw 'PyInstaller build failed' }
