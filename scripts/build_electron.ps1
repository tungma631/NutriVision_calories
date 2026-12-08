$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$electronRoot = Join-Path $root "electron"
$backendBuild = Join-Path $PSScriptRoot "build_portable.ps1"
$npm = (Get-Command npm.cmd -ErrorAction Stop).Source

& powershell -NoProfile -ExecutionPolicy Bypass -File $backendBuild
if ($LASTEXITCODE -ne 0) { throw "Backend build failed with exit code $LASTEXITCODE" }

Push-Location $electronRoot
try {
    if (Test-Path -LiteralPath (Join-Path $electronRoot "package-lock.json")) {
        & $npm ci
    }
    else {
        & $npm install
    }
    if ($LASTEXITCODE -ne 0) { throw "npm dependency installation failed with exit code $LASTEXITCODE" }

    & $npm run dist:win
    if ($LASTEXITCODE -ne 0) { throw "Electron build failed with exit code $LASTEXITCODE" }
}
finally {
    Pop-Location
}

$exe = Join-Path $root "dist-electron\NutriVision_Electron_Portable_1.0.0.exe"
if (-not (Test-Path -LiteralPath $exe)) { throw "Expected Electron executable was not created: $exe" }
$sizeMb = [math]::Round((Get-Item -LiteralPath $exe).Length / 1MB, 2)
if ($sizeMb -ge 200) { throw "Electron portable executable is $sizeMb MB, exceeding the 200 MB limit." }
Write-Output "Created $exe ($sizeMb MB)"
