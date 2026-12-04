; VersaPyx Studio Lightweight Desktop Software & Shortcut Setup (Inno Setup 6)
[Setup]
AppId={{9A7B3E1D-6C2A-4D8E-9C11-VERSAPYX2026}
AppName=VersaPyx Studio
AppVersion=2.0.0
AppPublisher=VersaPyx Studio
DefaultDirName={autopf}\VersaPyx Studio
DefaultGroupName=VersaPyx Studio
OutputDir=..\outputs\installer
OutputBaseFilename=VersaPyxStudio-LauncherSetup
SetupIconFile=..\assets\brand\versapyx.ico
UninstallDisplayIcon={app}\VersaPyxStudio.exe
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest

[Tasks]
Name: "desktopicon"; Description: "Create a Desktop shortcut"; GroupDescription: "Additional icons:"; Flags: unchecked

[Files]
Source: "..\VersaPyxStudio.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\assets\brand\versapyx.ico"; DestDir: "{app}\assets\brand"; Flags: ignoreversion
Source: "..\.mcp.json"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\VersaPyx Studio"; Filename: "{app}\VersaPyxStudio.exe"; WorkingDir: "c:\Users\aryan\Downloads\Video Editing"; IconFilename: "{app}\assets\brand\versapyx.ico"
Name: "{group}\Uninstall VersaPyx Studio"; Filename: "{uninstallexe}"
Name: "{autodesktop}\VersaPyx Studio"; Filename: "{app}\VersaPyxStudio.exe"; WorkingDir: "c:\Users\aryan\Downloads\Video Editing"; IconFilename: "{app}\assets\brand\versapyx.ico"; Tasks: desktopicon
