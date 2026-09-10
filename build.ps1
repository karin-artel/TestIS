# Build script for TestIS
# Produces a single testIS.exe in D:\TestIS\, plus a loose app_config.json.
# The one exe runs the validation UI; the "Test license" button relaunches it with --license.
# Run from anywhere:  powershell -ExecutionPolicy Bypass -File .\build.ps1

$ErrorActionPreference = "Stop"

$Root      = $PSScriptRoot
$DistPath  = "D:\TestIS"
$BuildDir  = Join-Path $Root "build"

Push-Location $Root
try {
    # --- Single exe: validation UI + license test (dispatched by --license) -> testIS.exe ---
    python -m PyInstaller --onefile --noconsole --name testIS `
        --paths . --distpath $DistPath --workpath $BuildDir --specpath $BuildDir `
        --noconfirm main.py

    # --- Remove the old separate license exe from earlier two-exe builds, if present ---
    $OldLicenseExe = Join-Path $DistPath "test_license.exe"
    if (Test-Path $OldLicenseExe) {
        Remove-Item $OldLicenseExe
        Write-Host "Removed obsolete test_license.exe (now bundled into testIS.exe)."
    }

    # --- Config: must sit next to the exe; read at runtime and edited by the user ---
    $ConfigDest = Join-Path $DistPath "app_config.json"
    if (Test-Path $ConfigDest) {
        Write-Host "app_config.json already exists in $DistPath - leaving the existing one untouched."
    } else {
        Copy-Item (Join-Path $Root "app_config.json") $ConfigDest
        Write-Host "Copied app_config.json to $DistPath"
    }

    Write-Host "`nBuild complete. Executable is in $DistPath :"
    Write-Host "  $DistPath\testIS.exe"
}
finally {
    Pop-Location
}
