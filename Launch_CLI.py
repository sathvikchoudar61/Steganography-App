#!/usr/bin/env python3
"""
CLI Launcher for Steganography Tool
Double-click this file to use the command-line interface
"""

import sys
import os
import subprocess
from pathlib import Path

def print_cli_info():
    """Print CLI usage information"""
    print("💻" + "="*60)
    print("    STEGANOGRAPHY TOOL - COMMAND LINE INTERFACE")
    print("="*63)
    print()
    print("📋 AVAILABLE COMMANDS:")
    print()
    print("🔍 CHECK IMAGE CAPACITY:")
    print("   capacity -i <image_file> [--bits 1-3]")
    print("   Example: capacity -i photo.png --bits 2")
    print()
    print("🔒 HIDE MESSAGE:")
    print("   embed -i <cover_image> -o <output_image> -m \"<message>\" [options]")
    print("   Options:")
    print("     -p                 : Use password protection")
    print("     --bits 1-3         : Security level (1=best quality, 3=most capacity)")
    print("     --no-compress      : Disable compression")
    print("     --analyze          : Show quality analysis")
    print("     -f <file>          : Read message from file")
    print()
    print("🔓 EXTRACT MESSAGE:")
    print("   extract -i <stego_image> [options]")
    print("   Options:")
    print("     -p                 : Image is password protected")
    print("     --bits 1-3         : Security level used when hiding")
    print("     -o <file>          : Save extracted message to file")
    print()
    print("📖 EXAMPLE WORKFLOW:")
    print("   1. capacity -i my_photo.png")
    print("   2. embed -i my_photo.png -o hidden.png -m \"Secret message!\" -p")
    print("   3. extract -i hidden.png -p")
    print()
    print("💡 TIPS:")
    print("   • Use PNG, BMP, or TIFF images (avoid JPEG)")
    print("   • Check capacity before embedding large messages")
    print("   • Use password protection for sensitive data")
    print("   • Security level 1 preserves best image quality")
    print("   • Security level 3 provides maximum hiding capacity")
    print()

def run_interactive_cli():
    """Run interactive CLI session"""
    script_dir = Path(__file__).parent
    venv_python = script_dir / "venv" / "Scripts" / "python.exe"
    cli_script = script_dir / "cli_simple.py"
    
    # Check if files exist
    if not venv_python.exists():
        print("❌ Error: Virtual environment not found!")
        print("   Please make sure venv/Scripts/python.exe exists")
        return False
        
    if not cli_script.exists():
        print("❌ Error: CLI script not found!")
        print("   Please make sure cli_simple.py exists")
        return False
    
    print("🚀 INTERACTIVE CLI MODE")
    print("=" * 40)
    print("✅ Ready to accept commands!")
    print("💡 Type 'help' to see all options")
    print("💡 Type 'quit' or 'exit' to leave")
    print("=" * 40)
    print()
    
    while True:
        try:
            # Get command from user
            user_input = input("steganography> ").strip()
            
            if not user_input:
                continue
                
            # Handle special commands
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("👋 Goodbye!")
                break
                
            if user_input.lower() in ['help', 'h', '--help']:
                # Show help
                result = subprocess.run([str(venv_python), str(cli_script), "--help"], 
                                       cwd=str(script_dir))
                print()
                continue
            
            if user_input.lower() in ['demo', 'example']:
                print("🎮 Running demo...")
                demo_script = script_dir / "core_demo.py"
                if demo_script.exists():
                    subprocess.run([str(venv_python), str(demo_script)], 
                                  cwd=str(script_dir))
                else:
                    print("❌ Demo script not found")
                print()
                continue
            
            if user_input.lower() == 'clear':
                os.system('cls' if os.name == 'nt' else 'clear')
                continue
            
            # Parse and run CLI command
            args = user_input.split()
            
            # Add the CLI script to the command
            full_command = [str(venv_python), str(cli_script)] + args
            
            # Run the command
            result = subprocess.run(full_command, cwd=str(script_dir))
            
            if result.returncode != 0:
                print("⚠️  Command failed. Type 'help' for usage information.")
            
            print()  # Add spacing after each command
            
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")
            print("💡 Type 'help' for usage information")
            print()
    
    return True

def show_quick_examples():
    """Show quick example commands"""
    print("🎯 QUICK EXAMPLES:")
    print("-" * 40)
    
    # Check if test image exists
    script_dir = Path(__file__).parent
    test_image = script_dir / "test_cover.png"
    
    if test_image.exists():
        print("✅ Found test image: test_cover.png")
        print()
        print("Try these commands:")
        print("1. capacity -i test_cover.png")
        print("2. embed -i test_cover.png -o my_stego.png -m \"Hello World!\"")
        print("3. extract -i my_stego.png")
        print()
    else:
        print("💡 To get started, you'll need an image file (PNG, BMP, or TIFF)")
        print()
        print("Example commands:")
        print("1. capacity -i your_image.png")
        print("2. embed -i your_image.png -o hidden.png -m \"Secret message\"")
        print("3. extract -i hidden.png")
        print()

def main():
    """Main launcher function"""
    print_cli_info()
    show_quick_examples()
    
    print("🚀 LAUNCH OPTIONS:")
    print("=" * 30)
    print("1. Enter 'i' for Interactive CLI mode")
    print("2. Enter 'd' to run Demo")
    print("3. Enter 'q' to Quit")
    print("=" * 30)
    
    while True:
        try:
            choice = input("Choose option (i/d/q): ").strip().lower()
            
            if choice == 'q':
                print("👋 Goodbye!")
                break
                
            elif choice == 'i':
                print()
                success = run_interactive_cli()
                if success:
                    print("🎉 Thank you for using the Steganography Tool!")
                break
                
            elif choice == 'd':
                print()
                print("🎮 Running comprehensive demo...")
                script_dir = Path(__file__).parent
                venv_python = script_dir / "venv" / "Scripts" / "python.exe"
                demo_script = script_dir / "core_demo.py"
                
                if venv_python.exists() and demo_script.exists():
                    subprocess.run([str(venv_python), str(demo_script)], 
                                  cwd=str(script_dir))
                    print()
                    print("🎉 Demo completed!")
                else:
                    print("❌ Demo files not found")
                
                # Ask if they want to continue to interactive mode
                cont = input("Enter interactive mode? (y/n): ").strip().lower()
                if cont == 'y':
                    print()
                    run_interactive_cli()
                break
                
            else:
                print("❌ Invalid choice. Please enter 'i', 'd', or 'q'")
                
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
    
    # Wait for user before closing
    try:
        input("\nPress Enter to close this window...")
    except KeyboardInterrupt:
        pass

if __name__ == "__main__":
    main()
