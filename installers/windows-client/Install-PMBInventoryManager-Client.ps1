<#
  PMB Inventory Manager - install or update on a laptop / office computer (Windows 10/11).
  Start it with "Install or Update (Laptop).bat" (double-click). No administrator rights needed.

  The laptop opens a COPY of last night's database, taken from the "PMB Backups" folder that
  Google Drive for desktop shows on this computer. Changes made on the laptop stay on the laptop.

  What it does:
    1. Finds Python 3.9+ (installs it with winget if missing) and installs openpyxl + tzdata.
    2. Copies the program to %LOCALAPPDATA%\PMBInventoryManager\app.
    3. Finds the Google Drive "PMB Backups" folder and saves it in client_settings.cmd.
    4. Puts a "PMB Inventory Manager (copy)" icon on the Desktop and in the Start menu.
#>
param(
    [switch]$Unattended,          # no questions (Setup.exe): parameters, then saved settings, then defaults
    [string]$DriveBackups = '',   # the Google Drive "PMB Backups" folder; empty = find it
    [string]$Port = '',
    [switch]$NoShortcuts,         # Setup.exe makes its own shortcuts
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

Write-Host ''
Write-Host 'PMB Inventory Manager - install or update on this laptop / computer' -ForegroundColor White
Write-Host '(Press Enter to accept the value in [brackets].)'

# ---------------------------------------------------------------- the files to install
Step 'Kit'
$Src = $null
foreach ($c in @((Join-Path $KitDir 'app'), (Resolve-Path (Join-Path $KitDir '..\..') -ErrorAction SilentlyContinue))) {
    if ($c -and (Test-Path (Join-Path $c 'beer_manager.py'))) { $Src = [string]$c; break }
}
if (-not $Src) { Fail 'beer_manager.py not found next to this installer. Unzip the whole kit and run it from the unzipped folder.' }
$verLine = Select-String -Path (Join-Path $Src 'beer_manager.py') -Pattern '^APP_VERSION\s*=\s*"([^"]+)"' | Select-Object -First 1
$Version = if ($verLine) { $verLine.Matches[0].Groups[1].Value } else { '?' }
Ok "Installing PMB Inventory Manager $Version"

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
    foreach ($glob in @("$env:LOCALAPPDATA\Programs\Python\Python3*\python.exe", "$env:ProgramFiles\Python3*\python.exe")) {
        foreach ($f in (Get-ChildItem $glob -ErrorAction SilentlyContinue | Sort-Object FullName -Descending)) {
            $p = Test-Python $f.FullName; if ($p) { return $p }
        }
    }
    return $null
}
$Python = Find-Python
if (-not $Python) {
    Warn 'Python 3.9 or newer was not found.'
    if ((Get-Command winget -ErrorAction SilentlyContinue) -and (AskYes 'Install Python 3.12 now with winget (for this user only)?')) {
        & winget install -e --id Python.Python.3.12 --scope user --accept-package-agreements --accept-source-agreements
        $Python = Find-Python
    }
    if (-not $Python) { Fail 'Install Python from python.org (tick "Add python.exe to PATH"), then run this installer again.' }
}
Ok "Python: $Python"
Info 'Installing/updating openpyxl and tzdata ...'
& $Python -m pip install --user --upgrade --disable-pip-version-check --quiet openpyxl tzdata
if ($LASTEXITCODE -ne 0) { Warn 'pip could not install openpyxl/tzdata (Excel downloads need openpyxl). Continuing.' } else { Ok 'openpyxl and tzdata are installed.' }

# ---------------------------------------------------------------- copy the program
$Home_ = Join-Path $env:LOCALAPPDATA 'PMBInventoryManager'
$AppDir = Join-Path $Home_ 'app'
Step "Copying the program to $AppDir"
$running = Get-CimInstance Win32_Process -Filter "Name LIKE 'python%'" -ErrorAction SilentlyContinue |
           Where-Object { $_.CommandLine -match [regex]::Escape($AppDir) }
if ($running -and $Unattended) { foreach ($p in $running) { try { Stop-Process -Id $p.ProcessId -Force } catch { } } }
elseif ($running) { Warn 'PMB Inventory Manager is open on this computer: close its black window, then press Enter.'; Read-Host | Out-Null }
New-Item -ItemType Directory -Path $AppDir -Force | Out-Null
$sameFolder = ((Resolve-Path $Src).Path.TrimEnd('\') -ieq (Resolve-Path $AppDir).Path.TrimEnd('\'))
foreach ($f in @('beer_manager.py', 'CHANGELOG.md', 'windows\start_laptop_copy.bat', 'docs\PMB_Inventory_Manager_Guide.pdf', 'assets\keg.ico')) {
    if ($sameFolder) { break }
    $from = Join-Path $Src $f
    if (-not (Test-Path $from)) { continue }
    $to = Join-Path $AppDir $f
    New-Item -ItemType Directory -Path (Split-Path $to) -Force | Out-Null
    Copy-Item -Path $from -Destination $to -Force
    Unblock-File -Path $to -ErrorAction SilentlyContinue
}
Ok "Copied beer_manager.py ($Version)."

# ---------------------------------------------------------------- where the backups are
Step 'Google Drive "PMB Backups" folder'
$settingsFile = Join-Path $Home_ 'client_settings.cmd'
$OldHome = Join-Path $env:LOCALAPPDATA 'KegInventoryManager'    # before v1.0.2 (Keg Inventory Manager)
$readFrom = if (Test-Path $settingsFile) { $settingsFile } else { Join-Path $OldHome 'client_settings.cmd' }
$settings = [ordered]@{ DRIVE_BACKUPS = ''; PORT = '8586' }
if (Test-Path $readFrom) {
    foreach ($line in Get-Content $readFrom) {
        if ($line -match '^\s*set\s+"([A-Z_]+)=(.*)"\s*$' -and $settings.Contains($Matches[1])) { $settings[$Matches[1]] = $Matches[2] }
    }
}
function Test-Backups([string]$d) {
    return ($d -and (Test-Path -LiteralPath $d) -and (Get-ChildItem -LiteralPath $d -Filter 'master_beer-backup-*.sqlite3' -ErrorAction SilentlyContinue | Select-Object -First 1))
}
if ($Port) { $settings.PORT = $Port }
if ($DriveBackups) { $settings.DRIVE_BACKUPS = $DriveBackups.Trim().TrimEnd('\\') }
$found = @()
if (Test-Backups $settings.DRIVE_BACKUPS) { $found += $settings.DRIVE_BACKUPS }
$roots = Get-PSDrive -PSProvider FileSystem -ErrorAction SilentlyContinue | ForEach-Object { $_.Root }
foreach ($r in $roots) {
    foreach ($pattern in @('Other computers\*\PMB Backups', 'My Drive\PMB Backups', 'My Drive\*\PMB Backups',
                           '.shortcut-targets-by-id\*\PMB Backups', 'Shared drives\*\PMB Backups')) {
        $hits = Get-Item -Path (Join-Path $r $pattern) -Force -ErrorAction SilentlyContinue
        foreach ($h in $hits) { if ((Test-Backups $h.FullName) -and ($found -notcontains $h.FullName)) { $found += $h.FullName } }
    }
}
$drive = $null
if ($found.Count -gt 0) {
    Info 'Found:'
    for ($i = 0; $i -lt $found.Count; $i++) { Info "  $($i + 1). $($found[$i])" }
    $pick = Ask 'Use which one (number), or type a different folder' '1'
    if ($pick -match '^\d+$' -and [int]$pick -ge 1 -and [int]$pick -le $found.Count) { $drive = $found[[int]$pick - 1] } else { $drive = $pick }
} else {
    Warn 'No "PMB Backups" folder with master_beer-backup-*.sqlite3 files was found.'
    Info 'Google Drive for desktop must be installed and signed in, and the folder shared with you (INSTALL.md part B1).'
    Info 'To get the path: File Explorer -> G: -> open the PMB Backups folder -> click the address bar -> copy.'
    $drive = Ask 'Paste the folder path (or press Enter to set it later)' $settings.DRIVE_BACKUPS
}
if ($DriveBackups) { $drive = $settings.DRIVE_BACKUPS }   # given by Setup.exe: use exactly that
if ($drive -and -not (Test-Backups $drive)) { Warn "No master_beer-backup-*.sqlite3 in '$drive' yet. The icon will say so until Google Drive has the files." }
$settings.DRIVE_BACKUPS = $drive
New-Item -ItemType Directory -Path $Home_ -Force | Out-Null
$lines = @('@rem PMB Inventory Manager (laptop copy) - settings for this computer, written by the installer.',
           '@rem Updates never replace this file. DRIVE_BACKUPS = the Google Drive "PMB Backups" folder.')
foreach ($k in $settings.Keys) { $lines += "set `"$k=$($settings[$k])`"" }
$lines += "set `"PYTHON=$Python`""
$lines += "set `"PROGRAM=$(Join-Path $AppDir 'beer_manager.py')`""
[IO.File]::WriteAllLines($settingsFile, $lines)
Ok "Settings saved in $settingsFile"

# ---------------------------------------------------------------- shortcuts
Step 'Shortcuts'
$shell = New-Object -ComObject WScript.Shell
$target = Join-Path $AppDir 'windows\start_laptop_copy.bat'
$places = @([Environment]::GetFolderPath('Desktop'), (Join-Path ([Environment]::GetFolderPath('Programs')) ''))
if ($NoShortcuts) { $places = @() }
foreach ($p in $places) {
    $lnk = $shell.CreateShortcut((Join-Path $p 'PMB Inventory Manager (copy).lnk'))
    $lnk.TargetPath = $target
    $lnk.WorkingDirectory = $Home_
    $lnk.Description = "PMB Inventory Manager - a copy of last night's data from Google Drive"
    $kegIco = Join-Path $AppDir 'assets\keg.ico'
    $lnk.IconLocation = if (Test-Path $kegIco) { "$kegIco,0" } else { "$env:SystemRoot\System32\shell32.dll,13" }
    $lnk.Save()
}
if (-not $NoShortcuts) { Ok 'Desktop and Start menu: "PMB Inventory Manager (copy)".' }

# ---------------------------------------------------------------- the copy installed before v1.0.2
if (Test-Path $OldHome) {
    Step "Removing the old copy in $OldHome"
    foreach ($p in @([Environment]::GetFolderPath('Desktop'), [Environment]::GetFolderPath('Programs'))) {
        foreach ($n in @('Keg Inventory Manager (copy).lnk', 'Keg Inventory Manager guide.lnk')) {
            Remove-Item -LiteralPath (Join-Path $p $n) -Force -ErrorAction SilentlyContinue
        }
    }
    try { Remove-Item -LiteralPath $OldHome -Recurse -Force -ErrorAction Stop; Ok 'Removed (it held only the program and last night''s copy).' }
    catch { Warn "Could not remove $OldHome ($($_.Exception.Message)); delete it by hand." }
}

Step 'Finished'
Ok "PMB Inventory Manager $Version is installed for $env:USERNAME."
Info "Double-click 'PMB Inventory Manager (copy)' on the Desktop. It opens http://localhost:$($settings.PORT) with the newest backup."
Info 'If Windows Firewall asks about Python, click Cancel (the laptop copy is for this computer only).'
Info 'To update later: run the installer from a newer kit.'
if ($Unattended) { if ($LogFile) { try { Stop-Transcript | Out-Null } catch { } }; exit 0 }
if ($drive -and (Test-Backups $drive) -and (AskYes 'Open it now?')) { Start-Process -FilePath $target -WorkingDirectory $Home_ }
Read-Host 'Press Enter to close' | Out-Null
