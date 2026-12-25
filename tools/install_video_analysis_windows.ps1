$ErrorActionPreference = "Stop"

Write-Host "Installing video analysis dependencies (free/local tools)..."

if (-not (Get-Command py -ErrorAction SilentlyContinue)) {
    throw "Python launcher (py) was not found. Install Python 3.11 or 3.12, then rerun this script."
}

if (-not (Get-Command winget -ErrorAction SilentlyContinue)) {
    throw "winget was not found. Install App Installer/winget, install FFmpeg manually, and rerun this script."
}

# Install FFmpeg from the Windows Package Manager source.
winget install --id Gyan.FFmpeg.Shared --exact --accept-package-agreements --accept-source-agreements

# Install yt-dlp and Whisper into the active Python user environment.
py -m pip install --upgrade pip
py -m pip install --upgrade yt-dlp openai-whisper

Write-Host ""
Write-Host "Verifying commands..."
yt-dlp --version
ffmpeg -version
whisper --help | Select-Object -First 3

Write-Host ""
Write-Host "Dependency installation commands completed. Restart the terminal if PATH changes are not visible."
