@echo off
setlocal
cd /d "%~dp0"

set "GIT_EXE=C:\Program Files\Git\cmd\git.exe"
if not exist "%GIT_EXE%" (
  set "GIT_EXE=git"
)

echo Steel Vault GitHub Upload
echo =========================
echo.

"%GIT_EXE%" --version
if errorlevel 1 (
  echo Git wurde nicht gefunden.
  pause
  exit /b 1
)

if not exist ".git" (
  "%GIT_EXE%" init
)

"%GIT_EXE%" config --global --add safe.directory "%CD:\=/%"
"%GIT_EXE%" config user.name "Finn"
"%GIT_EXE%" config user.email "finn@example.local"

"%GIT_EXE%" remote remove origin >nul 2>nul
"%GIT_EXE%" remote add origin https://github.com/xFettFingerFinnx/steel-vault.git

echo.
echo Dateien werden vorbereitet...
"%GIT_EXE%" add .
if errorlevel 1 (
  echo Dateien konnten nicht vorbereitet werden.
  pause
  exit /b 1
)

"%GIT_EXE%" commit -m "Initial Steel Vault upload"
if errorlevel 1 (
  echo Commit wurde uebersprungen oder ist fehlgeschlagen. Wenn alles schon committed ist, ist das okay.
)

"%GIT_EXE%" branch -M main

echo.
echo Upload zu GitHub...
"%GIT_EXE%" push -u origin main
if errorlevel 1 (
  echo Upload fehlgeschlagen. Melde dich ggf. bei GitHub an und starte diese Datei nochmal.
  pause
  exit /b 1
)

echo.
echo Fertig. Steel Vault ist auf GitHub.
pause
