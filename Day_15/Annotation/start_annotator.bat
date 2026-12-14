@echo off
rem Ball Annotator launcher (Windows). Double-click it: sets itself up on the first run, then opens the app.
rem No venv on Windows (on some systems the venv's python.exe cannot find "pyvenv.cfg").
rem PySide6-Essentials is installed directly into the chosen Python (--user).
setlocal
cd /d "%~dp0"

rem Pick the first normal 64-bit Python (PySide6 does not run on free-threaded "3.13t" or 32-bit).
set "PY="
set "ANYPY="
for %%V in (3.13 3.12 3.11 3.10 3.14 3) do if not defined PY call :trypy py -%%V
if not defined PY call :trypy python
if not defined PY if defined ANYPY goto badpython
if not defined PY goto nopython

%PY% -c "import PySide6.QtWidgets" >nul 2>nul && goto run
echo [setup] First-time setup (only once, ~80 MB download)...
echo [setup] Python: %PY%
%PY% -m pip install --user --no-warn-script-location -r requirements-annotator.txt
if errorlevel 1 goto installfail
%PY% -c "import PySide6.QtWidgets"
if errorlevel 1 goto installfail
echo [setup] Done.

:run
%PY% main.py %*
if errorlevel 1 pause
exit /b

:trypy
%* -c "import sys" >nul 2>nul || exit /b 0
set "ANYPY=1"
%* -c "import sys,sysconfig;sys.exit(0 if sys.maxsize>2**32 and not sysconfig.get_config_var('Py_GIL_DISABLED') else 1)" >nul 2>nul && set "PY=%*"
exit /b 0

:nopython
echo.
echo Python not found. Install Python 3.10 or newer from https://www.python.org/downloads/
echo Make sure to tick "Add python.exe to PATH" during install, then run this file again.
pause
exit /b 1

:installfail
echo.
%PY% -c "import sys,platform;print('Python:',sys.version);print('Machine:',platform.machine())"
echo.
echo Install failed. Check your internet connection (make sure no proxy/firewall blocks pypi.org), then run this file again.
echo Send a screenshot of this screen to the developer.
pause
exit /b 1

:badpython
echo.
echo No normal 64-bit Python found (PySide6 does not run on 32-bit or free-threaded "3.13t").
echo Install the "Windows installer (64-bit)" from https://www.python.org/downloads/,
echo tick "Add python.exe to PATH", do NOT tick the "free-threaded" option, then run this file again.
pause
exit /b 1
