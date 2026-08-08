@echo off
REM ============================================================
REM  Script de compilation en .exe (a executer sous Windows)
REM ============================================================

echo Installation des dependances...
pip install -r requirements.txt

echo.
echo Generation de l'icone...
python creer_icone.py

echo.
echo Compilation en cours (cela peut prendre 1 a 2 minutes)...
pyinstaller --noconfirm --clean --onefile --windowed ^
    --name "GestionScolaire" ^
    --icon "GestionScolaire.ico" ^
    --add-data "views;views" ^
    main.py

echo.
echo Copie des coordonnees de contact a cote du .exe...
copy /Y "contact.txt" "dist\contact.txt"

echo.
echo ============================================================
echo Termine ! Le fichier .exe se trouve dans le dossier "dist"
echo ============================================================

echo.
echo Creation de l'installeur (raccourcis Bureau + Menu Demarrer)...
set "ISCC="
if exist "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" set "ISCC=C:\Program Files (x86)\Inno Setup 6\ISCC.exe"
if exist "C:\Program Files\Inno Setup 6\ISCC.exe" set "ISCC=C:\Program Files\Inno Setup 6\ISCC.exe"
if exist "%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe" set "ISCC=%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe"
if exist "%LOCALAPPDATA%\Programs\Inno Setup 7\ISCC.exe" set "ISCC=%LOCALAPPDATA%\Programs\Inno Setup 7\ISCC.exe"
if not defined ISCC goto :iscc_introuvable
"%ISCC%" GestionScolaire.iss
echo.
echo Installeur cree dans le dossier "installeur"
goto :fin

:iscc_introuvable
echo.
echo Inno Setup n'est pas installe sur ce PC.
echo Telechargez-le sur https://jrsoftware.org/isinfo.php puis compilez
echo GestionScolaire.iss manuellement.
:fin
pause
