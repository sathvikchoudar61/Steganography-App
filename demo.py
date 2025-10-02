#!/usr/bin/env python3
"""
Demo Script for Steganography Application
Demonstrates all features with practical examples
"""

import os
import sys
from pathlib import Path
from PIL import Image
import numpy as np
from steg_lsb import LSBSteganography, SteganographyError


def create_demo_images():
    """Create sample images for demonstration"""
    demo_dir = Path("demo_images")
    demo_dir.mkdir(exist_ok=True)
    
    print("Creating demo images...")
    
    # 1. Landscape image (blue sky, green ground)
    landscape = np.zeros((400, 600, 3), dtype=np.uint8)
    landscape[:200, :, :] = [135, 206, 235]  # Sky blue
    landscape[200:, :, :] = [34, 139, 34]    # Forest green
    
    # Add some texture
    noise = np.random.randint(-20, 20, landscape.shape)
    landscape = np.clip(landscape.astype(int) + noise, 0, 255).astype(np.uint8)
    
    landscape_img = Image.fromarray(landscape)
    landscape_path = demo_dir / "landscape.png"
    landscape_img.save(landscape_path)
    
    # 2. Portrait-style image (gradient)
    portrait = np.zeros((500, 400, 3), dtype=np.uint8)
    for i in range(500):
        for j in range(400):
            portrait[i, j, 0] = int(255 * (i / 500))  # Red gradient
            portrait[i, j, 1] = int(255 * (j / 400))  # Green gradient
            portrait[i, j, 2] = int(255 * ((i + j) / 900))  # Blue gradient
    
    portrait_img = Image.fromarray(portrait)
    portrait_path = demo_dir / "portrait.png"
    portrait_img.save(portrait_path)
    
    # 3. Document-style image (white background with text-like patterns)
    document = np.ones((600, 800, 3), dtype=np.uint8) * 255
    
    # Add some "text" lines
    for y in range(50, 550, 30):
        # Random line length and position
        start_x = np.random.randint(50, 100)
        end_x = np.random.randint(600, 750)
        line_height = np.random.randint(2, 4)
        
        document[y:y+line_height, start_x:end_x, :] = [50, 50, 50]
        
        # Add some "words" (small rectangles)
        for x in range(start_x, end_x - 20, np.random.randint(40, 80)):
            word_width = np.random.randint(15, 40)
            document[y:y+line_height, x:x+word_width, :] = [0, 0, 0]
    
    document_img = Image.fromarray(document)
    document_path = demo_dir / "document.png"
    document_img.save(document_path)
    
    return {
        'landscape': str(landscape_path),
        'portrait': str(portrait_path),
        'document': str(document_path)
    }


def demo_basic_usage():
    """Demonstrate basic embedding and extraction"""
    print("\n" + "="*50)
    print("BASIC USAGE DEMONSTRATION")
    print("="*50)
    
    # Create demo images
    demo_images = create_demo_images()
    
    # Test with landscape image
    cover_image = demo_images['landscape']
    secret_message = "This is a secret message hidden in the landscape image!"
    
    print(f"Cover image: {cover_image}")
    print(f"Secret message: '{secret_message}'")
    
    # Initialize steganography
    steg = LSBSteganography(bits_per_channel=1)
    
    # Check capacity
    capacity = steg.calculate_capacity(cover_image)
    print(f"Image capacity: {capacity} bytes")
    print(f"Message size: {len(secret_message.encode('utf-8'))} bytes")
    
    # Embed message
    stego_image = "demo_stego_basic.png"
    print(f"\nEmbedding message into {stego_image}...")
    
    try:
        steg.embed_text(cover_image, secret_message, stego_image)
        print("✓ Message embedded successfully!")
        
        # Extract message
        print("Extracting message...")
        extracted_message = steg.extract_text(stego_image)
        print(f"Extracted message: '{extracted_message}'")
        
        # Verify
        if extracted_message == secret_message:
            print("✓ Extraction successful - messages match!")
        else:
            print("✗ Extraction failed - messages don't match!")
            
        # Analyze quality
        analysis = steg.analyze_image(cover_image, stego_image)
        print(f"\nImage Quality Analysis:")
        print(f"  PSNR: {analysis['psnr']:.2f} dB")
        print(f"  SSIM: {analysis['ssim']:.4f}")
        print(f"  MSE:  {analysis['mse']:.2f}")
        
    except SteganographyError as e:
        print(f"✗ Error: {e}")


def demo_password_protection():
    """Demonstrate password protection feature"""
    print("\n" + "="*50)
    print("PASSWORD PROTECTION DEMONSTRATION")
    print("="*50)
    
    demo_images = create_demo_images()
    cover_image = demo_images['portrait']
    secret_message = "This message is protected with a password!"
    password = "MySecretPassword123"
    
    print(f"Cover image: {cover_image}")
    print(f"Secret message: '{secret_message}'")
    print(f"Password: '{password}'")
    
    steg = LSBSteganography(bits_per_channel=1)
    stego_image = "demo_stego_password.png"
    
    try:
        # Embed with password
        print(f"\nEmbedding message with password protection...")
        steg.embed_text(cover_image, secret_message, stego_image, 
                       password=password, compress=True)
        print("✓ Message embedded with password protection!")
        
        # Try to extract without password (should fail)
        print("\nTrying to extract without password...")
        try:
            extracted = steg.extract_text(stego_image)
            print("✗ Unexpected success - this should have failed!")
        except SteganographyError as e:
            print(f"✓ Extraction correctly failed: {e}")
        
        # Extract with correct password
        print("\nExtracting with correct password...")
        extracted_message = steg.extract_text(stego_image, password=password)
        print(f"Extracted message: '{extracted_message}'")
        
        if extracted_message == secret_message:
            print("✓ Password protection working correctly!")
        else:
            print("✗ Password protection failed!")
            
        # Try with wrong password
        print("\nTrying with wrong password...")
        try:
            extracted = steg.extract_text(stego_image, password="WrongPassword")
            print("✗ Unexpected success with wrong password!")
        except SteganographyError as e:
            print(f"✓ Correctly rejected wrong password: {e}")
            
    except SteganographyError as e:
        print(f"✗ Error: {e}")


def demo_different_bit_depths():
    """Demonstrate different bit depths and their trade-offs"""
    print("\n" + "="*50)
    print("BIT DEPTH COMPARISON DEMONSTRATION")
    print("="*50)
    
    demo_images = create_demo_images()
    cover_image = demo_images['document']
    secret_message = "Testing different bit depths for capacity vs quality trade-off analysis."
    
    print(f"Cover image: {cover_image}")
    print(f"Secret message: '{secret_message}'")
    print(f"Message size: {len(secret_message.encode('utf-8'))} bytes")
    
    results = []
    
    for bits in [1, 2, 3]:
        print(f"\n--- Testing {bits} bit(s) per channel ---")
        
        steg = LSBSteganography(bits_per_channel=bits)
        stego_image = f"demo_stego_{bits}bit.png"
        
        try:
            # Check capacity
            capacity = steg.calculate_capacity(cover_image)
            print(f"Capacity: {capacity} bytes")
            
            # Embed message
            steg.embed_text(cover_image, secret_message, stego_image)
            
            # Extract and verify
            extracted = steg.extract_text(stego_image)
            is_correct = extracted == secret_message
            print(f"Extraction: {'✓ Success' if is_correct else '✗ Failed'}")
            
            # Analyze quality
            analysis = steg.analyze_image(cover_image, stego_image)
            
            results.append({
                'bits': bits,
                'capacity': capacity,
                'psnr': analysis['psnr'],
                'ssim': analysis['ssim'],
                'mse': analysis['mse'],
                'correct': is_correct
            })
            
            print(f"PSNR: {analysis['psnr']:.2f} dB")
            print(f"SSIM: {analysis['ssim']:.4f}")
            
        except SteganographyError as e:
            print(f"✗ Error: {e}")
    
    # Summary
    print(f"\n--- SUMMARY ---")
    print(f"{'Bits':<5} {'Capacity':<10} {'PSNR':<8} {'SSIM':<8} {'Quality'}")
    print("-" * 45)
    
    for result in results:
        if result['psnr'] > 40:
            quality = "Excellent"
        elif result['psnr'] > 30:
            quality = "Good"
        elif result['psnr'] > 20:
            quality = "Fair"
        else:
            quality = "Poor"
            
        print(f"{result['bits']:<5} {result['capacity']:<10} "
              f"{result['psnr']:<8.2f} {result['ssim']:<8.4f} {quality}")


def demo_compression_benefits():
    """Demonstrate compression benefits for longer messages"""
    print("\n" + "="*50)
    print("COMPRESSION BENEFITS DEMONSTRATION")
    print("="*50)
    
    demo_images = create_demo_images()
    cover_image = demo_images['landscape']
    
    # Create a repetitive message that should compress well
    base_message = "This is a repetitive message that should compress very well! "
    long_message = base_message * 20  # Repeat 20 times
    
    print(f"Cover image: {cover_image}")
    print(f"Message length: {len(long_message)} characters")
    print(f"Message size: {len(long_message.encode('utf-8'))} bytes")
    
    steg = LSBSteganography(bits_per_channel=2)  # Use 2 bits for more capacity
    capacity = steg.calculate_capacity(cover_image)
    print(f"Image capacity: {capacity} bytes")
    
    # Test without compression
    print(f"\n--- Without Compression ---")
    try:
        stego_no_comp = "demo_stego_no_compression.png"
        steg.embed_text(cover_image, long_message, stego_no_comp, compress=False)
        
        extracted = steg.extract_text(stego_no_comp)
        is_correct = extracted == long_message
        print(f"Result: {'✓ Success' if is_correct else '✗ Failed'}")
        
        file_size = os.path.getsize(stego_no_comp)
        print(f"Stego file size: {file_size} bytes")
        
    except SteganographyError as e:
        print(f"✗ Failed without compression: {e}")
    
    # Test with compression
    print(f"\n--- With Compression ---")
    try:
        stego_comp = "demo_stego_with_compression.png"
        steg.embed_text(cover_image, long_message, stego_comp, compress=True)
        
        extracted = steg.extract_text(stego_comp)
        is_correct = extracted == long_message
        print(f"Result: {'✓ Success' if is_correct else '✗ Failed'}")
        
        file_size = os.path.getsize(stego_comp)
        print(f"Stego file size: {file_size} bytes")
        
        # Analyze the difference
        if os.path.exists("demo_stego_no_compression.png"):
            analysis = steg.analyze_image("demo_stego_no_compression.png", stego_comp)
            print(f"Quality difference (PSNR): {analysis['psnr']:.2f} dB")
        
    except SteganographyError as e:
        print(f"✗ Failed with compression: {e}")


def demo_capacity_limits():
    """Demonstrate capacity limits and error handling"""
    print("\n" + "="*50)
    print("CAPACITY LIMITS DEMONSTRATION")
    print("="*50)
    
    demo_images = create_demo_images()
    cover_image = demo_images['portrait']
    
    steg = LSBSteganography(bits_per_channel=1)
    capacity = steg.calculate_capacity(cover_image)
    
    print(f"Cover image: {cover_image}")
    print(f"Image capacity: {capacity} bytes")
    
    # Test messages of different sizes
    test_cases = [
        ("Small message", "Hello!"),
        ("Medium message", "A" * (capacity // 2)),
        ("Maximum message", "B" * (capacity - 10)),  # Just under limit
        ("Too large message", "C" * (capacity + 100))  # Over limit
    ]
    
    for test_name, message in test_cases:
        print(f"\n--- {test_name} ---")
        print(f"Message size: {len(message.encode('utf-8'))} bytes")
        
        stego_image = f"demo_stego_capacity_{test_name.replace(' ', '_').lower()}.png"
        
        try:
            steg.embed_text(cover_image, message, stego_image)
            
            # Verify extraction
            extracted = steg.extract_text(stego_image)
            is_correct = extracted == message
            print(f"Result: {'✓ Success' if is_correct else '✗ Failed'}")
            
            if is_correct:
                usage_percent = (len(message.encode('utf-8')) / capacity) * 100
                print(f"Capacity usage: {usage_percent:.1f}%")
            
        except SteganographyError as e:
            print(f"✗ Expected failure: {e}")


def demo_file_format_comparison():
    """Demonstrate the importance of lossless formats"""
    print("\n" + "="*50)
    print("FILE FORMAT COMPARISON DEMONSTRATION")
    print("="*50)
    
    demo_images = create_demo_images()
    cover_image = demo_images['landscape']
    secret_message = "This message tests different image formats."
    
    print(f"Original cover image: {cover_image}")
    print(f"Secret message: '{secret_message}'")
    
    steg = LSBSteganography(bits_per_channel=1)
    
    # Test PNG (lossless)
    print(f"\n--- PNG Format (Lossless) ---")
    try:
        stego_png = "demo_stego_format.png"
        steg.embed_text(cover_image, secret_message, stego_png)
        
        extracted = steg.extract_text(stego_png)
        print(f"Extraction: {'✓ Success' if extracted == secret_message else '✗ Failed'}")
        print(f"Extracted: '{extracted[:50]}{'...' if len(extracted) > 50 else ''}'")
        
    except SteganographyError as e:
        print(f"✗ Error: {e}")
    
    # Convert to JPEG and try to extract (should fail)
    print(f"\n--- JPEG Format (Lossy) ---")
    try:
        # Convert stego PNG to JPEG
        with Image.open("demo_stego_format.png") as img:
            jpeg_path = "demo_stego_format.jpg"
            img.save(jpeg_path, "JPEG", quality=95)
        
        print("Converted PNG stego image to JPEG...")
        
        # Try to extract from JPEG
        extracted = steg.extract_text(jpeg_path)
        print(f"Extraction: {'✓ Success' if extracted == secret_message else '✗ Failed'}")
        print(f"Extracted: '{extracted[:50]}{'...' if len(extracted) > 50 else ''}'")
        
    except SteganographyError as e:
        print(f"✗ Expected failure: {e}")
    except Exception as e:
        print(f"✗ Error: {e}")
    
    print("\nConclusion: Always use lossless formats (PNG, BMP) for steganography!")


def cleanup_demo_files():
    """Clean up demo files"""
    demo_files = [
        "demo_stego_basic.png",
        "demo_stego_password.png",
        "demo_stego_1bit.png",
        "demo_stego_2bit.png",
        "demo_stego_3bit.png",
        "demo_stego_no_compression.png",
        "demo_stego_with_compression.png",
        "demo_stego_capacity_small_message.png",
        "demo_stego_capacity_medium_message.png",
        "demo_stego_capacity_maximum_message.png",
        "demo_stego_capacity_too_large_message.png",
        "demo_stego_format.png",
        "demo_stego_format.jpg"
    ]
    
    print(f"\nCleaning up demo files...")
    cleaned = 0
    for file in demo_files:
        if os.path.exists(file):
            os.remove(file)
            cleaned += 1
    
    print(f"Cleaned up {cleaned} demo files.")


def main():
    """Run all demonstrations"""
    print("STEGANOGRAPHY APPLICATION DEMONSTRATION")
    print("=" * 50)
    print("This demo will showcase all features of the steganography application.")
    print("Demo images will be created automatically.")
    
    try:
        # Run all demos
        demo_basic_usage()
        demo_password_protection()
        demo_different_bit_depths()
        demo_compression_benefits()
        demo_capacity_limits()
        demo_file_format_comparison()
        
        print("\n" + "="*50)
        print("DEMONSTRATION COMPLETE!")
        print("="*50)
        print("Key takeaways:")
        print("1. LSB steganography successfully hides messages in images")
        print("2. Password protection adds security layer")
        print("3. Higher bit depths increase capacity but reduce quality")
        print("4. Compression helps with repetitive/long messages")
        print("5. Lossless formats (PNG, BMP) are essential")
        print("6. Always consider capacity limits")
        
    except KeyboardInterrupt:
        print("\nDemo interrupted by user.")
    except Exception as e:
        print(f"\nDemo error: {e}")
    finally:
        # Ask user if they want to keep demo files
        try:
            keep_files = input("\nKeep demo files? (y/N): ").lower().startswith('y')
            if not keep_files:
                cleanup_demo_files()
        except KeyboardInterrupt:
            cleanup_demo_files()


if __name__ == "__main__":
    main()
