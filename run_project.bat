@echo off
title Steganography Tool - Project Launcher
color 0b
echo.
echo ===============================================
echo    🔐 STEGANOGRAPHY TOOL - PROJECT LAUNCHER
echo ===============================================
echo.
echo Activating virtual environment...
call venv\Scripts\activate.bat
echo.
echo Virtual environment activated! ✅
echo.
echo Choose an option:
echo.
echo 1. Run Main GUI (Modern Interface)
echo 2. Run Simple GUI (Basic Interface)  
echo 3. Run CLI (Command Line)
echo 4. Run Demo (Interactive Demo)
echo 5. Run Evaluation (Analysis Tools)
echo 6. Exit
echo.
set /p choice="Enter your choice (1-6): "

if "%choice%"=="1" (
    echo.
    echo Starting Main GUI...
    python gui.py
) else if "%choice%"=="2" (
    echo.
    echo Starting Simple GUI...
    python gui_simple.py
) else if "%choice%"=="3" (
    echo.
    echo Starting CLI...
    python cli.py
) else if "%choice%"=="4" (
    echo.
    echo Starting Demo...
    python demo.py
) else if "%choice%"=="5" (
    echo.
    echo Starting Evaluation...
    python evaluation.py
) else if "%choice%"=="6" (
    echo.
    echo Goodbye! 👋
    exit
) else (
    echo.
    echo Invalid choice! Please run the script again.
)

echo.
pause
