$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
docker compose up --build -d --wait --wait-timeout 180
if ($LASTEXITCODE -ne 0) { docker compose logs --tail 20; throw "Startup failed" }
Start-Process "http://127.0.0.1:8081"
