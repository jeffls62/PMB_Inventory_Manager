; PMB Inventory Manager - Setup.exe for a Windows laptop / office computer (Inno Setup 6).
; Opens a COPY of last night's database from the Google Drive "PMB Backups" folder.
; Built by .github/workflows/build-kits.yml:
;   iscc /DAppVersion=v43 /DSrc=<repo> /DOutDir=<repo>\dist installers\windows-client\PMBInventoryManager-Laptop.iss
; The wizard asks for the folder; Install-PMBInventoryManager-Client.ps1 -Unattended does the rest.
; Silent install (tests): /VERYSILENT /DRIVEBACKUPS=<folder> (empty = find it).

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
AppId={{B2D9E7A4-5C31-4E86-A0F2-7D4B1C8E3F65}
AppName=PMB Inventory Manager (laptop copy)
AppVersion={#AppVersion}
AppVerName=PMB Inventory Manager {#AppVersion} (laptop copy)
AppPublisher=PMB Inventory Manager
DefaultDirName={localappdata}\PMBInventoryManager\app
DisableDirPage=yes
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
OutputDir={#OutDir}
OutputBaseFilename=PMBInventoryManager-{#AppVersion}-Laptop-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
CloseApplications=no
SetupLogging=yes
UninstallDisplayName=PMB Inventory Manager (laptop copy)
SetupIconFile={#Src}\assets\keg.ico
UninstallDisplayIcon={app}\assets\keg.ico

[Messages]
WelcomeLabel2=This installs or updates PMB Inventory Manager {#AppVersion} on this computer.%n%nIt opens a COPY of last night's data from Google Drive, for reports and month-end downloads. Changes made here stay on this computer: make real changes on PMB-PC.

[Files]
Source: "{#Src}\beer_manager.py"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#Src}\assets\keg.ico"; DestDir: "{app}\assets"; Flags: ignoreversion
Source: "{#Src}\CHANGELOG.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#Src}\windows\start_laptop_copy.bat"; DestDir: "{app}\windows"; Flags: ignoreversion
Source: "{#Src}\docs\PMB_Inventory_Manager_Guide.pdf"; DestDir: "{app}\docs"; Flags: ignoreversion skipifsourcedoesntexist
Source: "{#Src}\installers\windows-client\Install-PMBInventoryManager-Client.ps1"; DestDir: "{app}\installers\windows-client"; Flags: ignoreversion

[Icons]
Name: "{userdesktop}\PMB Inventory Manager (copy)"; Filename: "{app}\windows\start_laptop_copy.bat"; WorkingDir: "{localappdata}\PMBInventoryManager"; IconFilename: "{app}\assets\keg.ico"; Comment: "A copy of last night's data from Google Drive"
Name: "{userprograms}\PMB Inventory Manager (copy)"; Filename: "{app}\windows\start_laptop_copy.bat"; WorkingDir: "{localappdata}\PMBInventoryManager"; IconFilename: "{app}\assets\keg.ico"; Comment: "A copy of last night's data from Google Drive"
Name: "{userprograms}\PMB Inventory Manager guide"; Filename: "{app}\docs\PMB_Inventory_Manager_Guide.pdf"; Check: FileExists(ExpandConstant('{app}\docs\PMB_Inventory_Manager_Guide.pdf'))

[Run]
Filename: "{app}\windows\start_laptop_copy.bat"; WorkingDir: "{localappdata}\PMBInventoryManager"; Description: "Open PMB Inventory Manager (copy) now"; Flags: postinstall shellexec nowait skipifsilent

[InstallDelete]
; the shortcuts from before v1.0.2, when it was called Keg Inventory Manager
Type: files; Name: "{userdesktop}\Keg Inventory Manager (copy).lnk"
Type: files; Name: "{userprograms}\Keg Inventory Manager (copy).lnk"
Type: files; Name: "{userprograms}\Keg Inventory Manager guide.lnk"

[UninstallDelete]
Type: files; Name: "{localappdata}\PMBInventoryManager\client_settings.cmd"
Type: files; Name: "{localappdata}\PMBInventoryManager\laptop_copy.sqlite3"
Type: files; Name: "{localappdata}\PMBInventoryManager\install_log.txt"
Type: dirifempty; Name: "{app}"
Type: dirifempty; Name: "{localappdata}\PMBInventoryManager"

[Code]
var
  DrivePage: TInputDirWizardPage;

function SavedDrive: String;
var
  Lines: TArrayOfString;
  I: Integer;
  L, Prefix, F: String;
begin
  Result := '';
  Prefix := 'set "DRIVE_BACKUPS=';
  F := ExpandConstant('{localappdata}\PMBInventoryManager\client_settings.cmd');
  if not FileExists(F) then F := ExpandConstant('{localappdata}\KegInventoryManager\client_settings.cmd');   { before v1.0.2 }
  if LoadStringsFromFile(F, Lines) then
    for I := 0 to GetArrayLength(Lines) - 1 do begin
      L := Trim(Lines[I]);
      if (Pos(Uppercase(Prefix), Uppercase(L)) = 1) and (Length(L) > Length(Prefix)) then
        Result := Copy(L, Length(Prefix) + 1, Length(L) - Length(Prefix) - 1);
    end;
end;

procedure InitializeWizard;
begin
  DrivePage := CreateInputDirPage(wpWelcome, 'Google Drive "PMB Backups" folder',
    'Where Google Drive for desktop shows the PMB Backups folder on this computer.',
    'Leave it empty and Setup finds it (for example G:\Other computers\PMB-PC\PMB Backups or G:\My Drive\PMB Backups).' + #13#10 +
    'Google Drive for desktop must be installed and signed in first.', False, '');
  DrivePage.Add('PMB Backups folder (optional):');
  DrivePage.Values[0] := ExpandConstant('{param:DRIVEBACKUPS|' + SavedDrive + '}');
end;

function Q(S: String): String;
begin
  Result := '"' + S + '"';
end;

procedure CurStepChanged(CurStep: TSetupStep);
var
  Args, Log: String;
  Code: Integer;
begin
  if CurStep <> ssPostInstall then Exit;
  ForceDirectories(ExpandConstant('{localappdata}\PMBInventoryManager'));
  Log := ExpandConstant('{localappdata}\PMBInventoryManager\install_log.txt');
  Args := '-NoProfile -NonInteractive -ExecutionPolicy Bypass -File ' + Q(ExpandConstant('{app}\installers\windows-client\Install-PMBInventoryManager-Client.ps1')) +
    ' -Unattended -NoShortcuts -LogFile ' + Q(Log);
  if Trim(DrivePage.Values[0]) <> '' then Args := Args + ' -DriveBackups ' + Q(Trim(DrivePage.Values[0]));
  WizardForm.StatusLabel.Caption := 'Setting up Python and finding the Google Drive folder (this can take a few minutes) ...';
  Exec('powershell.exe', Args, '', SW_HIDE, ewWaitUntilTerminated, Code);
  if Code <> 0 then
    SuppressibleMsgBox('Setup copied the program but could not finish setting it up.' + #13#10#13#10 +
      'Open this file in Notepad and read the line that starts with STOPPED:' + #13#10 + Log, mbError, MB_OK, IDOK);
end;
