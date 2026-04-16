$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $PSScriptRoot
$python = "python"
$chrome = "C:\Program Files\Google\Chrome\Application\chrome.exe"
if (-not (Test-Path $chrome)) {
  $chrome = "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
}

if (-not (Test-Path $chrome)) {
  throw "Chrome or Edge was not found."
}

Push-Location $projectRoot
try {
  & $python scripts/seed_demo_data.py

  $server = Start-Process -FilePath $python -ArgumentList "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8000" -WorkingDirectory $projectRoot -PassThru
  $ready = $false
  for ($i = 0; $i -lt 20; $i++) {
    Start-Sleep -Milliseconds 500
    try {
      $response = Invoke-WebRequest -Uri "http://127.0.0.1:8000/" -UseBasicParsing -TimeoutSec 2
      if ($response.StatusCode -eq 200) {
        $ready = $true
        break
      }
    }
    catch {
    }
  }

  if (-not $ready) {
    throw "Local server did not become reachable at http://127.0.0.1:8000/"
  }

  $browserFlags = @(
    "--headless",
    "--disable-gpu",
    "--no-first-run",
    "--no-default-browser-check",
    "--disable-crash-reporter",
    "--disable-crashpad-for-testing",
    "--user-data-dir=$projectRoot\\.browser-profile"
  )

  & $chrome $browserFlags --window-size=1440,1400 --screenshot="$projectRoot\screenshots\extract-page.png" "http://127.0.0.1:8000/"
  & $chrome $browserFlags --window-size=1440,1400 --screenshot="$projectRoot\screenshots\history-page.png" "http://127.0.0.1:8000/?tab=history"
  & $chrome $browserFlags --window-size=1440,1600 --screenshot="$projectRoot\screenshots\details-modal.png" "http://127.0.0.1:8000/?tab=history&details=1"
}
finally {
  if ($server -and !$server.HasExited) {
    Stop-Process -Id $server.Id -Force
  }
  Pop-Location
}
