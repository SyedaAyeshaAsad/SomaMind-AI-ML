@echo off
setlocal EnableExtensions DisableDelayedExpansion
rem SomaMind - first-time setup. Copy this file to the repository root.
pushd "%~dp0" || exit /b 1
set "PY=%CD%\.venv\Scripts\python.exe"
set "PYTHONPATH="
set "PYTHONNOUSERSITE=1"

echo === SomaMind setup ===
if not exist "requirements-lock.txt" goto :wrong_root
if not exist "project1\requirements.txt" goto :wrong_root
if not exist "frontend\package-lock.json" goto :wrong_root
if not exist "scripts\verify_frozen_checkout.py" goto :wrong_root

where node.exe >nul 2>nul || goto :missing_node
where npm.cmd >nul 2>nul || goto :missing_node
node -e "const [a,b]=process.versions.node.split('.').map(Number); if (!(a===22 && b>=13 || a>=24)) process.exit(1)" || goto :missing_node

rem Keep an existing environment; never delete it or silently change Python.
if not exist "%PY%" (
    where py.exe >nul 2>nul
    if errorlevel 1 goto :missing_python
    py -3.14 -c "import sys,struct; assert sys.version_info[:3]==(3,14,0) and struct.calcsize('P')==8, 'Python 3.14.0 64-bit required'"
    if errorlevel 1 goto :missing_python
    py -3.14 -m venv ".venv"
    if errorlevel 1 goto :failed
)
"%PY%" -c "import sys,struct; assert sys.version_info[:3]==(3,14,0) and struct.calcsize('P')==8, 'Python 3.14.0 64-bit required'" || goto :wrong_venv

echo.
echo [1/4] Checking frozen project files...
"%PY%" -m scripts.verify_frozen_checkout || goto :failed
if not exist "project1\backend\models\somamind_classifier.joblib" (
    echo ERROR: Missing Project 1 classifier. Restore the original trusted model.
    goto :failed
)

echo.
echo [2/4] Installing Python dependencies for both backends...
rem Both lock files have compatible shared pins. Do NOT add requirements-ui.txt.
"%PY%" -m pip install -r "requirements-lock.txt" -r "project1\requirements.txt" || goto :failed
"%PY%" -m pip check || goto :failed

echo.
echo [3/4] Checking saved models and approved runtime...
"%PY%" -m scripts.verify_patterns_snapshot || goto :failed
"%PY%" -m scripts.verify_analysis_runtime || goto :failed
rem Coach loads the original trusted classifier. No fitting or scoring.
pushd "project1" || goto :failed
"%PY%" -c "from backend.app.app import app; print('PASS: Wellness Coach API imports successfully.')"
set "RESULT=%ERRORLEVEL%"
popd
if not "%RESULT%"=="0" goto :failed

echo.
echo [4/4] Installing and checking React dependencies...
pushd "frontend" || goto :failed
call npm.cmd ci --include=dev
if errorlevel 1 goto :frontend_failed
call npm.cmd test
if errorlevel 1 goto :frontend_failed
call npm.cmd run lint
if errorlevel 1 goto :frontend_failed
call npm.cmd run build
if errorlevel 1 goto :frontend_failed
popd

echo.
echo SUCCESS: Setup complete. Run start.bat to launch SomaMind.
popd
exit /b 0

:frontend_failed
popd
goto :failed
:wrong_root
echo ERROR: Put setup.bat in the root of the merged SomaMind repository.
goto :failed
:missing_python
echo ERROR: Install Python 3.14.0 64-bit with the Windows Python launcher.
goto :failed
:wrong_venv
echo ERROR: Existing .venv must use Python 3.14.0 64-bit.
echo Keep or rename the old environment before creating a new one.
goto :failed
:missing_node
echo ERROR: Install Node.js 24 LTS with npm and reopen the terminal.
goto :failed
:failed
echo.
echo SETUP FAILED. Review the error above. No model was retrained.
popd
exit /b 1
