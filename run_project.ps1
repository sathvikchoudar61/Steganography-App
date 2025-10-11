# Steganography Project Launcher - PowerShell Version
Write-Host "===============================================" -ForegroundColor Cyan
Write-Host "   🔐 STEGANOGRAPHY TOOL - PROJECT LAUNCHER" -ForegroundColor Cyan  
Write-Host "===============================================" -ForegroundColor Cyan
Write-Host ""

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& "venv\Scripts\Activate.ps1"
Write-Host "Virtual environment activated! ✅" -ForegroundColor Green
Write-Host ""

# Menu
Write-Host "Choose an option:" -ForegroundColor White
Write-Host ""
Write-Host "1. Run Main GUI (Modern Interface)" -ForegroundColor Green
Write-Host "2. Run Simple GUI (Basic Interface)" -ForegroundColor Blue  
Write-Host "3. Run CLI (Command Line)" -ForegroundColor Magenta
Write-Host "4. Run Demo (Interactive Demo)" -ForegroundColor Yellow
Write-Host "5. Run Evaluation (Analysis Tools)" -ForegroundColor Red
Write-Host "6. Exit" -ForegroundColor Gray
Write-Host ""

$choice = Read-Host "Enter your choice (1-6)"

switch ($choice) {
    "1" {
        Write-Host ""
        Write-Host "Starting Main GUI..." -ForegroundColor Green
        python gui.py
    }
    "2" {
        Write-Host ""
        Write-Host "Starting Simple GUI..." -ForegroundColor Blue
        python gui_simple.py
    }
    "3" {
        Write-Host ""
        Write-Host "Starting CLI..." -ForegroundColor Magenta
        python cli.py
    }
    "4" {
        Write-Host ""
        Write-Host "Starting Demo..." -ForegroundColor Yellow
        python demo.py
    }
    "5" {
        Write-Host ""
        Write-Host "Starting Evaluation..." -ForegroundColor Red
        python evaluation.py
    }
    "6" {
        Write-Host ""
        Write-Host "Goodbye! 👋" -ForegroundColor Gray
        exit
    }
    default {
        Write-Host ""
        Write-Host "Invalid choice! Please run the script again." -ForegroundColor Red
    }
}

Write-Host ""
Read-Host "Press Enter to exit"
