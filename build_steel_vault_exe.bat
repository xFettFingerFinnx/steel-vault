@echo off
setlocal
cd /d "%~dp0"

echo Steel Vault EXE-Build
echo =====================
echo.

set "PYTHON_EXE=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
if not exist "%PYTHON_EXE%" (
  where py >nul 2>nul
  if errorlevel 1 (
    echo Python wurde nicht gefunden.
    echo Erwarteter Pfad:
    echo %PYTHON_EXE%
    pause
    exit /b 1
  )
  set "PYTHON_EXE=py -3.12"
)

call %PYTHON_EXE% --version
if errorlevel 1 (
  echo Python 3.12 wurde nicht gefunden.
  pause
  exit /b 1
)

echo.
echo Installiere/aktualisiere PyInstaller...
call %PYTHON_EXE% -m pip install --upgrade pyinstaller
if errorlevel 1 (
  echo PyInstaller konnte nicht installiert werden.
  pause
  exit /b 1
)

if exist "dist\SteelVault" (
  set "BACKUP=dist\SteelVault_old_%DATE:~-4%%DATE:~3,2%%DATE:~0,2%_%TIME:~0,2%%TIME:~3,2%%TIME:~6,2%"
  set "BACKUP=%BACKUP: =0%"
  echo.
  echo Sichere alte EXE-Version nach %BACKUP% ...
  move "dist\SteelVault" "%BACKUP%" >nul
)

echo.
echo Baue neue SteelVault.exe...
call %PYTHON_EXE% -m PyInstaller SteelVault.spec --noconfirm
if errorlevel 1 (
  echo Build fehlgeschlagen.
  pause
  exit /b 1
)

echo.
echo Verbinde gemeinsame Spielordner...
if exist "dist\SteelVault\assets" rmdir /s /q "dist\SteelVault\assets"
if exist "dist\SteelVault\data" rmdir /s /q "dist\SteelVault\data"
if exist "dist\SteelVault\saves" rmdir /s /q "dist\SteelVault\saves"
mklink /J "dist\SteelVault\assets" "%CD%\assets" >nul
mklink /J "dist\SteelVault\data" "%CD%\data" >nul
mklink /J "dist\SteelVault\saves" "%CD%\saves" >nul

if exist "dist\SteelVault\_internal" (
  if exist "dist\SteelVault\_internal\assets" rmdir /s /q "dist\SteelVault\_internal\assets"
  if exist "dist\SteelVault\_internal\data" rmdir /s /q "dist\SteelVault\_internal\data"
  mklink /J "dist\SteelVault\_internal\assets" "%CD%\assets" >nul
  mklink /J "dist\SteelVault\_internal\data" "%CD%\data" >nul
)

echo.
echo Fertig.
echo Neue EXE:
echo %CD%\dist\SteelVault\SteelVault.exe
echo.
pause
