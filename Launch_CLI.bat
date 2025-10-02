@echo off
title Steganography Tool - CLI Launcher
color 0b

echo.
echo ===================================
echo   STEGANOGRAPHY TOOL - CLI MODE
echo ===================================
echo.
echo AVAILABLE COMMANDS:
echo ------------------
echo.
echo CHECK CAPACITY:
echo   capacity ^<image^> [bits]
echo   Example: capacity photo.png 2
echo.
echo HIDE MESSAGE:
echo   embed ^<cover^> ^<output^> ^<message^> [password] [bits]
echo   Example: embed photo.png hidden.png "Secret!" mypass 1
echo.
echo EXTRACT MESSAGE:
echo   extract ^<stego^> [password] [bits]
echo   Example: extract hidden.png mypass 1
echo.
echo OTHER COMMANDS:
echo   demo    - Run demonstration
echo   help    - Show help
echo   exit    - Quit application
echo.
echo TIPS:
echo - Use PNG/BMP images (avoid JPEG)
echo - Check capacity before embedding
echo - Bits: 1=best quality, 3=most capacity
echo - Use "none" for no password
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

REM Check if CLI script exists
if not exist "steganography_cli.py" (
    echo ERROR: CLI script not found!
    echo Please make sure steganography_cli.py exists
    pause
    exit /b 1
)

echo Starting interactive CLI...
echo Type commands or 'help' for assistance
echo.

REM Launch the CLI
venv\Scripts\python.exe steganography_cli.py

echo.
echo CLI application closed.
echo Thank you for using the Steganography Tool!
pause
