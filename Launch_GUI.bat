@echo off
title Steganography Tool - GUI Launcher
color 0a

echo.
echo ===================================
echo   STEGANOGRAPHY TOOL - GUI MODE
echo ===================================
echo.
echo Starting graphical interface...
echo.
echo HOW TO USE:
echo -----------
echo 1. Hide Message Tab:
echo    - Click to select cover image
echo    - Type your secret message  
echo    - Set password (optional)
echo    - Choose security level
echo    - Click "Hide Message"
echo.
echo 2. Extract Message Tab:
echo    - Click to select stego image
echo    - Enter password if used
echo    - Set same security level
echo    - Click "Extract Message"
echo.
echo TIPS:
echo - Use PNG/BMP images (not JPEG)
echo - Level 1 = Best quality
echo - Level 3 = Most capacity
echo - Password adds extra security
echo.
echo ===================================
echo.

REM Check if virtual environment exists
if not exist "venv\Scripts\python.exe" (
    echo ERROR: Virtual environment not found!
    echo Please make sure venv\Scripts\python.exe exists
    pause
    exit /b 1
)

REM Check if GUI script exists
if not exist "steganography_gui.py" (
    echo ERROR: GUI script not found!
    echo Please make sure steganography_gui.py exists
    pause
    exit /b 1
)

echo Launching GUI application...
echo (A new window should open)
echo.
echo NOTE: Keep this window open while using the GUI
echo       Close this window to exit the application
echo.

REM Launch the GUI
venv\Scripts\python.exe steganography_gui.py

echo.
echo GUI application closed.
echo Thank you for using the Steganography Tool!
pause
