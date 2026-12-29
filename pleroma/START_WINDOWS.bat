@echo off
cd /d "%~dp0"
wsl.exe -d Ubuntu --cd "%CD%" -- bash START_LINUX_MAC.sh
if errorlevel 1 (
 echo Ubuntu on WSL2 is required. Install with wsl --install -d Ubuntu
 pause
)
