@echo off
setlocal
title Advanced Reboot by McBennet
color a

:: --- Self-elevate to Administrator ---
net session >nul 2>&1 || (
    powershell -Command "Start-Process '%~f0' -Verb RunAs"
    exit /b
)

:menu
cls
echo Advanced Reboot (CLI)
echo Created by Kevin McBennet
echo https://github.com/mcbennet-coder
echo.
echo 1. Reboot into UEFI firmware settings
echo 2. Reboot into boot menu (Advanced Startup / "Use a device")
echo 3. Reboot into Safe Mode with Command Prompt (CLI)
echo 4. Restore normal boot mode (remove Safe Mode flag)
echo 5. Normal reboot
echo 0. Exit
echo.
set /p choice=Select an option [0-5]: 

if "%choice%"=="1" goto uefi
if "%choice%"=="2" goto bootmenu
if "%choice%"=="3" goto cli
if "%choice%"=="4" goto restore
if "%choice%"=="5" goto normal
if "%choice%"=="0" exit /b 0
echo.
echo Invalid choice. Try again.
timeout /t 2 >nul
goto menu

:uefi
echo.
echo Rebooting into UEFI firmware settings in 5 seconds...
shutdown /r /fw /t 5
if %errorlevel% neq 0 (
    echo [ERROR] Failed. The system may not be booted in UEFI mode.
    pause
    goto menu
)
exit /b 0

:bootmenu
echo.
echo Rebooting into the Advanced Startup menu in 5 seconds...
echo Choose "Use a device" to select a boot device.
shutdown /r /o /t 5
exit /b 0

:cli
echo.
echo Configuring Safe Mode with Command Prompt for the next boot...
bcdedit /set {current} safeboot minimal >nul
bcdedit /set {current} safebootalternateshell yes >nul
echo Rebooting in 5 seconds...
echo NOTE: Run this script again and choose option 4 to return to normal boot.
shutdown /r /t 5
exit /b 0

:restore
echo.
bcdedit /deletevalue {current} safeboot >nul 2>&1
bcdedit /deletevalue {current} safebootalternateshell >nul 2>&1
echo Normal boot mode restored.
pause
goto menu

:normal
echo.
echo Rebooting in 5 seconds...
shutdown /r /t 5
exit /b 0