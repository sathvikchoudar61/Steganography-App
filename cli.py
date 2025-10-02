#!/usr/bin/env python3
"""
Command-Line Interface for LSB Steganography
Supports embedding and extracting text messages from images
"""

import argparse
import getpass
import sys
import os
from pathlib import Path
from steg_lsb import LSBSteganography, SteganographyError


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


def validate_output_path(filepath: str) -> str:
    """Validate output path and ensure directory exists"""
    output_path = Path(filepath)
    
    # Create parent directory if it doesn't exist
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Ensure PNG extension for output
    if output_path.suffix.lower() not in ['.png', '.bmp']:
        output_path = output_path.with_suffix('.png')
    
    return str(output_path)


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
        steg = LSBSteganography(bits_per_channel=args.bits)
        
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
        
        # Show statistics
        if args.analyze:
            try:
                analysis = steg.analyze_image(args.input, args.output)
                print(f"\nImage Quality Analysis:")
                print(f"  PSNR: {analysis['psnr']:.2f} dB")
                print(f"  SSIM: {analysis['ssim']:.4f}")
                print(f"  MSE:  {analysis['mse']:.2f}")
            except Exception as e:
                print(f"Warning: Could not perform analysis: {e}")
        
        return 0
        
    except SteganographyError as e:
        print(f"Error: {e}")
        return 1
    except Exception as e:
        print(f"Unexpected error: {e}")
        return 1


def extract_command(args):
    """Handle extract command"""
    try:
        # Initialize steganography
        steg = LSBSteganography(bits_per_channel=args.bits)
        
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
        
    except SteganographyError as e:
        print(f"Error: {e}")
        return 1
    except Exception as e:
        print(f"Unexpected error: {e}")
        return 1


def capacity_command(args):
    """Handle capacity command"""
    try:
        steg = LSBSteganography(bits_per_channel=args.bits)
        capacity = steg.calculate_capacity(args.input)
        
        print(f"Image: {args.input}")
        print(f"Bits per channel: {args.bits}")
        print(f"Maximum capacity: {capacity} bytes")
        print(f"Maximum capacity: ~{capacity // 1024} KB" if capacity > 1024 else "")
        
        # Estimate character capacity (assuming UTF-8 encoding)
        char_capacity = capacity // 1.5  # Conservative estimate for UTF-8
        print(f"Estimated text capacity: ~{int(char_capacity)} characters")
        
        return 0
        
    except Exception as e:
        print(f"Error: {e}")
        return 1


def analyze_command(args):
    """Handle analyze command"""
    try:
        steg = LSBSteganography(bits_per_channel=args.bits)
        analysis = steg.analyze_image(args.original, args.stego)
        
        print(f"Original image: {args.original}")
        print(f"Stego image: {args.stego}")
        print(f"Bits per channel: {args.bits}")
        print(f"\nImage Quality Metrics:")
        print(f"  PSNR: {analysis['psnr']:.2f} dB")
        print(f"  SSIM: {analysis['ssim']:.4f}")
        print(f"  MSE:  {analysis['mse']:.2f}")
        print(f"\nCapacity: {analysis['capacity_bytes']} bytes")
        
        # Quality assessment
        if analysis['psnr'] > 40:
            quality = "Excellent (virtually imperceptible)"
        elif analysis['psnr'] > 30:
            quality = "Good (minor degradation)"
        elif analysis['psnr'] > 20:
            quality = "Fair (noticeable degradation)"
        else:
            quality = "Poor (significant degradation)"
        
        print(f"Quality assessment: {quality}")
        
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
  python cli.py embed -i cover.png -o stego.png -m "Secret message" -p

  # Embed from file with 2 bits per channel
  python cli.py embed -i cover.png -o stego.png -f message.txt --bits 2

  # Extract message
  python cli.py extract -i stego.png -p

  # Check image capacity
  python cli.py capacity -i image.png --bits 2

  # Analyze stego image quality
  python cli.py analyze -o cover.png -s stego.png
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
    embed_parser.add_argument('-o', '--output', required=True, type=validate_output_path,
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
    
    # Analyze command
    analyze_parser = subparsers.add_parser('analyze', help='Analyze stego image quality')
    analyze_parser.add_argument('-o', '--original', required=True, type=validate_image_file,
                               help='Original cover image')
    analyze_parser.add_argument('-s', '--stego', required=True, type=validate_image_file,
                               help='Stego image')
    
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
        elif args.command == 'analyze':
            return analyze_command(args)
        else:
            parser.print_help()
            return 1
            
    except KeyboardInterrupt:
        print("\nOperation cancelled by user.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
