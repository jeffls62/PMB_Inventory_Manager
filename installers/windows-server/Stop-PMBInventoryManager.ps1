# Used by the PMB Server Setup.exe before it replaces the files: stops a running PMB Inventory Manager.
$ErrorActionPreference = 'SilentlyContinue'
foreach ($t in @('PMB Inventory Manager Service', 'Keg Management Service')) { Stop-ScheduledTask -TaskName $t }   # (the old name before v1.0.2)
Get-CimInstance Win32_Process -Filter "Name LIKE 'python%'" |
    Where-Object { $_.CommandLine -match 'beer_manager' } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
Start-Sleep -Seconds 1
exit 0
