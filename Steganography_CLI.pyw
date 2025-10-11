#!/usr/bin/env python3
"""
Steganography Tool - Direct CLI Launcher
Double-click this file to directly open the CLI interface
"""

import sys
import os
import subprocess
from pathlib import Path

# Add current directory to path
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

def main():
    """Launch CLI in a new command window"""
    try:
        # Get the directory where this script is located
        script_dir = Path(__file__).parent
        
        # Path to virtual environment python
        venv_python = script_dir / "venv" / "Scripts" / "python.exe"
        
        # Path to CLI script
        cli_script = script_dir / "steganography_cli.py"
        
        # Check if files exist
        if not venv_python.exists():
            import tkinter as tk
            from tkinter import messagebox
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror(
                "Error",
                "Virtual environment not found!\n\n"
                "Please make sure venv\\Scripts\\python.exe exists\n"
                "in the same folder as this file."
            )
            return
            
        if not cli_script.exists():
            import tkinter as tk
            from tkinter import messagebox
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror(
                "Error", 
                "CLI script not found!\n\n"
                "Please make sure steganography_cli.py exists\n"
                "in the same folder as this file."
            )
            return
        
        # Create a batch command to open CLI in new window
        if os.name == 'nt':  # Windows
            # Create temporary batch file
            batch_content = f'''@echo off
title Steganography Tool - CLI Interface
color 0b
cd /d "{script_dir}"
"{venv_python}" "{cli_script}"
pause
'''
            batch_file = script_dir / "temp_cli_launcher.bat"
            with open(batch_file, 'w') as f:
                f.write(batch_content)
            
            # Launch the batch file
            subprocess.Popen(['cmd', '/c', str(batch_file)], creationflags=subprocess.CREATE_NEW_CONSOLE)
            
            # Clean up batch file after a delay
            import threading
            import time
            def cleanup():
                time.sleep(2)  # Wait 2 seconds before cleanup
                try:
                    if batch_file.exists():
                        batch_file.unlink()
                except:
                    pass
            threading.Thread(target=cleanup, daemon=True).start()
            
        else:  # Unix-like systems
            # Launch in new terminal
            subprocess.Popen(['gnome-terminal', '--', str(venv_python), str(cli_script)])
            
    except Exception as e:
        # Show error in GUI
        try:
            import tkinter as tk
            from tkinter import messagebox
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror(
                "Error",
                f"Failed to launch CLI:\n\n{e}\n\n"
                f"Try running steganography_cli.py manually."
            )
        except:
            print(f"Error: {e}")


if __name__ == "__main__":
    main()

