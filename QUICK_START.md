# 🚀 Steganography Project - Quick Start Guide

## 📋 Prerequisites
- Python 3.7+ installed
- Virtual environment set up (already done!)

## 🎯 Quick Commands

### **Option 1: Use the Launcher (Recommended)**
```bash
# Double-click this file or run:
run_project.bat
```

### **Option 2: Manual Commands**

#### **Activate Virtual Environment First:**
```bash
# Windows PowerShell:
venv\Scripts\Activate.ps1

# Windows Command Prompt:
venv\Scripts\activate.bat

# Linux/Mac:
source venv/bin/activate
```

#### **Run Applications:**

**1. Main GUI (Modern Interface) - RECOMMENDED**
```bash
python gui.py
```

**2. Simple GUI (Basic Interface)**
```bash
python gui_simple.py
```

**3. Command Line Interface**
```bash
python cli.py
```

**4. Interactive Demo**
```bash
python demo.py
```

**5. Evaluation Tools**
```bash
python evaluation.py
```

## 🎨 What You'll See

### **Main GUI Features:**
- 🔒 **Hide Message Tab**: Drag-drop images, type secrets, password protection
- 🔓 **Extract Message Tab**: Load stego images, extract hidden messages
- 📊 **Image Analysis Tab**: Compare images, view quality metrics
- **Modern Material Design**: Beautiful gradients, hover effects, emoji icons

### **CLI Features:**
- Embed messages: `python cli.py embed -i cover.png -o stego.png -m "Secret!" -p`
- Extract messages: `python cli.py extract -i stego.png -p`
- Check capacity: `python cli.py capacity -i image.png --bits 2`

## 🔧 Troubleshooting

### **If you get "ModuleNotFoundError":**
```bash
# Make sure virtual environment is activated:
venv\Scripts\activate.bat

# Then install dependencies:
pip install -r requirements.txt
```

### **If GUI doesn't start:**
```bash
# Try the simple GUI first:
python gui_simple.py
```

## 📁 Project Structure
```
project/
├── gui.py              # Main GUI (Modern UI) ⭐
├── gui_simple.py       # Simple GUI
├── cli.py              # Command Line Interface
├── demo.py             # Interactive Demo
├── evaluation.py       # Analysis Tools
├── steg_lsb.py         # Core Library
├── core_demo.py        # Simplified Core
├── run_project.bat     # Easy Launcher ⭐
└── venv/               # Virtual Environment
```

## 🎉 Ready to Use!

The project is now ready with:
- ✅ Modern UI improvements
- ✅ Virtual environment configured
- ✅ All dependencies installed
- ✅ Easy launcher script
- ✅ Multiple interface options

**Start with:** `run_project.bat` or `python gui.py` 🚀
