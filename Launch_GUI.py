#!/usr/bin/env python3
"""
GUI Launcher for Steganography Tool
Double-click this file to launch the graphical interface
"""

import sys
import os
import subprocess
from pathlib import Path

def print_gui_info():
    """Print GUI usage information"""
    print("🖥️" + "="*60)
    print("    STEGANOGRAPHY TOOL - GRAPHICAL INTERFACE")
    print("="*63)
    print()
    print("🚀 LAUNCHING GUI APPLICATION...")
    print()
    print("📋 HOW TO USE THE GUI:")
    print()
    print("1️⃣  HIDE MESSAGE TAB:")
    print("   • Click on the image area to select your cover image")
    print("   • Type your secret message in the text box")
    print("   • Set password protection (optional)")
    print("   • Choose security level (1=best quality, 3=most capacity)")
    print("   • Click 'Hide Message in Image' button")
    print("   • Save the output image")
    print()
    print("2️⃣  EXTRACT MESSAGE TAB:")
    print("   • Click to select image with hidden message")
    print("   • Enter password if the image was protected")
    print("   • Set the same security level used when hiding")
    print("   • Click 'Extract Hidden Message' button")
    print("   • View or save the extracted message")
    print()
    print("💡 TIPS:")
    print("   • Use PNG, BMP, or TIFF images (not JPEG)")
    print("   • Larger images can hide more data")
    print("   • Security level 1 gives best image quality")
    print("   • Security level 3 gives maximum capacity")
    print("   • Password protection adds extra security")
    print()
    print("🔒 SUPPORTED FEATURES:")
    print("   ✅ LSB Steganography (1-3 bits per channel)")
    print("   ✅ AES-256 encryption with password")
    print("   ✅ Data compression for efficiency")
    print("   ✅ Real-time capacity calculation")
    print("   ✅ Image quality preservation")
    print()

def launch_gui():
    """Launch the GUI application"""
    try:
        # Get the directory where this script is located
        script_dir = Path(__file__).parent
        
        # Path to virtual environment python
        venv_python = script_dir / "venv" / "Scripts" / "python.exe"
        
        # Path to GUI script
        gui_script = script_dir / "gui_simple.py"
        
        # Check if files exist
        if not venv_python.exists():
            print("❌ Error: Virtual environment not found!")
            print("   Please make sure venv/Scripts/python.exe exists")
            input("Press Enter to exit...")
            return False
            
        if not gui_script.exists():
            print("❌ Error: GUI script not found!")
            print("   Please make sure gui_simple.py exists")
            input("Press Enter to exit...")
            return False
        
        print("✅ Starting GUI application...")
        print("   (A new window should open shortly)")
        print()
        print("📝 NOTE: Keep this console window open while using the GUI")
        print("         Close this window to exit the application")
        print()
        print("-" * 63)
        
        # Launch the GUI
        result = subprocess.run([str(venv_python), str(gui_script)], 
                               cwd=str(script_dir))
        
        if result.returncode == 0:
            print("✅ GUI application closed successfully")
        else:
            print("⚠️  GUI application closed with error code:", result.returncode)
            
        return True
        
    except FileNotFoundError as e:
        print(f"❌ Error: Required file not found - {e}")
        print("   Make sure all project files are in the correct location")
        input("Press Enter to exit...")
        return False
        
    except Exception as e:
        print(f"❌ Error launching GUI: {e}")
        print("   Try running: venv\\Scripts\\python.exe gui_simple.py")
        input("Press Enter to exit...")
        return False

def main():
    """Main launcher function"""
    print_gui_info()
    
    # Ask user if they want to continue
    try:
        response = input("🚀 Press Enter to launch GUI (or 'q' to quit): ").strip().lower()
        if response == 'q':
            print("👋 Goodbye!")
            return
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
        return
    
    # Launch GUI
    success = launch_gui()
    
    if success:
        print()
        print("🎉 Thank you for using the Steganography Tool!")
    
    # Wait for user before closing
    try:
        input("\nPress Enter to close this window...")
    except KeyboardInterrupt:
        pass

if __name__ == "__main__":
    main()
