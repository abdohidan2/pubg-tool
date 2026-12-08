; ================================================================
; سكربت التسطيب الرسمي (Inno Setup) — الإصدار v2.9.2
; للمُلك: عبد الرقيب حيدان — قناة ابداع تكنولوجي — TechWavehard
; المثبِّت المستقل السابق أُزيل نهائيًا — هذا هو ملف التسطيب الوحيد.
;         حمّل Inno Setup من https://jrsoftware.org/isdl.php
;         ضع الملفات في مجلد dist (انظر BUILD_GUIDE.md) ثم شغّل iscc pubtool.iss
; ================================================================

#define MyAppName "PUBG Tool"
#define MyAppVersion "2.9.2"
#define MyAppPublisher "TechWavehard - Abdul Raqeeb Haidan"
#define MyAppURL "https://www.youtube.com/@TechWavehard"
#define MyAppExeName "PUBTool.exe"

[Setup]
AppId={{F4192C54-C88E-4CEB-9A19-81F1B46C6C3E}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL=https://wa.me/967774871675
AppUpdatesURL={#MyAppURL}
; أيقونة التسطيب — بدّل pubtool.ico بأيقونتك (انظر BUILD_GUIDE.md)
SetupIconFile=pubtool.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
DefaultDirName={autopf}\PUBTOOL
DefaultGroupName=PUBG Tool
; يثبّت للمستخدم الحالي فقط — لا يحتاج صلاحيات المدير
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=commandline
OutputBaseFilename=PUBTool_Setup_Inno
OutputDir=installer_output
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible

[Languages]
Name: "arabic"; MessagesFile: "compiler:Languages\Arabic.isl"

[Tasks]
Name: "desktopicon"; Description: "إنشاء اختصار على سطح المكتب"; GroupDescription: "اختصارات:"

[Files]
Source: "dist\PUBTool.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "dist\pubtool.ico"; DestDir: "{app}"; Flags: ignoreversion
Source: "dist\README.txt"; DestDir: "{app}"; Flags: ignoreversion
Source: "dist\platform-tools\adb.exe"; DestDir: "{app}\platform-tools"; Flags: ignoreversion
Source: "dist\platform-tools\AdbWinApi.dll"; DestDir: "{app}\platform-tools"; Flags: ignoreversion
Source: "dist\platform-tools\AdbWinUsbApi.dll"; DestDir: "{app}\platform-tools"; Flags: ignoreversion

[Icons]
Name: "{group}\PUBG Tool"; Filename: "{app}\{#MyAppExeName}"
Name: "{group}\إزالة تثبيت PUBG Tool"; Filename: "{uninstallexe}"
Name: "{userdesktop}\PUBG Tool"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "تشغيل {#MyAppName}"; Flags: nowait postinstall skipifsilent

[Messages]
WelcomeLabel2=هذه الأداة ستثبّت PUBG Tool v2.9.2 — أداة إدارة ببجي (APK/OBB/DATA عبر ADB) تدعم أندرويد 5 حتى 16.%n%nمن إنتاج قناة ابداع تكنولوجي — TechWavehard.

; إنهاء أي نسخة عالقة من البرنامج قبل التسطيب وأثناء الإزالة —
; يمنع فشل استبدال الملفات (رسائل منع/صلاحيات) عند إعادة التثبيت
[Code]
procedure KillPUBTool;
var
  R: Integer;
begin
  Exec(ExpandConstant('{sys}\taskkill.exe'), '/f /im PUBTool.exe', '', SW_HIDE, ewWaitUntilTerminated, R);
end;

function InitializeSetup(): Boolean;
begin
  KillPUBTool;
  Result := True;
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
begin
  if CurUninstallStep = usUninstall then
    KillPUBTool;
end;
