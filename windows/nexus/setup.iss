; Run build.py to provide Version and Preview and collect the Qt runtime.
#define Name "Twin Browser NEXUS Preview"
#define Exe "TwinNexus.exe"
#define Payload "..\..\dist\nexus-preview\TwinNexus"

[Setup]
AppId={{992C5E96-E1CB-47DF-9940-32D22186E855}
AppName={#Name}
AppVersion={#Version} Preview {#Preview}
AppVerName=Twin Browser NEXUS {#Version} Preview {#Preview}
AppPublisher=TwinBrowser
VersionInfoVersion={#Version}.{#Preview}
VersionInfoProductVersion={#Version}.{#Preview}
VersionInfoDescription=Twin Browser NEXUS {#Version} Preview {#Preview} Setup
VersionInfoProductName=Twin Browser NEXUS Preview
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
PrivilegesRequired=lowest
DefaultDirName={localappdata}\Programs\TwinBrowserNexusPreview
DefaultGroupName={#Name}
DisableDirPage=no
AllowNoIcons=yes
UninstallDisplayIcon={app}\{#Exe}
SetupIconFile=..\..\build\nexus-preview\nexus.ico
WizardStyle=modern
Compression=lzma2/fast
SolidCompression=yes
OutputDir=..\..\installer_dist
OutputBaseFilename=TwinBrowser_NEXUS_v{#Version}_Preview{#Preview}_Setup_x64
SetupMutex=TwinNexusPreviewInstaller

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "{#Payload}\{#Exe}"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#Payload}\_internal\*"; DestDir: "{app}\_internal"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\{#Name}"; Filename: "{app}\{#Exe}"; WorkingDir: "{app}"
Name: "{autodesktop}\{#Name}"; Filename: "{app}\{#Exe}"; WorkingDir: "{app}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#Exe}"; WorkingDir: "{app}"; Description: "Launch {#Name}"; Flags: nowait postinstall skipifsilent
