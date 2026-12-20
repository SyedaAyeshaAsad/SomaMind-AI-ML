@echo off
setlocal EnableExtensions DisableDelayedExpansion
rem SomaMind - start both Python APIs and the shared React frontend.
pushd "%~dp0" || exit /b 1
set "ROOT=%CD%"
set "PY=%ROOT%\.venv\Scripts\python.exe"
set "PYTHONPATH="
set "PYTHONNOUSERSITE=1"

if not exist "%PY%" goto :not_ready
if not exist "project1\backend\app\app.py" goto :not_ready
if not exist "backend\app\app.py" goto :not_ready
if not exist "frontend\node_modules\vite\bin\vite.js" goto :not_ready
where npm.cmd >nul 2>nul || goto :not_ready
"%PY%" -c "import sys,struct; assert sys.version_info[:3]==(3,14,0) and struct.calcsize('P')==8" || goto :not_ready
"%PY%" -m pip check || goto :not_ready

rem Do not terminate an existing process or silently choose different ports.
powershell.exe -NoProfile -Command "$ports = @(8000,8001,5174); $busy = @(Get-NetTCPConnection -State Listen -ErrorAction SilentlyContinue | Where-Object { $_.LocalPort -in $ports }); if ($busy.Count -gt 0) { Write-Host ('Ports already in use: ' + (($busy.LocalPort | Sort-Object -Unique) -join ', ')); exit 1 }; exit 0"
if errorlevel 1 (
    echo ERROR: Stop the existing services using these ports before retrying.
    goto :failed
)

echo Starting Wellness Coach API on port 8000...
start "SomaMind - Wellness Coach API" /D "%ROOT%\project1" "%PY%" -m uvicorn backend.app.app:app --host 127.0.0.1 --port 8000
if errorlevel 1 goto :launch_failed
echo Starting Wellness Insights API on port 8001...
start "SomaMind - Wellness Insights API" /D "%ROOT%" "%PY%" -m uvicorn backend.app.app:app --host 127.0.0.1 --port 8001
if errorlevel 1 goto :launch_failed
echo Starting shared frontend on port 5174...
start "SomaMind - Shared frontend" /D "%ROOT%\frontend" "%ComSpec%" /d /k npm.cmd run dev
if errorlevel 1 goto :launch_failed

echo Waiting for all three HTTP endpoints...
powershell.exe -NoProfile -Command "$urls = @('http://127.0.0.1:8000/health','http://127.0.0.1:8001/api/project2/health','http://127.0.0.1:5174/'); $deadline = (Get-Date).AddSeconds(90); foreach ($url in $urls) { $ok = $false; do { try { $r = Invoke-WebRequest -Uri $url -UseBasicParsing -TimeoutSec 3 -ErrorAction Stop; $ok = ($r.StatusCode -eq 200) } catch { $ok = $false }; if (-not $ok) { Start-Sleep -Seconds 1 } } until ($ok -or (Get-Date) -ge $deadline); if (-not $ok) { Write-Host ('Not ready: ' + $url); exit 1 }; Write-Host ('Ready: ' + $url) }; exit 0"
if errorlevel 1 goto :launch_failed

echo.
echo SomaMind is running at http://127.0.0.1:5174/
echo Keep the three service windows open. Press Ctrl+C in each to stop.
start "" "http://127.0.0.1:5174/"
popd
exit /b 0

:not_ready
echo ERROR: Run setup.bat first from the repository root.
goto :failed
:launch_failed
echo ERROR: Not all services became ready.
echo Check the service windows. Stop any running services before retrying.
:failed
popd
exit /b 1
