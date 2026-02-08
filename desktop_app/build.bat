@echo off
REM ============================================
REM Build Script for Translate Immediately
REM ============================================
REM Creates standalone executable for Windows
REM
REM Usage:
REM   build.bat            - Build only
REM   build.bat --install  - Build and create installer
REM ============================================

setlocal enabledelayedexpansion

set APP_NAME=TranslateImmediately
set VERSION=1.0.0
set SCRIPT_DIR=%~dp0
set BUILD_DIR=%SCRIPT_DIR%build
set DIST_DIR=%SCRIPT_DIR%dist

echo ========================================
echo   Building %APP_NAME% v%VERSION%
echo ========================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found in PATH
    exit /b 1
)

REM Check/create virtual environment
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing dependencies...
pip install --upgrade pip
pip install -r requirements.txt
pip install --upgrade pyinstaller

REM Clean previous builds
echo Cleaning previous builds...
if exist "%BUILD_DIR%" rmdir /s /q "%BUILD_DIR%"
if exist "%DIST_DIR%" rmdir /s /q "%DIST_DIR%"

REM Create assets directory
if not exist "assets" mkdir assets

REM Create placeholder icon if not exists
if not exist "assets\icon.ico" (
    echo Creating placeholder icon...
    python -c "from PyQt6.QtWidgets import QApplication; from PyQt6.QtGui import QPixmap, QPainter, QColor, QFont; from PyQt6.QtCore import Qt; import sys; app = QApplication(sys.argv); p = QPixmap(256, 256); p.fill(QColor(76, 175, 80)); painter = QPainter(p); painter.setPen(Qt.GlobalColor.white); f = QFont('Arial', 100, QFont.Weight.Bold); painter.setFont(f); painter.drawText(p.rect(), Qt.AlignmentFlag.AlignCenter, 'T'); painter.end(); p.save('assets/icon.png'); print('Icon created!')"
    
    REM Convert PNG to ICO (requires additional tool or just use PNG)
    copy assets\icon.png assets\icon.ico >nul 2>&1
)

REM Build with PyInstaller
echo Building with PyInstaller...
pyinstaller --clean translate_immediately.spec

REM Check if build succeeded
if not exist "%DIST_DIR%\%APP_NAME%" (
    echo Build failed!
    exit /b 1
)

echo.
echo Build successful!
echo Output: %DIST_DIR%\%APP_NAME%\

REM Calculate size
for /f "tokens=3" %%a in ('dir /s "%DIST_DIR%\%APP_NAME%" ^| findstr "File(s)"') do set SIZE=%%a
echo Size: %SIZE% bytes

REM Create installer option (requires Inno Setup)
if "%1"=="--install" (
    echo.
    echo Checking for Inno Setup...
    
    where iscc >nul 2>&1
    if errorlevel 1 (
        echo WARNING: Inno Setup not found.
        echo Download from: https://jrsoftware.org/isinfo.php
        echo.
        echo Creating portable ZIP instead...
        
        cd "%DIST_DIR%"
        powershell -command "Compress-Archive -Path '%APP_NAME%' -DestinationPath '%APP_NAME%_%VERSION%_portable.zip' -Force"
        echo Created: %DIST_DIR%\%APP_NAME%_%VERSION%_portable.zip
    ) else (
        echo Creating installer with Inno Setup...
        iscc /O"%DIST_DIR%" "%SCRIPT_DIR%installer.iss"
        echo Created: %DIST_DIR%\%APP_NAME%_Setup_%VERSION%.exe
    )
)

echo.
echo Done!
pause
