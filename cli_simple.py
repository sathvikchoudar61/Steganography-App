#!/usr/bin/env python3
"""
Simplified Command-Line Interface for LSB Steganography
Works without numpy dependency
"""

import argparse
import getpass
import sys
import os
from pathlib import Path
from core_demo import CoreLSBSteganography


def validate_image_file(filepath: str) -> str:
    """Validate that the image file exists and has supported format"""
    if not os.path.exists(filepath):
        raise argparse.ArgumentTypeError(f"Image file '{filepath}' does not exist")
    
    valid_extensions = {'.png', '.bmp', '.tiff', '.tif'}
    ext = Path(filepath).suffix.lower()
    
    if ext not in valid_extensions:
        print(f"Warning: '{ext}' format may not preserve hidden data. "
              f"Recommended formats: {', '.join(valid_extensions)}")
    
    return filepath


def get_secure_password(prompt: str = "Enter password: ") -> str:
    """Get password securely without echoing to terminal"""
    try:
        return getpass.getpass(prompt)
    except KeyboardInterrupt:
        print("\nOperation cancelled.")
        sys.exit(1)


def embed_command(args):
    """Handle embed command"""
    try:
        # Initialize steganography
        steg = CoreLSBSteganography(bits_per_channel=args.bits)
        
        # Check capacity first
        capacity = steg.calculate_capacity(args.input)
        print(f"Image capacity: {capacity} bytes")
        
        # Get message
        if args.message:
            message = args.message
        elif args.file:
            if not os.path.exists(args.file):
                print(f"Error: Message file '{args.file}' not found")
                return 1
            with open(args.file, 'r', encoding='utf-8') as f:
                message = f.read()
        else:
            print("Enter your secret message (press Ctrl+D on Unix/Ctrl+Z on Windows when done):")
            try:
                message = sys.stdin.read().strip()
            except KeyboardInterrupt:
                print("\nOperation cancelled.")
                return 1
        
        if not message:
            print("Error: No message provided")
            return 1
        
        # Check message size
        message_size = len(message.encode('utf-8'))
        if message_size > capacity:
            print(f"Error: Message too large ({message_size} bytes). "
                  f"Maximum capacity: {capacity} bytes")
            return 1
        
        print(f"Message size: {message_size} bytes")
        
        # Get password if requested
        password = None
        if args.password:
            password = get_secure_password("Enter encryption password: ")
            if not password:
                print("Error: Empty password not allowed")
                return 1
        
        # Embed message
        print("Embedding message...")
        steg.embed_text(
            cover_image_path=args.input,
            text=message,
            output_path=args.output,
            password=password,
            compress=not args.no_compress
        )
        
        print(f"✓ Message successfully embedded in '{args.output}'")
        
        # Show statistics if requested
        if args.analyze:
            try:
                quality = steg.calculate_simple_quality(args.input, args.output)
                if quality:
                    print(f"\nImage Quality Analysis:")
                    print(f"  Changed pixels: {quality['change_percentage']:.2f}%")
                    print(f"  MSE: {quality['mse']:.2f}")
                    
                    original_size = os.path.getsize(args.input)
                    stego_size = os.path.getsize(args.output)
                    print(f"  File sizes: {original_size:,} → {stego_size:,} bytes")
            except Exception as e:
                print(f"Warning: Could not perform analysis: {e}")
        
        return 0
        
    except Exception as e:
        print(f"Error: {e}")
        return 1


def extract_command(args):
    """Handle extract command"""
    try:
        # Initialize steganography
        steg = CoreLSBSteganography(bits_per_channel=args.bits)
        
        # Get password if needed
        password = None
        if args.password:
            password = get_secure_password("Enter decryption password: ")
        
        # Extract message
        print("Extracting hidden message...")
        message = steg.extract_text(args.input, password=password)
        
        # Output message
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(message)
            print(f"✓ Message extracted and saved to '{args.output}'")
        else:
            print("\n" + "="*50)
            print("EXTRACTED MESSAGE:")
            print("="*50)
            print(message)
            print("="*50)
        
        return 0
        
    except Exception as e:
        print(f"Error: {e}")
        return 1


def capacity_command(args):
    """Handle capacity command"""
    try:
        steg = CoreLSBSteganography(bits_per_channel=args.bits)
        capacity = steg.calculate_capacity(args.input)
        
        print(f"Image: {args.input}")
        print(f"Bits per channel: {args.bits}")
        print(f"Maximum capacity: {capacity} bytes")
        
        if capacity > 1024:
            print(f"Maximum capacity: ~{capacity // 1024} KB")
        
        # Estimate character capacity
        char_capacity = capacity // 1.5  # Conservative estimate
        print(f"Estimated text capacity: ~{int(char_capacity)} characters")
        
        return 0
        
    except Exception as e:
        print(f"Error: {e}")
        return 1


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description="LSB Steganography Tool - Hide and extract text in images",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Embed text with password protection
  python cli_simple.py embed -i cover.png -o stego.png -m "Secret message" -p

  # Embed from file with 2 bits per channel
  python cli_simple.py embed -i cover.png -o stego.png -f message.txt --bits 2

  # Extract message
  python cli_simple.py extract -i stego.png -p

  # Check image capacity
  python cli_simple.py capacity -i image.png --bits 2
        """
    )
    
    # Global arguments
    parser.add_argument('--bits', type=int, choices=[1, 2, 3], default=1,
                       help='Number of LSB bits to use per channel (default: 1)')
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Embed command
    embed_parser = subparsers.add_parser('embed', help='Embed text in image')
    embed_parser.add_argument('-i', '--input', required=True, type=validate_image_file,
                             help='Input cover image file')
    embed_parser.add_argument('-o', '--output', required=True,
                             help='Output stego image file')
    
    # Message input options (mutually exclusive)
    message_group = embed_parser.add_mutually_exclusive_group()
    message_group.add_argument('-m', '--message', help='Secret message text')
    message_group.add_argument('-f', '--file', help='File containing secret message')
    
    embed_parser.add_argument('-p', '--password', action='store_true',
                             help='Prompt for encryption password')
    embed_parser.add_argument('--no-compress', action='store_true',
                             help='Disable compression')
    embed_parser.add_argument('--analyze', action='store_true',
                             help='Show image quality analysis after embedding')
    
    # Extract command
    extract_parser = subparsers.add_parser('extract', help='Extract text from image')
    extract_parser.add_argument('-i', '--input', required=True, type=validate_image_file,
                               help='Input stego image file')
    extract_parser.add_argument('-o', '--output', help='Output file for extracted message')
    extract_parser.add_argument('-p', '--password', action='store_true',
                               help='Prompt for decryption password')
    
    # Capacity command
    capacity_parser = subparsers.add_parser('capacity', help='Show image capacity')
    capacity_parser.add_argument('-i', '--input', required=True, type=validate_image_file,
                                help='Input image file')
    
    # Parse arguments
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    # Execute command
    try:
        if args.command == 'embed':
            return embed_command(args)
        elif args.command == 'extract':
            return extract_command(args)
        elif args.command == 'capacity':
            return capacity_command(args)
        else:
            parser.print_help()
            return 1
            
    except KeyboardInterrupt:
        print("\nOperation cancelled by user.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
