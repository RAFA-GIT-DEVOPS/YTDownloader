; Inno Setup script for YTDownloader.
; Build the app first (build.bat) so dist\YTDownloader\ exists, then
; open this file in Inno Setup Compiler and click Build (or run iscc installer.iss).

#define AppName "YTDownloader"
#define AppVersion "1.0.0"
#define AppPublisher "rafhl"
#define AppExeName "YTDownloader.exe"

[Setup]
AppId={{B7E4F2A1-9C3D-4E6B-8A12-YTDOWNLOADER01}}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher={#AppPublisher}
DefaultDirName={autopf}\{#AppName}
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
OutputBaseFilename=YTDownloader-Setup-{#AppVersion}
OutputDir=installer_output
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64compatible
PrivilegesRequired=lowest
SetupIconFile=assets\icon.ico

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional icons:"

[Files]
; Bundles the entire PyInstaller output folder.
Source: "dist\YTDownloader\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\{#AppName}"; Filename: "{app}\{#AppExeName}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#AppExeName}"; Description: "Launch {#AppName}"; Flags: nowait postinstall skipifsilent
