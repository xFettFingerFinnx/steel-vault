@echo off
setlocal
cd /d "%~dp0"
set "STEEL_VAULT_BASE_DIR=%~dp0"
set "STEEL_VAULT_EXE=%~dp0dist\SteelVault\SteelVault.exe"
set "CODEX_PYTHONW=%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\pythonw.exe"
set "SOURCE_NEWER="

if exist "%STEEL_VAULT_EXE%" (
  powershell -NoProfile -ExecutionPolicy Bypass -Command "$exe = Get-Item -LiteralPath $env:STEEL_VAULT_EXE; $root = Join-Path $env:STEEL_VAULT_BASE_DIR 'steel_vault'; $newer = Get-ChildItem -LiteralPath $root -Recurse -Filter *.py | Where-Object { $_.LastWriteTime -gt $exe.LastWriteTime } | Select-Object -First 1; if ($newer) { exit 1 } else { exit 0 }"
  if errorlevel 1 set "SOURCE_NEWER=1"
)

if exist "%STEEL_VAULT_EXE%" if not defined SOURCE_NEWER (
  start "" "%STEEL_VAULT_EXE%"
  exit /b
)

where py >nul 2>nul
if not errorlevel 1 (
  for /f "usebackq delims=" %%P in (`py -3 -c "import pathlib, sys; print(pathlib.Path(sys.executable).with_name('pythonw.exe'))"`) do set "PYTHONW=%%P"
  if exist "%PYTHONW%" (
    start "" "%PYTHONW%" "%~dp0Steel Vault.pyw"
    exit /b
  )
)
if exist "%CODEX_PYTHONW%" (
  start "" "%CODEX_PYTHONW%" "%~dp0Steel Vault.pyw"
  exit /b
)
if exist "%STEEL_VAULT_EXE%" (
  start "" "%STEEL_VAULT_EXE%"
  exit /b
)
echo Steel Vault konnte nicht gestartet werden.
echo Bitte Python installieren oder die EXE neu bauen.
pause
