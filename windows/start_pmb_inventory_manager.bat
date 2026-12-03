@echo off
rem ======================================================================
rem  PMB Inventory Manager - start script for the PMB computer (PMB-PC)
rem  Started at boot by the Task Scheduler task "PMB Inventory Manager Service".
rem  Settings: the defaults below, overridden by ..\site_settings.cmd, which
rem  the installer writes (it is never replaced by an update or by Git).
rem ======================================================================
setlocal

rem Folder with the database, password file, log and exports
set "DATA_DIR=C:\PMB Reports"
rem Folder where PourMyBev writes its nightly backups
set "PMB_BACKUPS=C:\Program Files (x86)\Table Tap Go Server\backups"
rem Folder for the daily database copies (synced to Google Drive)
set "BACKUP_TO=C:\PMB Backups"
rem Time of the nightly import (after PourMyBev's own backup)
set "IMPORT_AT=01:30"
rem Python to use
set "PYTHON=python"
rem Port of the web page
set "PORT=8586"

if exist "%~dp0..\site_settings.cmd" call "%~dp0..\site_settings.cmd"

rem The page password is read from keg_password.txt in DATA_DIR (one line, never put in GitHub)
set "BEER_PORTAL_PASSWORD="
if exist "%DATA_DIR%\keg_password.txt" set /p BEER_PORTAL_PASSWORD=<"%DATA_DIR%\keg_password.txt"
if not defined BEER_PORTAL_PASSWORD echo WARNING: no keg_password.txt in %DATA_DIR% - the page will have NO password.

cd /d "%DATA_DIR%"
"%PYTHON%" "%~dp0..\beer_manager.py" --port %PORT% --backup-dir "%PMB_BACKUPS%" --auto-import %IMPORT_AT% --backup-to "%BACKUP_TO%"
