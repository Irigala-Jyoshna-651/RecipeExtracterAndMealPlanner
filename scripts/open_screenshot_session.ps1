$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $projectRoot

python scripts\seed_demo_data.py

$server = Start-Process -FilePath python -ArgumentList "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8000" -WorkingDirectory $projectRoot -PassThru

Write-Output "Server starting at http://127.0.0.1:8000 ..."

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
  if ($server -and !$server.HasExited) {
    Stop-Process -Id $server.Id -Force
  }
  throw "App did not become reachable at http://127.0.0.1:8000/"
}

$chromePaths = @(
  "C:\Program Files\Google\Chrome\Application\chrome.exe",
  "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
)

$browser = $chromePaths | Where-Object { Test-Path $_ } | Select-Object -First 1
if ($browser) {
  Start-Process -FilePath $browser -ArgumentList "--new-window", "http://127.0.0.1:8000/"
  Start-Sleep -Milliseconds 800
  Start-Process -FilePath $browser -ArgumentList "--new-window", "http://127.0.0.1:8000/?tab=history"
  Start-Sleep -Milliseconds 800
  Start-Process -FilePath $browser -ArgumentList "--new-window", "http://127.0.0.1:8000/?tab=history&details=1"
}

Write-Output ""
Write-Output "App is live."
Write-Output "Capture these three real pages:"
Write-Output "1. http://127.0.0.1:8000/"
Write-Output "2. http://127.0.0.1:8000/?tab=history"
Write-Output "3. http://127.0.0.1:8000/?tab=history&details=1"
Write-Output ""
Write-Output "When finished, stop the server with:"
Write-Output "Stop-Process -Id $($server.Id) -Force"
