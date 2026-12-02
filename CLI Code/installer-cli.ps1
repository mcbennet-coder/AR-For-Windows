<#
.SYNOPSIS
    Advanced Reboot CLI Installer
.DESCRIPTION
    Installs ar-cli.bat to C:\ProgramData\AdvancedReboot and adds it to the system PATH.
#>

# --- Admin check & UAC Relaunch ---
if (!([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Write-Host "Requesting Administrator privileges..." -ForegroundColor Yellow
    Start-Process powershell.exe -Verb RunAs -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File `"$PSCommandPath`""
    Exit
}

$ErrorActionPreference = "Stop"
$InstallDir = "C:\ProgramData\AdvancedReboot"
$BatPath = Join-Path $InstallDir "ar-cli.bat"

# --- Menu ---
function Show-Menu {
    Clear-Host
    Write-Host "Advanced Reboot CLI - Installer" -ForegroundColor Cyan
    Write-Host "Created by Kevin McBennet" -ForegroundColor Cyan
    Write-Host "https://github.com/mcbennet-coder" -ForegroundColor Cyan
    Write-Host "1. Install"
    Write-Host "2. Uninstall"
    Write-Host "3. Exit"
}

function Install-CLI {
    Write-Host "`n[*] Creating directory: $InstallDir" -ForegroundColor Yellow
    if (!(Test-Path -Path $InstallDir)) {
        New-Item -ItemType Directory -Path $InstallDir | Out-Null
    }

    Write-Host "[*] Writing ar-cli.bat..." -ForegroundColor Yellow
    $BatContent = @'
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
'@
    
    # Write file with ASCII encoding to avoid cmd issues
    [System.IO.File]::WriteAllText($BatPath, $BatContent, [System.Text.Encoding]::ASCII)

    Write-Host "[*] Adding to System PATH..." -ForegroundColor Yellow
    $CurrentPath = [Environment]::GetEnvironmentVariable("Path", "Machine")
    $PathParts = $CurrentPath -split ';' | Where-Object { $_ -ne '' }
    
    if ($PathParts -notcontains $InstallDir) {
        $NewPath = "$CurrentPath;$InstallDir"
        [Environment]::SetEnvironmentVariable("Path", $NewPath, "Machine")
        Write-Host "[+] Added $InstallDir to PATH." -ForegroundColor Green
    } else {
        Write-Host "[!] $InstallDir is already in PATH." -ForegroundColor DarkYellow
    }

    Write-Host "`n[SUCCESS] Installed!" -ForegroundColor Green
    Write-Host "Open a NEW command prompt as Administrator and type: " -NoNewline
    Write-Host "ar-cli.bat" -ForegroundColor Cyan
}

function Uninstall-CLI {
    Write-Host "`n[*] Removing from System PATH..." -ForegroundColor Yellow
    $CurrentPath = [Environment]::GetEnvironmentVariable("Path", "Machine")
    $PathParts = $CurrentPath -split ';' | Where-Object { $_ -ne '' -and $_ -ne $InstallDir }
    
    if ($PathParts.Count -ne ($CurrentPath -split ';').Count) {
        $NewPath = $PathParts -join ';'
        [Environment]::SetEnvironmentVariable("Path", $NewPath, "Machine")
        Write-Host "[+] Removed from PATH." -ForegroundColor Green
    } else {
        Write-Host "[!] Not found in PATH." -ForegroundColor DarkYellow
    }

    if (Test-Path -Path $BatPath) {
        Write-Host "[*] Deleting $BatPath..." -ForegroundColor Yellow
        Remove-Item -Path $BatPath -Force
        Write-Host "[+] File deleted." -ForegroundColor Green
    }

    if ((Test-Path -Path $InstallDir) -and !(Get-ChildItem -Path $InstallDir)) {
        Remove-Item -Path $InstallDir -Force
        Write-Host "[+] Empty directory removed." -ForegroundColor Green
    }

    Write-Host "`n[SUCCESS] Uninstalled!" -ForegroundColor Green
}

# --- Main Loop ---
while ($true) {
    Show-Menu
    $choice = Read-Host "`nSelect an option [1-3]"
    
    switch ($choice) {
        '1' { Install-CLI; break }
        '2' { Uninstall-CLI; break }
        '3' { Exit }
        default {
            Write-Host "`nInvalid choice. Please try again." -ForegroundColor Red
            Start-Sleep -Seconds 1
        }
    }
    
    if ($choice -eq '1' -or $choice -eq '2') {
        Write-Host "`nPress any key to return to menu..."
        $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
    }
}