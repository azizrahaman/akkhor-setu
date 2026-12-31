; Inno Setup 6 script (free: https://jrsoftware.org/isdl.php)  -  built by make_release.bat
; Wraps the single-file exe, so the portable file and the installer are the same program.
[Setup]
AppName=AkkhorSetu (Bijoy-Unicode Converter)
AppVersion=1.1.0
AppPublisher=AkkhorSetu
DefaultDirName={autopf}\AkkhorSetu
DefaultGroupName=AkkhorSetu
UninstallDisplayIcon={app}\AkkhorSetu.exe
OutputDir=Output
OutputBaseFilename=AkkhorSetu_Setup
Compression=lzma2
SolidCompression=yes
; 64-bit Windows 7 SP1 / 10 / 11
MinVersion=6.1sp1
ArchitecturesAllowed=x64
ArchitecturesInstallIn64BitMode=x64
; no administrator rights needed (installs for the current user); the user may choose "all users"
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
DisableProgramGroupPage=yes
[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; Flags: unchecked
[Files]
Source: "dist\AkkhorSetu.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "user_words.txt"; DestDir: "{app}"; Flags: onlyifdoesntexist uninsneveruninstall
Source: "bijoy_tool\about.json"; DestDir: "{app}"; Flags: onlyifdoesntexist uninsneveruninstall
[Icons]
Name: "{group}\AkkhorSetu"; Filename: "{app}\AkkhorSetu.exe"
Name: "{autodesktop}\AkkhorSetu"; Filename: "{app}\AkkhorSetu.exe"; Tasks: desktopicon
[Run]
Filename: "{app}\AkkhorSetu.exe"; Description: "Open AkkhorSetu"; Flags: nowait postinstall skipifsilent
