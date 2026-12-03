@echo off
rem Double-click to install PMB Inventory Manager on a laptop or office computer (a copy of last
rem night's data from Google Drive), or to update it. No administrator rights needed.
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0Install-PMBInventoryManager-Client.ps1"
if errorlevel 1 pause
