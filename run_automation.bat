@echo off
color 1F
TITLE Background Check Automation - Robot Agent
cls
echo.
echo.
echo  *********************************************************************************
echo  *                                                                               *
echo  *                   AUTOMATED BACKGROUND CHECK AGENT                            *
echo  *               Powered by AI ^& Python ^| Created for Vakil                     *
echo  *                     Version 1.0 (Final Release)                               *
echo  *                                                                               *
echo  *********************************************************************************
echo.
echo.
echo  [INFO] This tool will:
echo  1. Read names from your CSV file.
echo  2. Open Microsoft Edge automatically.
echo  3. Search Google and save results as PDFs.
echo.
echo  [IMPORTANT]
echo  - If you see a CAPTCHA ("I'm not a robot"), please solve it manually.
echo  - Do NOT close the browser window while it's running.
echo.
echo  Ready to start? 
echo  Press any key to unleash the robot...
pause >nul
cls

python "background_checker.py"

echo.
echo.
echo  =================================================================================
echo      WORK COMPLETE! 
echo  =================================================================================
echo.
echo  [SUCCESS] All searches are finished.
echo  [WHERE]   Check the 'Google Search' folder for your new PDFs.
echo.
echo  Press any key to close this window.
pause >nul
