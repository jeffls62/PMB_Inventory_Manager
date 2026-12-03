@echo off
rem Double-click to install PMB Inventory Manager on the PMB computer, or to update it.
rem Windows asks for administrator rights (needed for the Task Scheduler tasks).
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0Install-PMBInventoryManager-Server.ps1"
if errorlevel 1 pause
