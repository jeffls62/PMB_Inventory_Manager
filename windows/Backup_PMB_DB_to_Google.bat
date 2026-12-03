@echo off
rem ======================================================================
rem  PMB Inventory Manager - 2:00 am task "PMB Backup to Google Drive".
rem  Zips tonight's PourMyBev backup folder into BACKUP_TO (synced to
rem  Google Drive) and keeps the newest KEEP_ZIPS zips.
rem  Settings: the defaults below, overridden by ..\site_settings.cmd.
rem ======================================================================
setlocal enabledelayedexpansion

set "PMB_BACKUPS=C:\Program Files (x86)\Table Tap Go Server\backups"
set "BACKUP_TO=C:\PMB Backups"
set "KEEP_ZIPS=45"
if exist "%~dp0..\site_settings.cmd" call "%~dp0..\site_settings.cmd"

rem 1. Today's date as yyyy-MM-dd
for /f %%I in ('powershell -NoProfile -Command "(Get-Date).ToString('yyyy-MM-dd')"') do set "TODAY=%%I"

rem 2. Make sure the destination exists
if not exist "%BACKUP_TO%" mkdir "%BACKUP_TO%"

rem 3. Zip each of today's PourMyBev backup folders into its own .zip
set "FOUND="
for /d %%F in ("%PMB_BACKUPS%\%TODAY%_00*") do (
    set "FOUND=1"
    echo Zipping "%%~nxF" ...
    tar -a -c -f "%BACKUP_TO%\%%~nxF.zip" -C "%%~F" .
)
if not defined FOUND echo No PourMyBev backup folder for %TODAY% in "%PMB_BACKUPS%".

rem 4. Keep only the newest KEEP_ZIPS PourMyBev backup zips
powershell -NoProfile -Command "Get-ChildItem -LiteralPath '%BACKUP_TO%' -File -Filter '????-??-??_00*.zip' | Sort-Object Name -Descending | Select-Object -Skip %KEEP_ZIPS% | Remove-Item -Force"
endlocal
