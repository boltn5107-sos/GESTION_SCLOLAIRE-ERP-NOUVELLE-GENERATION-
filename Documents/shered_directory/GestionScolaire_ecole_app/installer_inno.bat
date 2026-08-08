@echo off
REM ============================================================
REM  installer_inno.bat
REM  Telecharge et installe Inno Setup 6 (gratuit) en silence,
REM  pour pouvoir compiler GestionScolaire.iss (raccourcis, etc.).
REM  Rien n'est installe si Inno Setup est deja present.
REM ============================================================

setlocal

set "CHEMIN_TMP=%TEMP%\innosetup-install.exe"
set "URL_GITHUB=https://github.com/jrsoftware/issrc/releases/download/is-6_7_3/innosetup-6.7.3.exe"
set "URL_PAGE=https://jrsoftware.org/download.php/is.exe"

set "SYSDIR=%SystemRoot%\System32"
if not exist "%SYSDIR%\cmd.exe" set "SYSDIR=C:\Windows\System32"

echo.
echo === Verification d'Inno Setup ===
call :detecter_iscc

if defined ISCC (
    echo Inno Setup est deja installe : %ISCC%
    echo Aucun telechargement necessaire.
    goto :fin
)

echo.
echo === Telechargement d'Inno Setup 6 ===
del "%CHEMIN_TMP%" >nul 2>nul

if exist "%SYSDIR%\curl.exe" (
    echo Methode 1/4 : curl...
    "%SYSDIR%\curl.exe" -L -s -o "%CHEMIN_TMP%" "%URL_GITHUB%"
    call :valider
    if not errorlevel 1 goto :fichier_ok
    del "%CHEMIN_TMP%" >nul 2>nul
)

if exist "%SYSDIR%\curl.exe" (
    echo Methode 2/4 : curl page officielle...
    "%SYSDIR%\curl.exe" -L -s -o "%CHEMIN_TMP%" "%URL_PAGE%"
    call :valider
    if not errorlevel 1 goto :fichier_ok
    del "%CHEMIN_TMP%" >nul 2>nul
)

if exist "%SYSDIR%\WindowsPowerShell\v1.0\powershell.exe" (
    echo Methode 3/4 : PowerShell...
    "%SYSDIR%\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -ExecutionPolicy Bypass -Command "try { Invoke-WebRequest -Uri '%URL_GITHUB%' -OutFile '%CHEMIN_TMP%' -UseBasicParsing } catch { exit 1 }"
    call :valider
    if not errorlevel 1 goto :fichier_ok
    del "%CHEMIN_TMP%" >nul 2>nul
)

if exist "%SYSDIR%\certutil.exe" (
    echo Methode 4/4 : certutil...
    "%SYSDIR%\certutil.exe" -urlcache -f -split "%URL_GITHUB%" "%CHEMIN_TMP%" >nul 2>nul
    call :valider
    if not errorlevel 1 goto :fichier_ok
    del "%CHEMIN_TMP%" >nul 2>nul
)

goto :echec_telechargement

:fichier_ok
echo Telechargement reussi.
echo.

echo === Installation silencieuse ===
"%CHEMIN_TMP%" /VERYSILENT /SUPPRESSMSGBOXES /NORESTART /SP-
del "%CHEMIN_TMP%" >nul 2>nul

echo.
echo === Verification apres installation ===
call :detecter_iscc

if defined ISCC (
    echo Inno Setup installe avec succes : %ISCC%
    echo.
    echo Vous pouvez maintenant relancer build.bat pour creer l'installeur.
) else (
    echo L'installation est terminee mais ISCC.exe n'a pas ete trouve.
    echo Compilez GestionScolaire.iss depuis Inno Setup.
)

:fin
echo.
pause
endlocal
exit /b 0

REM ------------------------------------------------------------
REM :detecter_iscc - remplit ISCC avec le chemin d'ISCC.exe s'il existe.
:detecter_iscc
set "ISCC="
if exist "%LOCALAPPDATA%\Programs\Inno Setup 7\ISCC.exe" set "ISCC=%LOCALAPPDATA%\Programs\Inno Setup 7\ISCC.exe"
if exist "%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe" set "ISCC=%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe"
if exist "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" set "ISCC=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if exist "%ProgramFiles%\Inno Setup 6\ISCC.exe" set "ISCC=%ProgramFiles%\Inno Setup 6\ISCC.exe"
if exist "%ProgramFiles(x86)%\Inno Setup 7\ISCC.exe" set "ISCC=%ProgramFiles(x86)%\Inno Setup 7\ISCC.exe"
if exist "%ProgramFiles%\Inno Setup 7\ISCC.exe" set "ISCC=%ProgramFiles%\Inno Setup 7\ISCC.exe"
exit /b 0

REM ------------------------------------------------------------
REM :valider - renvoie 0 si le fichier ressemble a un vrai installeur
REM (taille importante et pas une page HTML), sinon renvoie 1.
:valider
if not exist "%CHEMIN_TMP%" exit /b 1
for %%A in ("%CHEMIN_TMP%") do if %%~zA LSS 1000000 exit /b 1
findstr /m /i /c:"<html" "%CHEMIN_TMP%" >nul 2>nul
if not errorlevel 1 exit /b 1
exit /b 0

:echec_telechargement
echo.
echo Echec du telechargement automatique.
echo.
echo Solution manuelle :
echo   1. Ouvrez votre navigateur sur cette page :
echo      https://jrsoftware.org/isinfo.php
echo   2. Cliquez sur le bouton vert de telechargement.
echo   3. Lancez le fichier telecharge par double-clic.
echo   4. Relancez ensuite build.bat.
echo.
pause
endlocal
exit /b 1
