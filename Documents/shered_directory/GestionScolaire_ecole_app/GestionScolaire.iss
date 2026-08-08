; ============================================================
;  GestionScolaire.iss
;  Installeur Inno Setup pour le logiciel de gestion scolaire.
;
;  Prérequis :
;    1) Compiler le .exe avec build.bat (crée dist\GestionScolaire.exe
;       et l'icône GestionScolaire.ico).
;    2) Avoir Inno Setup 6 (gratuit) : https://jrsoftware.org/isinfo.php
;    3) Compiler ce fichier : clic droit -> « Compile ».
;  Résultat : installeur\GestionScolaire_Setup.exe
; ============================================================

[Setup]
AppName=Gestion Scolaire
AppVersion=1.0.0
AppPublisher=Fournisseur
AppComments=Logiciel de gestion scolaire (100%% hors ligne)
DefaultDirName={autopf}\GestionScolaire
DefaultGroupName=Gestion Scolaire
AllowNoIcons=yes
OutputDir=installeur
OutputBaseFilename=GestionScolaire_Setup
SetupIconFile=GestionScolaire.ico
UninstallDisplayIcon={app}\GestionScolaire.exe
Compression=lzma2
SolidCompression=yes
PrivilegesRequired=admin
PrivilegesRequiredOverridesAllowed=dialog
WizardStyle=modern
DisableProgramGroupPage=yes

[Languages]
Name: "french"; MessagesFile: "compiler:Languages\French.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

; L'application crée son fichier ecole.db à côté du programme :
; on donne aux utilisateurs le droit d'écrire dans le dossier installé.
[Dirs]
Name: "{app}"; Permissions: users-modify

[Files]
Source: "dist\GestionScolaire.exe"; DestDir: "{app}"; Flags: ignoreversion
; Coordonnées du fournisseur : modifiables sans recompiler le programme
Source: "dist\contact.txt"; DestDir: "{app}"; Flags: ignoreversion

[Tasks]
Name: "desktopicon"; Description: "Créer un raccourci sur le Bureau"; GroupDescription: "Raccourcis :"; Flags: checkedonce

[Icons]
Name: "{group}\Gestion Scolaire"; Filename: "{app}\GestionScolaire.exe"
Name: "{autodesktop}\Gestion Scolaire"; Filename: "{app}\GestionScolaire.exe"; Tasks: desktopicon
Name: "{group}\Désinstaller Gestion Scolaire"; Filename: "{uninstallexe}"

[Run]
Filename: "{app}\GestionScolaire.exe"; Description: "Lancer Gestion Scolaire"; Flags: nowait postinstall skipifsilent
