@echo off
cd /d "%~dp0"

set "UV=%~dp0.uv\uv.exe"
if not exist "%UV%" (
    set "UV_INSTALL_DIR=%~dp0.uv"
    set "UV_NO_MODIFY_PATH=1"
    powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"   
)

set "UV_CACHE_DIR=%~dp0.uv\cache"
set "UV_PYTHON_INSTALL_DIR=%~dp0.uv\python"
"%UV%" run ciraim
if %errorlevel% neq 0 pause
