# Used by the PMB Server uninstaller: stops PMB Inventory Manager and removes its two
# Task Scheduler tasks. The data folder (database, password, backups) is NOT touched.
$ErrorActionPreference = 'SilentlyContinue'
foreach ($t in @('PMB Inventory Manager Service', 'Keg Management Service')) { Stop-ScheduledTask -TaskName $t }
Get-CimInstance Win32_Process -Filter "Name LIKE 'python%'" |
    Where-Object { $_.CommandLine -match 'beer_manager' } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
foreach ($t in @('PMB Inventory Manager Service', 'Keg Management Service', 'PMB Backup to Google Drive')) {
    Unregister-ScheduledTask -TaskName $t -Confirm:$false
}
exit 0
