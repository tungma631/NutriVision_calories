$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$python = Join-Path $root ".venv\Scripts\python.exe"

if (-not (Test-Path -LiteralPath $python)) {
    throw "Missing .venv. Create it and install requirements.txt first."
}

Push-Location $root
try {
    & $python -m PyInstaller --noconfirm --clean --onefile --console `
        --name "NutriVision_Portable" `
        --add-data "app/templates;app/templates" `
        --add-data "app/static;app/static" `
        --add-data "data/nutrition_seed.json;data" `
        --collect-submodules "google.genai" `
        --hidden-import "uvicorn.logging" `
        --hidden-import "uvicorn.loops.auto" `
        --hidden-import "uvicorn.protocols.http.auto" `
        --hidden-import "uvicorn.protocols.websockets.auto" `
        --hidden-import "uvicorn.lifespan.on" `
        "portable_launcher.py"
    if ($LASTEXITCODE -ne 0) { throw "PyInstaller build failed with exit code $LASTEXITCODE" }

    $exe = Join-Path $root "dist\NutriVision_Portable.exe"
    $sizeMb = [math]::Round((Get-Item -LiteralPath $exe).Length / 1MB, 2)
    if ($sizeMb -ge 200) { throw "Portable executable is $sizeMb MB, exceeding the 200 MB limit." }
    Write-Output "Created $exe ($sizeMb MB)"
}
finally {
    Pop-Location
}
