<#
  PMB Inventory Manager - install or update on the PMB computer (Windows 10/11).
  Start it with "Install or Update (PMB Server).bat" (double-click), or let the Setup.exe run it
  (-Unattended with the answers as parameters, no questions). Safe to run again:
  running a newer kit is how you upgrade. Your database, password and settings are kept.

  What it does:
    1. Finds Python 3.9+ (installs it with winget if missing) and installs openpyxl + tzdata.
    2. Asks for (or keeps) the folders: program, data, PourMyBev backups, backup copies.
    3. Stops a running PMB Inventory Manager, copies the new program into the program folder.
    4. Writes site_settings.cmd (never touched by later updates) and keg_password.txt
       (taken from an old start script if there is one, otherwise asked for).
    5. Creates/updates the Task Scheduler tasks "PMB Inventory Manager Service" (at startup)
       and "PMB Backup to Google Drive" (daily 2:00 am).
    6. Starts it, checks the web page answers, tidies the old numbered program files.
  Before v1.0.2 the program was called Keg Inventory Manager: an install in C:\keg_inventory_manager with the
  task "Keg Management Service" is moved over (its settings are kept, the old task and program folder removed).
#>
param(
    [switch]$Elevated,
    [switch]$Unattended,      # no questions: parameters, then existing settings, then defaults
    [string]$InstallDir = '', [string]$DataDir = '', [string]$PmbBackups = '', [string]$BackupTo = '',
    [string]$ImportAt = '', [string]$Port = '', [string]$KeepZips = '', [string]$RunUser = '',
    [string]$PasswordFile = '',   # one-line file with a new page password (deleted after reading)
    [switch]$NoBackupTask, [switch]$KeepOldFiles,
    [string]$LogFile = ''
)
$ErrorActionPreference = 'Stop'
if ($LogFile) { try { Start-Transcript -Path $LogFile -Force | Out-Null } catch { } }
$KitDir = Split-Path -Parent $MyInvocation.MyCommand.Path

function Step([string]$t) { Write-Host ''; Write-Host "== $t" -ForegroundColor Cyan }
function Ok([string]$t)   { Write-Host "   $t" -ForegroundColor Green }
function Info([string]$t) { Write-Host "   $t" }
function Warn([string]$t) { Write-Host "   $t" -ForegroundColor Yellow }
function Fail([string]$t) {
    Write-Host ''; Write-Host "STOPPED: $t" -ForegroundColor Red
    if ($Unattended) { if ($LogFile) { try { Stop-Transcript | Out-Null } catch { } }; exit 1 }
    Read-Host 'Press Enter to close' | Out-Null; exit 1
}
function Ask([string]$q, [string]$default) {
    if ($Unattended) { Info "$q`: $default"; return $default }
    $a = Read-Host "   $q [$default]"
    if ([string]::IsNullOrWhiteSpace($a)) { return $default }
    return $a.Trim().Trim('"')
}
function AskYes([string]$q, [bool]$default = $true) {
    if ($Unattended) { return $default }
    $d = if ($default) { 'Y/n' } else { 'y/N' }
    $a = Read-Host "   $q [$d]"
    if ([string]::IsNullOrWhiteSpace($a)) { return $default }
    return $a.Trim().ToLower().StartsWith('y')
}

# ---------------------------------------------------------------- administrator
$principal = New-Object Security.Principal.WindowsPrincipal([Security.Principal.WindowsIdentity]::GetCurrent())
if (-not $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    if ($Elevated -or $Unattended) { Fail 'Administrator rights are needed (to create the scheduled tasks). Run it from an administrator account.' }
    Write-Host 'Asking Windows for administrator rights ...'
    Start-Process -FilePath 'powershell.exe' -Verb RunAs -ArgumentList @(
        '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', "`"$PSCommandPath`"", '-Elevated')
    exit
}

Write-Host ''
Write-Host 'PMB Inventory Manager - install or update on the PMB computer' -ForegroundColor White
Write-Host '(Press Enter to accept the value in [brackets].)'

# ---------------------------------------------------------------- the files to install
Step 'Kit'
$Src = $null
foreach ($c in @((Join-Path $KitDir 'app'), (Resolve-Path (Join-Path $KitDir '..\..') -ErrorAction SilentlyContinue))) {
    if ($c -and (Test-Path (Join-Path $c 'beer_manager.py'))) { $Src = [string]$c; break }
}
if (-not $Src) { Fail "beer_manager.py not found next to this installer. Unzip the whole kit and run it from the unzipped folder." }
$verLine = Select-String -Path (Join-Path $Src 'beer_manager.py') -Pattern '^APP_VERSION\s*=\s*"([^"]+)"' | Select-Object -First 1
$Version = if ($verLine) { $verLine.Matches[0].Groups[1].Value } else { '?' }
Ok "Installing PMB Inventory Manager $Version from $Src"

# ---------------------------------------------------------------- Python
Step 'Python'
function Test-Python([string]$exe, [string[]]$pre = @()) {
    try {
        $out = & $exe @pre -c 'import sys; print(sys.executable); print(sys.version_info >= (3, 9))' 2>$null
        if ($LASTEXITCODE -eq 0 -and $out.Count -ge 2 -and $out[1] -eq 'True' -and (Test-Path $out[0])) { return $out[0] }
    } catch { }
    return $null
}
function Find-Python {
    $p = Test-Python 'py' @('-3'); if ($p) { return $p }
    $p = Test-Python 'python'; if ($p) { return $p }
    foreach ($glob in @("$env:ProgramFiles\Python3*\python.exe", "$env:LOCALAPPDATA\Programs\Python\Python3*\python.exe")) {
        foreach ($f in (Get-ChildItem $glob -ErrorAction SilentlyContinue | Sort-Object FullName -Descending)) {
            $p = Test-Python $f.FullName; if ($p) { return $p }
        }
    }
    return $null
}
$Python = Find-Python
if (-not $Python) {
    Warn 'Python 3.9 or newer was not found.'
    if ((Get-Command winget -ErrorAction SilentlyContinue) -and (AskYes 'Install Python 3.12 now with winget?')) {
        & winget install -e --id Python.Python.3.12 --scope machine --accept-package-agreements --accept-source-agreements
        $Python = Find-Python
    }
    if (-not $Python) { Fail 'Install Python from python.org (tick "Add python.exe to PATH"), then run this installer again.' }
}
Ok "Python: $Python"
Info 'Installing/updating openpyxl and tzdata ...'
& $Python -m pip install --upgrade --disable-pip-version-check --quiet openpyxl tzdata
if ($LASTEXITCODE -ne 0) { Warn 'pip could not install openpyxl/tzdata (Excel downloads need openpyxl). Continuing.' } else { Ok 'openpyxl and tzdata are installed.' }

# ---------------------------------------------------------------- settings
Step 'Folders and settings'
$InstallDir = if ($InstallDir) { $InstallDir.TrimEnd('\') } else { 'C:\pmb_inventory_manager' }
$settings = [ordered]@{
    DATA_DIR    = 'C:\PMB Reports'
    PMB_BACKUPS = 'C:\Program Files (x86)\Table Tap Go Server\backups'
    BACKUP_TO   = 'C:\PMB Backups'
    IMPORT_AT   = '01:30'
    PORT        = '8586'
    KEEP_ZIPS   = '45'
}
$OldDir = 'C:\keg_inventory_manager'     # where it was installed before v1.0.2 (Keg Inventory Manager)
$OldTask = 'Keg Management Service'
$siteFile = Join-Path $InstallDir 'site_settings.cmd'
if (-not (Test-Path $siteFile) -and (Test-Path (Join-Path $OldDir 'site_settings.cmd'))) {
    $siteFile = Join-Path $OldDir 'site_settings.cmd'      # first install after the rename: keep the old settings
}
if (Test-Path $siteFile) {
    foreach ($line in Get-Content $siteFile) {
        if ($line -match '^\s*set\s+"([A-Z_]+)=(.*)"\s*$' -and $settings.Contains($Matches[1])) { $settings[$Matches[1]] = $Matches[2] }
    }
    Ok "Using the settings from your last install ($siteFile)."
}
# answers given as parameters (Setup.exe) win over the saved settings
foreach ($pair in @(@('DATA_DIR', $DataDir), @('PMB_BACKUPS', $PmbBackups), @('BACKUP_TO', $BackupTo),
                    @('IMPORT_AT', $ImportAt), @('PORT', $Port), @('KEEP_ZIPS', $KeepZips))) {
    if ($pair[1]) { $settings[$pair[0]] = $pair[1].Trim().TrimEnd('\') }
}
if ($Unattended) {
    if ($settings.IMPORT_AT -notmatch '^([01]\d|2[0-3]):[0-5]\d$') { Fail "Import time '$($settings.IMPORT_AT)' must be HH:MM, for example 01:30." }
    if ($settings.PORT -notmatch '^\d{2,5}$') { Fail "Port '$($settings.PORT)' must be a number such as 8586." }
    if ($settings.KEEP_ZIPS -notmatch '^\d+$') { Fail "Zips to keep '$($settings.KEEP_ZIPS)' must be a number." }
}
$InstallDir = Ask 'Program folder' $InstallDir
$siteFile = Join-Path $InstallDir 'site_settings.cmd'
$settings.DATA_DIR    = Ask 'Data folder (database, password, log)' $settings.DATA_DIR
$settings.PMB_BACKUPS = Ask "PourMyBev's backup folder" $settings.PMB_BACKUPS
if (-not (Test-Path $settings.PMB_BACKUPS)) { Warn "That folder doesn't exist (yet). Nightly imports will find nothing until it does." }
$settings.BACKUP_TO   = Ask 'Folder for the daily backup copies (synced to Google Drive)' $settings.BACKUP_TO
do { $settings.IMPORT_AT = Ask 'Nightly import time (HH:MM, after PourMyBev''s own backup)' $settings.IMPORT_AT }
until ($settings.IMPORT_AT -match '^([01]\d|2[0-3]):[0-5]\d$')
do { $settings.PORT = Ask 'Web page port' $settings.PORT } until ($settings.PORT -match '^\d{2,5}$')
do { $settings.KEEP_ZIPS = Ask 'How many zipped PourMyBev backups to keep' $settings.KEEP_ZIPS } until ($settings.KEEP_ZIPS -match '^\d+$')
foreach ($d in @($InstallDir, $settings.DATA_DIR, $settings.BACKUP_TO)) {
    if (-not (Test-Path $d)) { New-Item -ItemType Directory -Path $d | Out-Null; Ok "Created $d" }
}
$DataDir = $settings.DATA_DIR

# ---------------------------------------------------------------- stop a running copy
Step 'Stopping PMB Inventory Manager if it is running'
foreach ($name in @('PMB Inventory Manager Service', $OldTask)) {
    $t = Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue
    if ($t -and $t.State -eq 'Running') { Stop-ScheduledTask -TaskName $name; Ok "Stopped task '$name'." }
}
$procs = Get-CimInstance Win32_Process -Filter "Name LIKE 'python%'" -ErrorAction SilentlyContinue |
         Where-Object { $_.CommandLine -match 'beer_manager' }
foreach ($p in $procs) {
    try { Stop-Process -Id $p.ProcessId -Force -ErrorAction Stop; Ok "Stopped $($p.Name) (process $($p.ProcessId))." } catch { }
}
if (-not $procs) { Info 'It was not running.' }
Start-Sleep -Seconds 2

# ---------------------------------------------------------------- copy the program
Step "Copying the program to $InstallDir"
$sameFolder = ((Resolve-Path $Src).Path.TrimEnd('\') -ieq (Resolve-Path $InstallDir).Path.TrimEnd('\'))
if ($sameFolder) {
    Info 'The program is already in this folder (Setup.exe or a Git checkout): nothing to copy.'
} else {
    $files = @('beer_manager.py', 'CHANGELOG.md', 'windows\start_pmb_inventory_manager.bat', 'windows\Backup_PMB_DB_to_Google.bat',
               'windows\start_laptop_copy.bat', 'docs\PMB_Inventory_Manager_Guide.pdf')
    foreach ($f in $files) {
        $from = Join-Path $Src $f
        if (-not (Test-Path $from)) { continue }
        $to = Join-Path $InstallDir $f
        New-Item -ItemType Directory -Path (Split-Path $to) -Force | Out-Null
        Copy-Item -Path $from -Destination $to -Force
        Unblock-File -Path $to -ErrorAction SilentlyContinue
    }
    Ok "Copied beer_manager.py ($Version) and the scripts."
}

# ---------------------------------------------------------------- site_settings.cmd
$lines = @('@rem PMB Inventory Manager - settings for this computer. Written by the installer;',
           '@rem updates and Git never replace this file. Edit it, then restart PMB Inventory Manager.')
foreach ($k in $settings.Keys) { $lines += "set `"$k=$($settings[$k])`"" }
$lines += "set `"PYTHON=$Python`""
[IO.File]::WriteAllLines($siteFile, $lines)
Ok "Settings saved in $siteFile"

# ---------------------------------------------------------------- password
Step 'Page password'
$pwFile = Join-Path $DataDir 'keg_password.txt'
$oldBat = Join-Path $DataDir 'start_pmb_inventory_manager.bat'
$oldPw = $null
if (Test-Path $oldBat) {
    $m = Select-String -Path $oldBat -Pattern '--password\s+"([^"]+)"|--password\s+(\S+)' | Select-Object -First 1
    if ($m) { $oldPw = if ($m.Matches[0].Groups[1].Success) { $m.Matches[0].Groups[1].Value } else { $m.Matches[0].Groups[2].Value } }
}
if ((Test-Path $pwFile) -and ((Get-Content $pwFile -TotalCount 1) -ne '')) {
    Ok "Keeping the password in $pwFile."
} elseif ($oldPw -and (AskYes "Use the password from your old start script ($oldBat)?")) {
    [IO.File]::WriteAllText($pwFile, $oldPw)
    Ok "Password moved into $pwFile."
} elseif ($Unattended) {
    $pa = $null
    if ($PasswordFile -and (Test-Path $PasswordFile)) {
        $pa = (Get-Content $PasswordFile -TotalCount 1)
        Remove-Item $PasswordFile -Force -ErrorAction SilentlyContinue
    }
    if (-not $pa) { Fail "No page password: $pwFile does not exist and none was given." }
    [IO.File]::WriteAllText($pwFile, $pa)
    Ok "Password saved in $pwFile."
} else {
    while ($true) {
        $a = Read-Host '   Choose the page password' -AsSecureString
        $b = Read-Host '   Type it again' -AsSecureString
        $pa = [Runtime.InteropServices.Marshal]::PtrToStringBSTR([Runtime.InteropServices.Marshal]::SecureStringToBSTR($a))
        $pb = [Runtime.InteropServices.Marshal]::PtrToStringBSTR([Runtime.InteropServices.Marshal]::SecureStringToBSTR($b))
        if ($pa -and $pa -eq $pb -and $pa -notmatch '["%]') { break }
        Warn 'They did not match, were empty, or contained " or % . Try again.'
    }
    [IO.File]::WriteAllText($pwFile, $pa)
    Ok "Password saved in $pwFile."
}

# ---------------------------------------------------------------- scheduled tasks
Step 'Task Scheduler'
Info 'The tasks run whether or not anyone is logged on. They are set to "Do not store password",'
Info 'so no Windows password is needed (the PourMyBev account can have none). They only use folders'
Info 'on this computer, which is all PMB Inventory Manager needs.'
$existing = Get-ScheduledTask -TaskName 'PMB Inventory Manager Service' -ErrorAction SilentlyContinue
if (-not $existing) { $existing = Get-ScheduledTask -TaskName $OldTask -ErrorAction SilentlyContinue }
$defaultUser = if ($RunUser) { $RunUser } elseif ($existing -and $existing.Principal.UserId) { $existing.Principal.UserId } else { $env:USERNAME }
$runUser = Ask 'Windows account the tasks run as (normally PourMyBev)' $defaultUser
if ($runUser -match '^(NT AUTHORITY\\)?SYSTEM$') { $runUser = 'NT AUTHORITY\SYSTEM' }
elseif ($runUser -notmatch '\\') { $runUser = "$env:COMPUTERNAME\$runUser" }
try { $null = (New-Object Security.Principal.NTAccount($runUser)).Translate([Security.Principal.SecurityIdentifier]) }
catch { Fail "There is no Windows account '$runUser' on this computer." }
$logon = if ($runUser -eq 'NT AUTHORITY\SYSTEM') { 'ServiceAccount' } else { 'S4U' }
$taskPrincipal = New-ScheduledTaskPrincipal -UserId $runUser -LogonType $logon -RunLevel Highest

$startBat = Join-Path $InstallDir 'windows\start_pmb_inventory_manager.bat'
$backupBat = Join-Path $InstallDir 'windows\Backup_PMB_DB_to_Google.bat'
$log = Join-Path $DataDir 'start_pmb_inventory_manager.log'
$backupLog = Join-Path $DataDir 'backup_to_google.log'
try {
    $act = New-ScheduledTaskAction -Execute 'cmd.exe' -Argument "/c `"`"$startBat`" > `"$log`" 2>&1`"" -WorkingDirectory $DataDir
    $trg = New-ScheduledTaskTrigger -AtStartup
    $set = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable `
            -ExecutionTimeLimit ([TimeSpan]::Zero) -MultipleInstances IgnoreNew -DisallowHardTerminate
    Register-ScheduledTask -TaskName 'PMB Inventory Manager Service' -Action $act -Trigger $trg -Settings $set `
        -Principal $taskPrincipal -Force | Out-Null
    Ok "Task 'PMB Inventory Manager Service' (at startup, no time limit) is set up."
    if (Get-ScheduledTask -TaskName $OldTask -ErrorAction SilentlyContinue) {
        Unregister-ScheduledTask -TaskName $OldTask -Confirm:$false
        Ok "Removed the old task '$OldTask' (the same job under the name used before v1.0.2)."
    }

    if (AskYes "Set up the 2:00 am task 'PMB Backup to Google Drive' (zips PourMyBev's backup into $($settings.BACKUP_TO))?" (-not $NoBackupTask)) {
        $act2 = New-ScheduledTaskAction -Execute 'cmd.exe' -Argument "/c `"`"$backupBat`" > `"$backupLog`" 2>&1`"" -WorkingDirectory $DataDir
        $trg2 = New-ScheduledTaskTrigger -Daily -At '02:00'
        $set2 = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable `
                 -ExecutionTimeLimit (New-TimeSpan -Hours 2) -MultipleInstances IgnoreNew
        Register-ScheduledTask -TaskName 'PMB Backup to Google Drive' -Action $act2 -Trigger $trg2 -Settings $set2 `
            -Principal $taskPrincipal -Force | Out-Null
        Ok "Task 'PMB Backup to Google Drive' (daily 2:00 am) is set up."
    }
} catch {
    Fail "Windows refused to create the task: $($_.Exception.Message)"
}

# ---------------------------------------------------------------- start and check
Step 'Starting PMB Inventory Manager'
Start-ScheduledTask -TaskName 'PMB Inventory Manager Service'
$url = "http://localhost:$($settings.PORT)/"
$up = $false
for ($i = 0; $i -lt 45 -and -not $up; $i++) {
    Start-Sleep -Seconds 2
    try { Invoke-WebRequest -Uri $url -UseBasicParsing -TimeoutSec 3 | Out-Null; $up = $true }
    catch { if ($_.Exception.Response -and [int]$_.Exception.Response.StatusCode -eq 401) { $up = $true } }
}
if ($up) { Ok "It is running: $url (from other computers: http://$($env:COMPUTERNAME):$($settings.PORT))" }
else { Warn "The page did not answer within 90 seconds. Read the last lines of $log (Notepad)." }

# ---------------------------------------------------------------- tidy the old layout
$oldPy = Get-ChildItem -Path $DataDir -Filter 'beer_manager*.py' -ErrorAction SilentlyContinue
$oldScripts = @($oldBat, (Join-Path $DataDir 'Backup_PMB_DB_to_Google.bat')) | Where-Object { Test-Path $_ }
if ($oldPy -or $oldScripts) {
    Step 'Old files from before the installer'
    foreach ($f in $oldPy) { Info $f.FullName }
    foreach ($f in $oldScripts) { Info $f }
    if (AskYes "Move them into $(Join-Path $DataDir 'old_files') (the old start script holds the password, so it is deleted instead)?" (-not $KeepOldFiles)) {
        $dest = Join-Path $DataDir 'old_files'
        New-Item -ItemType Directory -Path $dest -Force | Out-Null
        foreach ($f in $oldPy) { Move-Item -Path $f.FullName -Destination $dest -Force }
        $oldBackupBat = Join-Path $DataDir 'Backup_PMB_DB_to_Google.bat'
        if (Test-Path $oldBackupBat) { Move-Item -Path $oldBackupBat -Destination $dest -Force }
        if (Test-Path $oldBat) { Remove-Item -Path $oldBat -Force }
        Ok 'Done.'
    }
}

# ---------------------------------------------------------------- the program folder used before v1.0.2
if ((Test-Path $OldDir) -and ($OldDir -ine $InstallDir.TrimEnd('\')) -and (Test-Path (Join-Path $OldDir 'beer_manager.py')) -and
    -not (Get-ChildItem -Path $OldDir -Recurse -Filter '*.sqlite3' -ErrorAction SilentlyContinue)) {
    Step "Removing the old program folder $OldDir"
    Info 'It held only the program and its settings (your data folder is not touched); both are now in the new folder.'
    try { Remove-Item -LiteralPath $OldDir -Recurse -Force -ErrorAction Stop; Ok 'Removed.' }
    catch { Warn "Could not remove $OldDir ($($_.Exception.Message)); delete it by hand." }
}

Step 'Finished'
Ok "PMB Inventory Manager $Version is installed in $InstallDir."
Info "To update later: run the installer from a newer kit (or 'git pull' in $InstallDir, then Restart on the page)."
if ($Unattended) {
    if ($LogFile) { try { Stop-Transcript | Out-Null } catch { } }
    if ($up) { exit 0 } else { exit 3 }   # 3 = installed, but the page did not answer
}
if ($up -and (AskYes 'Open the page now?')) { Start-Process $url }
Read-Host 'Press Enter to close' | Out-Null
