#!/usr/bin/env python3
"""
Setup script for the Steganography Application
Handles installation, testing, and development setup
"""

import sys
import subprocess
import os
from pathlib import Path


def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 7):
        print("Error: Python 3.7 or higher is required")
        print(f"Current version: {sys.version}")
        return False
    return True


def install_requirements():
    """Install required Python packages"""
    print("Installing required packages...")
    
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-r", "requirements.txt"
        ])
        print("✓ All packages installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Error installing packages: {e}")
        return False


def test_imports():
    """Test if all required modules can be imported"""
    print("Testing imports...")
    
    modules = [
        ("PIL", "Pillow (Image processing)"),
        ("PyQt5", "PyQt5 (GUI framework)"),
        ("Crypto.Cipher", "pycryptodome (Encryption)"),
        ("numpy", "NumPy (Numerical operations)"),
        ("matplotlib", "Matplotlib (Plotting)"),
        ("skimage", "scikit-image (Image metrics)")
    ]
    
    all_success = True
    
    for module, description in modules:
        try:
            __import__(module)
            print(f"✓ {description}")
        except ImportError as e:
            print(f"✗ {description}: {e}")
            all_success = False
    
    return all_success


def test_core_functionality():
    """Test basic steganography functionality"""
    print("Testing core functionality...")
    
    try:
        from steg_lsb import LSBSteganography
        from PIL import Image
        import numpy as np
        
        # Create a test image
        test_image = Image.new('RGB', (100, 100), color='blue')
        test_image.save('test_image.png')
        
        # Test steganography
        steg = LSBSteganography(bits_per_channel=1)
        
        # Test capacity calculation
        capacity = steg.calculate_capacity('test_image.png')
        print(f"✓ Capacity calculation: {capacity} bytes")
        
        # Test embedding and extraction
        test_message = "Hello, steganography!"
        steg.embed_text('test_image.png', test_message, 'test_stego.png')
        extracted = steg.extract_text('test_stego.png')
        
        if extracted == test_message:
            print("✓ Embedding and extraction successful")
        else:
            print("✗ Embedding/extraction failed")
            return False
        
        # Clean up
        os.remove('test_image.png')
        os.remove('test_stego.png')
        
        return True
        
    except Exception as e:
        print(f"✗ Core functionality test failed: {e}")
        return False


def run_demo():
    """Run a quick demo to verify everything works"""
    print("\nRunning quick demo...")
    
    try:
        from steg_lsb import demo
        demo()
        return True
    except Exception as e:
        print(f"Demo failed: {e}")
        return False


def create_desktop_shortcuts():
    """Create desktop shortcuts for GUI application (Windows)"""
    if sys.platform == "win32":
        try:
            import winshell
            from win32com.client import Dispatch
            
            desktop = winshell.desktop()
            
            # Create GUI shortcut
            path = os.path.join(desktop, "Steganography Tool.lnk")
            target = os.path.join(os.getcwd(), "gui.py")
            icon = target
            
            shell = Dispatch('WScript.Shell')
            shortcut = shell.CreateShortCut(path)
            shortcut.Targetpath = sys.executable
            shortcut.Arguments = f'"{target}"'
            shortcut.WorkingDirectory = os.getcwd()
            shortcut.IconLocation = icon
            shortcut.save()
            
            print("✓ Desktop shortcut created")
            
        except ImportError:
            print("Note: Install pywin32 for desktop shortcuts on Windows")
        except Exception as e:
            print(f"Could not create desktop shortcut: {e}")


def main():
    """Main setup function"""
    print("=" * 50)
    print("STEGANOGRAPHY APPLICATION SETUP")
    print("=" * 50)
    
    # Check Python version
    if not check_python_version():
        return 1
    
    # Install requirements
    if not install_requirements():
        return 1
    
    # Test imports
    if not test_imports():
        print("\nSome modules failed to import. Please check the error messages above.")
        return 1
    
    # Test core functionality
    if not test_core_functionality():
        print("\nCore functionality test failed. Please check the error messages above.")
        return 1
    
    # Run demo
    run_demo()
    
    # Create shortcuts (optional)
    create_desktop_shortcuts()
    
    print("\n" + "=" * 50)
    print("SETUP COMPLETE!")
    print("=" * 50)
    print("You can now use the steganography application:")
    print("  CLI: python cli.py --help")
    print("  GUI: python gui.py")
    print("  Demo: python demo.py")
    print("  Evaluation: python evaluation.py")
    print("=" * 50)
    
    return 0


if __name__ == "__main__":
    sys.exit(main())

