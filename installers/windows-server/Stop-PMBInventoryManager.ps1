# Used by the PMB Server Setup.exe before it replaces the files: stops a running PMB Inventory Manager.
$ErrorActionPreference = 'SilentlyContinue'
Stop-ScheduledTask -TaskName 'PMB Inventory Manager Service'
Get-CimInstance Win32_Process -Filter "Name LIKE 'python%'" |
    Where-Object { $_.CommandLine -match 'beer_manager' } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
Start-Sleep -Seconds 1
exit 0
