@echo off
setlocal EnableExtensions DisableDelayedExpansion
rem SomaMind - stop the services launched by start.bat.
pushd "%~dp0" || exit /b 1
set "SOMAMIND_STOP_ROOT=%CD%"
if not exist "project1\backend\app\app.py" goto :wrong_root
if not exist "backend\app\app.py" goto :wrong_root
if not exist "frontend\package.json" goto :wrong_root

echo === Stopping SomaMind ===
rem Only stop listeners with the expected command and checkout path.
rem Do not terminate an unrelated service merely because it uses the same port.
powershell.exe -NoProfile -Command ^
 "$ErrorActionPreference='Stop';" ^
 "$root=$env:SOMAMIND_STOP_ROOT.TrimEnd('\');" ^
 "$ports=@(8000,8001,5174); $failed=$false;" ^
 "foreach($port in $ports) {" ^
 "  $listeners=@(Get-NetTCPConnection -State Listen -ErrorAction SilentlyContinue | Where-Object { $_.LocalPort -eq $port });" ^
 "  if($listeners.Count -eq 0){ Write-Host ('Port '+$port+': already stopped'); continue }" ^
 "  foreach($owner in @($listeners.OwningProcess | Sort-Object -Unique)) {" ^
 "    $proc=Get-CimInstance Win32_Process -Filter ('ProcessId='+$owner) -ErrorAction SilentlyContinue;" ^
 "    if(-not $proc){continue}; $cmd=[string]$proc.CommandLine;" ^
 "    if($port -eq 5174){$expected=($proc.Name -ieq 'node.exe' -and $cmd -match '(?i)[\\/]vite(?:[\\/]bin[\\/]vite\.js|\.js)(?:[\s\x22]|$)')} else {$expected=($proc.Name -ieq 'python.exe' -and $cmd -match '(?i)-m\s+uvicorn\s+backend\.app\.app:app\b' -and $cmd -match ('--port\s+'+$port+'(?:\s|$)'))};" ^
 "    $belongs=$false; $p=$proc;" ^
 "    for($i=0; $p -and $i -lt 4; $i++) {" ^
 "      if(([string]$p.ExecutablePath).StartsWith($root+'\',[StringComparison]::OrdinalIgnoreCase) -or ([string]$p.CommandLine).IndexOf($root+'\',[StringComparison]::OrdinalIgnoreCase) -ge 0){$belongs=$true;break};" ^
 "      if(-not $p.ParentProcessId){break};" ^
 "      $parent=Get-CimInstance Win32_Process -Filter ('ProcessId='+$p.ParentProcessId) -ErrorAction SilentlyContinue;" ^
 "      if(-not $parent -or $parent.CreationDate -gt $p.CreationDate){break}; $p=$parent" ^
 "    };" ^
 "    if(-not ($expected -and $belongs)){Write-Warning ('Port '+$port+': PID '+$owner+' could not be verified as SomaMind; left running.');$failed=$true;continue};" ^
 "    try {Stop-Process -Id $owner -ErrorAction Stop; Wait-Process -Id $owner -Timeout 10 -ErrorAction SilentlyContinue; Write-Host ('Stopped SomaMind service on port '+$port)} catch {Write-Warning ('Could not stop PID '+$owner+': '+$_.Exception.Message);$failed=$true}" ^
 "  }" ^
 "};" ^
 "Start-Sleep -Milliseconds 500;" ^
 "$remaining=@(Get-NetTCPConnection -State Listen -ErrorAction SilentlyContinue | Where-Object { $_.LocalPort -in $ports });" ^
 "if($remaining.Count -gt 0){Write-Warning ('Ports still listening: '+(($remaining.LocalPort | Sort-Object -Unique) -join ', '));$failed=$true};" ^
 "if($failed){exit 1}; Write-Host 'All three SomaMind server ports are free.'; exit 0"
set "RESULT=%ERRORLEVEL%"
popd
exit /b %RESULT%

:wrong_root
echo ERROR: Put stop.bat beside start.bat at the repository root.
popd
exit /b 1
