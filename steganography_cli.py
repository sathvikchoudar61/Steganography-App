#!/usr/bin/env python3
"""
Steganography Tool - CLI Launcher
Creates a standalone executable for the CLI application
"""

import sys
import os
from pathlib import Path
import subprocess

# Add current directory to path to import our modules
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

try:
    from core_demo import CoreLSBSteganography
except ImportError:
    print("Error: Could not import steganography modules")
    sys.exit(1)


def print_welcome():
    """Print welcome message and instructions"""
    print("💻" + "="*60)
    print("    STEGANOGRAPHY TOOL - COMMAND LINE INTERFACE")
    print("="*63)
    print()
    print("🔒 HIDE AND EXTRACT SECRET MESSAGES IN IMAGES 🔒")
    print()
    print("📋 AVAILABLE COMMANDS:")
    print()
    print("🔍 CHECK IMAGE CAPACITY:")
    print("   capacity <image_file> [bits]")
    print("   Example: capacity photo.png 2")
    print()
    print("🔒 HIDE MESSAGE:")
    print("   embed <cover_image> <output_image> <message> [password] [bits]")
    print("   Example: embed photo.png hidden.png \"Secret message!\" mypass 1")
    print()
    print("🔓 EXTRACT MESSAGE:")
    print("   extract <stego_image> [password] [bits]")
    print("   Example: extract hidden.png mypass 1")
    print()
    print("🎮 RUN DEMO:")
    print("   demo")
    print()
    print("📖 HELP:")
    print("   help")
    print()
    print("🚪 EXIT:")
    print("   exit or quit")
    print()
    print("💡 TIPS:")
    print("   • Use PNG, BMP, or TIFF images (avoid JPEG)")
    print("   • Check capacity before embedding large messages")
    print("   • Use password protection for sensitive data")
    print("   • Bits: 1=best quality, 2=balanced, 3=most capacity")
    print()


def run_capacity_check(args):
    """Check image capacity"""
    if len(args) < 1:
        print("❌ Usage: capacity <image_file> [bits]")
        return
    
    image_file = args[0]
    bits = int(args[1]) if len(args) > 1 else 1
    
    if not os.path.exists(image_file):
        print(f"❌ Error: Image file '{image_file}' not found")
        return
    
    try:
        steg = CoreLSBSteganography(bits_per_channel=bits)
        capacity = steg.calculate_capacity(image_file)
        
        print(f"📊 CAPACITY ANALYSIS:")
        print(f"   Image: {os.path.basename(image_file)}")
        print(f"   Bits per channel: {bits}")
        print(f"   Maximum capacity: {capacity:,} bytes")
        if capacity > 1024:
            print(f"   Maximum capacity: ~{capacity // 1024:,} KB")
        
        char_capacity = capacity // 1.5
        print(f"   Estimated text capacity: ~{int(char_capacity):,} characters")
        
    except Exception as e:
        print(f"❌ Error: {e}")


def run_embed(args):
    """Embed message in image"""
    if len(args) < 3:
        print("❌ Usage: embed <cover_image> <output_image> <message> [password] [bits]")
        return
    
    cover_image = args[0]
    output_image = args[1]
    message = args[2]
    password = args[3] if len(args) > 3 and args[3] != "none" else None
    bits = int(args[4]) if len(args) > 4 else 1
    
    if not os.path.exists(cover_image):
        print(f"❌ Error: Cover image '{cover_image}' not found")
        return
    
    try:
        steg = CoreLSBSteganography(bits_per_channel=bits)
        
        # Check capacity
        capacity = steg.calculate_capacity(cover_image)
        message_size = len(message.encode('utf-8'))
        
        print(f"📊 EMBEDDING ANALYSIS:")
        print(f"   Cover image: {os.path.basename(cover_image)}")
        print(f"   Message size: {message_size} bytes")
        print(f"   Image capacity: {capacity:,} bytes")
        print(f"   Bits per channel: {bits}")
        print(f"   Password protected: {'Yes' if password else 'No'}")
        
        if message_size > capacity:
            print(f"❌ Error: Message too large ({message_size} > {capacity} bytes)")
            return
        
        print(f"✅ Capacity check passed")
        print(f"🔒 Embedding message...")
        
        steg.embed_text(
            cover_image,
            message,
            output_image,
            password=password,
            compress=True
        )
        
        original_size = os.path.getsize(cover_image)
        stego_size = os.path.getsize(output_image)
        
        print(f"✅ Message embedded successfully!")
        print(f"   Output image: {os.path.basename(output_image)}")
        print(f"   File sizes: {original_size:,} → {stego_size:,} bytes")
        print(f"   Share '{output_image}' to transmit your secret message")
        
    except Exception as e:
        print(f"❌ Error: {e}")


def run_extract(args):
    """Extract message from image"""
    if len(args) < 1:
        print("❌ Usage: extract <stego_image> [password] [bits]")
        return
    
    stego_image = args[0]
    password = args[1] if len(args) > 1 and args[1] != "none" else None
    bits = int(args[2]) if len(args) > 2 else 1
    
    if not os.path.exists(stego_image):
        print(f"❌ Error: Stego image '{stego_image}' not found")
        return
    
    try:
        steg = CoreLSBSteganography(bits_per_channel=bits)
        
        print(f"🔓 EXTRACTING MESSAGE:")
        print(f"   Stego image: {os.path.basename(stego_image)}")
        print(f"   Bits per channel: {bits}")
        print(f"   Password protected: {'Yes' if password else 'No'}")
        print(f"   Extracting...")
        
        message = steg.extract_text(stego_image, password=password)
        
        print(f"✅ Message extracted successfully!")
        print(f"   Length: {len(message)} characters")
        print(f"   Size: {len(message.encode('utf-8'))} bytes")
        print()
        print("🔓 EXTRACTED MESSAGE:")
        print("=" * 50)
        print(message)
        print("=" * 50)
        
    except Exception as e:
        print(f"❌ Error: {e}")


def run_demo():
    """Run the comprehensive demo"""
    print("🎮 Running comprehensive steganography demo...")
    print()
    
    try:
        # Import and run demo from core_demo
        from core_demo import run_comprehensive_demo
        run_comprehensive_demo()
    except Exception as e:
        print(f"❌ Demo error: {e}")


def run_interactive_cli():
    """Run interactive CLI"""
    print_welcome()
    
    print("🚀 INTERACTIVE MODE READY")
    print("💡 Type commands or 'help' for assistance")
    print("💡 Type 'exit' or 'quit' to leave")
    print("-" * 63)
    print()
    
    while True:
        try:
            user_input = input("steganography> ").strip()
            
            if not user_input:
                continue
            
            parts = user_input.split()
            command = parts[0].lower()
            args = parts[1:]
            
            if command in ['exit', 'quit', 'q']:
                print("👋 Goodbye!")
                break
            
            elif command == 'help':
                print_welcome()
            
            elif command == 'clear':
                os.system('cls' if os.name == 'nt' else 'clear')
                print_welcome()
            
            elif command == 'capacity':
                run_capacity_check(args)
            
            elif command == 'embed':
                run_embed(args)
            
            elif command == 'extract':
                run_extract(args)
            
            elif command == 'demo':
                run_demo()
            
            else:
                print(f"❌ Unknown command: {command}")
                print("💡 Type 'help' to see available commands")
            
            print()
            
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")
            print()


def main():
    """Main CLI application"""
    print_welcome()
    
    # Check if test image exists for examples
    test_image = Path("test_cover.png")
    if test_image.exists():
        print("🎯 QUICK START (test image found):")
        print("   capacity test_cover.png")
        print("   embed test_cover.png my_stego.png \"Hello World!\"")
        print("   extract my_stego.png")
        print()
    
    print("🚀 READY TO START!")
    print("💡 Press Enter to begin or type 'q' to quit")
    
    try:
        choice = input("steganography> ").strip().lower()
        if choice == 'q':
            print("👋 Goodbye!")
            return
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
        return
    
    # Start interactive mode
    run_interactive_cli()


if __name__ == "__main__":
    main()
