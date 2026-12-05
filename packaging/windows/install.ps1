$ErrorActionPreference = "Stop"

$repo = "git+https://github.com/trimming-sudo/mycelium.git"

Write-Host "Installing mycelium from $repo ..." -ForegroundColor Cyan

if (Get-Command py -ErrorAction SilentlyContinue) {
    py -3 -m pip install --user --upgrade $repo
} elseif (Get-Command python -ErrorAction SilentlyContinue) {
    python -m pip install --user --upgrade $repo
} else {
    throw "Python 3.10+ was not found. Install it from https://www.python.org/downloads/windows/ and run this script again."
}

Write-Host ""
Write-Host "Installed. Run:" -ForegroundColor Green
Write-Host "  mycelium"
Write-Host ""
Write-Host "If the command is not on PATH, run:" -ForegroundColor Yellow
Write-Host "  py -3 -m mycelium"
Write-Host ""
Write-Host "Use Windows Terminal for 24-bit color and proper Unicode output."
