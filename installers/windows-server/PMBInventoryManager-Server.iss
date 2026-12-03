; PMB Inventory Manager - Setup.exe for the PMB computer (Inno Setup 6).
; Built by .github/workflows/build-kits.yml:
;   iscc /DAppVersion=v43 /DSrc=<repo> /DOutDir=<repo>\dist installers\windows-server\PMBInventoryManager-Server.iss
; The wizard collects the answers; Install-PMBInventoryManager-Server.ps1 -Unattended does the work
; (the same script as the zip kit). Silent install (tests): /VERYSILENT /DATADIR=.. /PMBBACKUPS=..
; /BACKUPTO=.. /IMPORTAT=.. /PORT=.. /KEEPZIPS=.. /RUNUSER=.. /PAGEPASSWORD=.. (empty = keep the saved ones).

#ifndef AppVersion
  #define AppVersion "dev"
#endif
#ifndef Src
  #define Src "..\.."
#endif
#ifndef OutDir
  #define OutDir "..\..\dist"
#endif

[Setup]
AppId={{6F3A1C52-8E44-4B7B-9C1D-3A5E2F9B7C41}
AppName=PMB Inventory Manager (PMB Server)
AppVersion={#AppVersion}
AppVerName=PMB Inventory Manager {#AppVersion} (PMB Server)
AppPublisher=PMB Inventory Manager
DefaultDirName=C:\pmb_inventory_manager
; v1.0.2: not the previous folder, so an install in the old C:\keg_inventory_manager moves to the new one
UsePreviousAppDir=no
DirExistsWarning=no
DisableProgramGroupPage=yes
PrivilegesRequired=admin
OutputDir={#OutDir}
OutputBaseFilename=PMBInventoryManager-{#AppVersion}-PMB-Server-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
CloseApplications=no
SetupLogging=yes
UninstallDisplayName=PMB Inventory Manager (PMB Server)
SetupIconFile={#Src}\assets\keg.ico
UninstallDisplayIcon={app}\assets\keg.ico

[Messages]
WelcomeLabel2=This installs or updates PMB Inventory Manager {#AppVersion} on the PMB computer.%n%nYour database, page password and settings are kept. Running a newer Setup later is how you update.

[Tasks]
Name: "backuptask"; Description: "Create the 2:00 am task ""PMB Backup to Google Drive"" (zips PourMyBev's nightly backup)"
Name: "tidyold"; Description: "Move old numbered program files (beer_manager-v*.py) out of the data folder and delete the old start script (it holds the password)"

[Files]
Source: "{#Src}\beer_manager.py"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#Src}\assets\keg.ico"; DestDir: "{app}\assets"; Flags: ignoreversion
Source: "{#Src}\CHANGELOG.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#Src}\windows\*.bat"; DestDir: "{app}\windows"; Flags: ignoreversion
Source: "{#Src}\windows\tasks\*.xml"; DestDir: "{app}\windows\tasks"; Flags: ignoreversion
Source: "{#Src}\docs\PMB_Inventory_Manager_Guide.pdf"; DestDir: "{app}\docs"; Flags: ignoreversion skipifsourcedoesntexist
Source: "{#Src}\installers\windows-server\Install-PMBInventoryManager-Server.ps1"; DestDir: "{app}\installers\windows-server"; Flags: ignoreversion
Source: "{#Src}\installers\windows-server\Remove-PMBInventoryManager-Tasks.ps1"; DestDir: "{app}\installers\windows-server"; Flags: ignoreversion
Source: "{#Src}\installers\windows-server\Stop-PMBInventoryManager.ps1"; Flags: dontcopy

[Run]
Filename: "http://localhost:{code:GetPort}/"; Description: "Open PMB Inventory Manager"; Flags: postinstall shellexec nowait skipifsilent

[UninstallRun]
Filename: "powershell.exe"; Parameters: "-NoProfile -ExecutionPolicy Bypass -File ""{app}\installers\windows-server\Remove-PMBInventoryManager-Tasks.ps1"""; Flags: runhidden waituntilterminated; RunOnceId: "RemoveTasks"

[UninstallDelete]
Type: files; Name: "{app}\site_settings.cmd"
Type: files; Name: "{app}\install_log.txt"
Type: dirifempty; Name: "{app}"

[Code]
var
  FolderPage: TInputDirWizardPage;
  SchedulePage: TInputQueryWizardPage;
  PasswordPage: TInputQueryWizardPage;
  SettingsLoaded: Boolean;

function GetParam(Name, Def: String): String;
begin
  Result := ExpandConstant('{param:' + Name + '|' + Def + '}');
end;

{ value of  set "NAME=value"  in site_settings.cmd, or Default. The first install after the rename (v1.0.2) finds
  the settings in the old folder C:\keg_inventory_manager. }
function SavedSetting(Name, Def: String): String;
var
  Lines: TArrayOfString;
  I: Integer;
  Prefix, L, F: String;
begin
  Result := Def;
  Prefix := 'set "' + Name + '=';
  F := AddBackslash(WizardDirValue) + 'site_settings.cmd';
  if not FileExists(F) then F := 'C:\keg_inventory_manager\site_settings.cmd';
  if LoadStringsFromFile(F, Lines) then
    for I := 0 to GetArrayLength(Lines) - 1 do begin
      L := Trim(Lines[I]);
      if (Pos(Uppercase(Prefix), Uppercase(L)) = 1) and (Length(L) > Length(Prefix)) then
        Result := Copy(L, Length(Prefix) + 1, Length(L) - Length(Prefix) - 1);
    end;
end;

procedure InitializeWizard;
begin
  FolderPage := CreateInputDirPage(wpSelectDir, 'Folders',
    'Where PMB Inventory Manager keeps its data and finds the backups.',
    'Press Next to keep these (they are the folders used on PMB-PC).', False, '');
  FolderPage.Add('Data folder (database, page password, logs):');
  FolderPage.Add('PourMyBev''s own backup folder:');
  FolderPage.Add('Folder for the daily backup copies (synced to Google Drive):');

  SchedulePage := CreateInputQueryPage(FolderPage.ID, 'Schedule and account',
    'When the nightly import runs, and which Windows account runs PMB Inventory Manager.',
    'The account needs no Windows password: the tasks are set to "Do not store password".');
  SchedulePage.Add('Nightly import time (HH:MM, after PourMyBev''s own backup):', False);
  SchedulePage.Add('Web page port:', False);
  SchedulePage.Add('How many zipped PourMyBev backups to keep:', False);
  SchedulePage.Add('Windows account the tasks run as:', False);

  PasswordPage := CreateInputQueryPage(SchedulePage.ID, 'Page password',
    'The password people type to open PMB Inventory Manager in a browser.',
    'It is saved in keg_password.txt in the data folder (never in GitHub).');
  PasswordPage.Add('Page password:', True);
  PasswordPage.Add('Type it again:', True);
end;

procedure LoadSettings;
begin
  if SettingsLoaded then Exit;
  SettingsLoaded := True;
  FolderPage.Values[0] := GetParam('DATADIR', SavedSetting('DATA_DIR', 'C:\PMB Reports'));
  FolderPage.Values[1] := GetParam('PMBBACKUPS', SavedSetting('PMB_BACKUPS', 'C:\Program Files (x86)\Table Tap Go Server\backups'));
  FolderPage.Values[2] := GetParam('BACKUPTO', SavedSetting('BACKUP_TO', 'C:\PMB Backups'));
  SchedulePage.Values[0] := GetParam('IMPORTAT', SavedSetting('IMPORT_AT', '01:30'));
  SchedulePage.Values[1] := GetParam('PORT', SavedSetting('PORT', '8586'));
  SchedulePage.Values[2] := GetParam('KEEPZIPS', SavedSetting('KEEP_ZIPS', '45'));
  SchedulePage.Values[3] := GetParam('RUNUSER', 'PourMyBev');
end;

procedure CurPageChanged(CurPageID: Integer);
begin
  if CurPageID = FolderPage.ID then LoadSettings;
end;

{ a password is already there (keg_password.txt, or the old start script's --password) }
function HavePassword: Boolean;
var
  S: AnsiString;
  DataDir: String;
begin
  LoadSettings;
  DataDir := AddBackslash(FolderPage.Values[0]);
  Result := FileExists(DataDir + 'keg_password.txt');
  if (not Result) and LoadStringFromFile(DataDir + 'start_pmb_inventory_manager.bat', S) then
    Result := Pos('--password', String(S)) > 0;
end;

function ShouldSkipPage(PageID: Integer): Boolean;
begin
  Result := (PageID = PasswordPage.ID) and HavePassword;
end;

function NextButtonClick(CurPageID: Integer): Boolean;
var
  T: String;
begin
  Result := True;
  LoadSettings;
  if CurPageID = SchedulePage.ID then begin
    T := SchedulePage.Values[0];
    if (Length(T) <> 5) or (T[3] <> ':') then begin
      MsgBox('The import time must look like 01:30.', mbError, MB_OK); Result := False; Exit;
    end;
    if StrToIntDef(SchedulePage.Values[1], -1) <= 0 then begin
      MsgBox('The port must be a number, such as 8586.', mbError, MB_OK); Result := False; Exit;
    end;
    if StrToIntDef(SchedulePage.Values[2], -1) < 0 then begin
      MsgBox('The number of zips to keep must be a number, such as 45.', mbError, MB_OK); Result := False; Exit;
    end;
    if Trim(SchedulePage.Values[3]) = '' then begin
      MsgBox('Type the Windows account the tasks run as (normally PourMyBev).', mbError, MB_OK); Result := False; Exit;
    end;
  end;
  if (CurPageID = PasswordPage.ID) and not WizardSilent then begin
    if (PasswordPage.Values[0] = '') or (PasswordPage.Values[0] <> PasswordPage.Values[1]) then begin
      MsgBox('The two passwords are empty or do not match.', mbError, MB_OK); Result := False; Exit;
    end;
    if (Pos('"', PasswordPage.Values[0]) > 0) or (Pos('%', PasswordPage.Values[0]) > 0) then begin
      MsgBox('The password cannot contain " or %.', mbError, MB_OK); Result := False; Exit;
    end;
  end;
end;

function GetPort(Dummy: String): String;
begin
  LoadSettings;
  Result := SchedulePage.Values[1];
end;

{ stop the running copy before its files are replaced }
function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  Code: Integer;
begin
  Result := '';
  ExtractTemporaryFile('Stop-PMBInventoryManager.ps1');
  Exec('powershell.exe', '-NoProfile -NonInteractive -ExecutionPolicy Bypass -File "' + ExpandConstant('{tmp}\Stop-PMBInventoryManager.ps1') + '"',
       '', SW_HIDE, ewWaitUntilTerminated, Code);
end;

function Q(S: String): String;
begin
  Result := '"' + S + '"';
end;

procedure CurStepChanged(CurStep: TSetupStep);
var
  Args, PwFile, Log, Pw: String;
  Code: Integer;
begin
  if CurStep <> ssPostInstall then Exit;
  LoadSettings;
  PwFile := '';
  Log := ExpandConstant('{app}\install_log.txt');
  Args := '-NoProfile -NonInteractive -ExecutionPolicy Bypass -File ' + Q(ExpandConstant('{app}\installers\windows-server\Install-PMBInventoryManager-Server.ps1')) +
    ' -Unattended -InstallDir ' + Q(ExpandConstant('{app}')) +
    ' -DataDir ' + Q(FolderPage.Values[0]) + ' -PmbBackups ' + Q(FolderPage.Values[1]) + ' -BackupTo ' + Q(FolderPage.Values[2]) +
    ' -ImportAt ' + Q(SchedulePage.Values[0]) + ' -Port ' + Q(SchedulePage.Values[1]) +
    ' -KeepZips ' + Q(SchedulePage.Values[2]) + ' -RunUser ' + Q(Trim(SchedulePage.Values[3])) +
    ' -LogFile ' + Q(Log);
  if not WizardIsTaskSelected('backuptask') then Args := Args + ' -NoBackupTask';
  if not WizardIsTaskSelected('tidyold') then Args := Args + ' -KeepOldFiles';
  Pw := PasswordPage.Values[0];
  if Pw = '' then Pw := GetParam('PAGEPASSWORD', '');
  if Pw <> '' then begin
    PwFile := ExpandConstant('{tmp}\pim_pw.txt');
    SaveStringToFile(PwFile, Pw, False);
    Args := Args + ' -PasswordFile ' + Q(PwFile);
  end;
  WizardForm.StatusLabel.Caption := 'Setting up Python, the password and the Task Scheduler tasks, then starting it (this can take a few minutes) ...';
  Exec('powershell.exe', Args, '', SW_HIDE, ewWaitUntilTerminated, Code);
  DeleteFile(PwFile);
  if Code = 1 then
    SuppressibleMsgBox('Setup copied the program but could not finish setting it up.' + #13#10#13#10 +
      'Open this file in Notepad and read the line that starts with STOPPED:' + #13#10 + Log, mbError, MB_OK, IDOK)
  else if Code = 3 then
    SuppressibleMsgBox('PMB Inventory Manager is installed, but its page did not answer within 90 seconds.' + #13#10#13#10 +
      'Read the last lines of start_pmb_inventory_manager.log in the data folder:' + #13#10 + FolderPage.Values[0], mbInformation, MB_OK, IDOK)
  else if Code <> 0 then
    SuppressibleMsgBox('The setup step ended with code ' + IntToStr(Code) + '. Details: ' + Log, mbError, MB_OK, IDOK);
end;
