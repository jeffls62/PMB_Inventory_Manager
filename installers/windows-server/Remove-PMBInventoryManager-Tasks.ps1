# Used by the PMB Server uninstaller: stops PMB Inventory Manager and removes its two
# Task Scheduler tasks. The data folder (database, password, backups) is NOT touched.
$ErrorActionPreference = 'SilentlyContinue'
Stop-ScheduledTask -TaskName 'PMB Inventory Manager Service'
Get-CimInstance Win32_Process -Filter "Name LIKE 'python%'" |
    Where-Object { $_.CommandLine -match 'beer_manager' } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
foreach ($t in @('PMB Inventory Manager Service', 'PMB Backup to Google Drive')) {
    Unregister-ScheduledTask -TaskName $t -Confirm:$false
}
exit 0
