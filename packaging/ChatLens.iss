#define MyAppName "ChatLens"
#define MyAppVersion "0.1.2"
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
OutputBaseFilename=ChatLens-Setup
SetupIconFile=ChatLens.ico
UninstallDisplayIcon={app}\ChatLens.exe
WizardStyle=modern
WizardImageFile=folio.bmp
WizardSmallImageFile=badge.bmp
WizardImageStretch=yes
AppPublisherURL=https://chatlens.danielpro.dev/
AppSupportURL=https://chatlens.danielpro.dev/#apoiar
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


[CustomMessages]
english.Welcome=Install ChatLens
portuguese.Welcome=Instalar o ChatLens
english.Intro=Find the message. Keep the context.%n%nSearch exported conversations on your PC and create PDF or Word reports.%n%nSelect Next to get started.
portuguese.Intro=Encontre a mensagem. Preserve o contexto.%n%nPesquise conversas exportadas no seu computador e crie relatórios em PDF ou Word.%n%nSeleccione Seguinte para começar.

[Code]
procedure InitializeWizard;
begin
  WizardForm.WelcomePage.Color := $F8FAF2;
  WizardForm.FinishedPage.Color := $F8FAF2;
  WizardForm.WelcomeLabel1.Caption := CustomMessage('Welcome');
  WizardForm.WelcomeLabel1.Font.Name := 'Georgia';
  WizardForm.WelcomeLabel1.Font.Color := $902E13;
  WizardForm.WelcomeLabel2.Caption := CustomMessage('Intro');
  WizardForm.WelcomeLabel2.Font.Color := $51341A;
  WizardForm.FinishedHeadingLabel.Font.Name := 'Georgia';
  WizardForm.FinishedHeadingLabel.Font.Color := $902E13;
  WizardForm.PageNameLabel.Font.Color := $902E13;
end;
