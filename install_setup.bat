@echo off
color 1F
TITLE Background Check Automation - Installer
cls

echo.
echo  *********************************************************************************
echo  *                                                                               *
echo  *                   AUTOMATED BACKGROUND CHECK AGENT                            *
echo  *                       INSTALLATION WIZARD                                     *
echo  *                     Version 1.0 (Final Release)                               *
echo  *                                                                               *
echo  *********************************************************************************
echo.

echo  [INFO] Checking for Python (The engine)...
python --version >nul 2>&1
IF %ERRORLEVEL% NEQ 0 (
    color 4F
    echo.
    echo  [ERROR] Python is NOT installed!
    echo.
    echo  [ACTION] I am opening the download page for you...
    echo  [IMPORTANT] Please install it and make sure to check:
    echo              "Add Python.exe to PATH"
    echo.
    timeout /t 3 >nul
    start https://www.python.org/ftp/python/3.12.1/python-3.12.1-amd64.exe
    echo  Once you have installed Python, please run this file again.
    echo.
    pause
    exit /b
)

echo  [OK] Python is installed.
echo.
echo  =================================================================================
echo      STEP 1: Installing Robot Brains (Libraries)...
echo  =================================================================================
echo.

pip install --upgrade pip
pip install pandas playwright openpyxl

echo.
echo  =================================================================================
echo      STEP 2: Setting up the Browser (Microsoft Edge)...
echo  =================================================================================
echo.

playwright install msedge

echo.
echo.
echo  *********************************************************************************
echo  *                                                                               *
echo  *                   SETUP COMPLETE - READY TO START!                            *
echo  *                                                                               *
echo  *********************************************************************************
echo.
echo  You can now close this window and run 'run_automation.bat'.
echo.
pause
