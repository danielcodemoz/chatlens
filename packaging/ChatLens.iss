#define MyAppName "ChatLens"
#define MyAppVersion "0.1.0"
#define MyAppPublisher "DanielPro"
[Setup]
AppId={{BCC537C8-1F1C-4E86-B383-C27FBB906209}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={localappdata}\Programs\ChatLens
DefaultGroupName=ChatLens
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\dist\installer
OutputBaseFilename=ChatLens-0.1.0-preview-win-x64-setup
SetupIconFile=ChatLens.ico
UninstallDisplayIcon={app}\ChatLens.exe
WizardStyle=modern
Compression=lzma2/fast
SolidCompression=yes
CloseApplications=yes
RestartApplications=no
DisableWelcomePage=no

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "portuguese"; MessagesFile: "compiler:Languages\Portuguese.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "..\dist\ChatLens\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\ChatLens"; Filename: "{app}\ChatLens.exe"
Name: "{userdesktop}\ChatLens"; Filename: "{app}\ChatLens.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\ChatLens.exe"; Description: "{cm:LaunchProgram,ChatLens}"; Flags: nowait postinstall skipifsilent

; No removal of local app data or credentials on uninstall. The user retains
; imported archives, reports and vault entries until deliberately removing them.
