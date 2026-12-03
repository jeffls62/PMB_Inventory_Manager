@echo off
rem ======================================================================
rem  PMB Inventory Manager - laptop / office computer (a COPY of the data)
rem  Copies the newest daily database backup from Google Drive to this
rem  computer and opens it. Changes made here are NOT sent back to the PMB
rem  computer, and the next start replaces this copy with a fresh one.
rem  Settings: the defaults below, overridden by
rem  %LOCALAPPDATA%\PMBInventoryManager\client_settings.cmd (the installer writes it).
rem ======================================================================
setlocal

set "DRIVE_BACKUPS=G:\Other computers\PMB-PC\PMB Backups"
set "WORK_DIR=%LOCALAPPDATA%\PMBInventoryManager"
set "PORT=8586"
set "PYTHON=python"
set "PROGRAM=%~dp0..\beer_manager.py"
if not exist "%PROGRAM%" set "PROGRAM=C:\pmb_inventory_manager\beer_manager.py"

if exist "%LOCALAPPDATA%\PMBInventoryManager\client_settings.cmd" call "%LOCALAPPDATA%\PMBInventoryManager\client_settings.cmd"

if not exist "%PROGRAM%" (
  echo Can't find beer_manager.py. Run the client installer again.
  pause
  exit /b 1
)
if not exist "%DRIVE_BACKUPS%\" (
  echo Can't find the backup folder: "%DRIVE_BACKUPS%"
  echo Is Google Drive running and signed in? If the folder moved, run the client installer again.
  pause
  exit /b 1
)
if not exist "%WORK_DIR%" mkdir "%WORK_DIR%"

set "NEWEST="
for /f "delims=" %%F in ('dir /b /o-n "%DRIVE_BACKUPS%\master_beer-backup-*.sqlite3" 2^>nul') do if not defined NEWEST set "NEWEST=%%F"
if not defined NEWEST (
  echo No master_beer-backup-*.sqlite3 files in "%DRIVE_BACKUPS%".
  pause
  exit /b 1
)

echo Copying %NEWEST% from Google Drive ...
copy /y "%DRIVE_BACKUPS%\%NEWEST%" "%WORK_DIR%\laptop_copy.sqlite3" >nul
if errorlevel 1 (
  echo The copy failed. Is Google Drive running and signed in?
  pause
  exit /b 1
)

echo.
echo Opening a COPY of %NEWEST%. Changes made here stay on this computer only.
echo Close this window to stop PMB Inventory Manager.
echo.
cd /d "%WORK_DIR%"
rem v50: install a newer version from the releases repository first (skipped quietly when offline)
"%PYTHON%" "%PROGRAM%" --update-now
start "" cmd /c "timeout /t 4 >nul & start http://localhost:%PORT%"
"%PYTHON%" "%PROGRAM%" --db laptop_copy.sqlite3 --port %PORT%
