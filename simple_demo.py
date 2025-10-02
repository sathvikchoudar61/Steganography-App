#!/usr/bin/env python3
"""
Simple Steganography Demo - Works without heavy dependencies
Demonstrates basic LSB steganography functionality
"""

import os
import struct
import zlib
from PIL import Image


class SimpleLSBSteganography:
    """Simplified LSB steganography for demonstration"""
    
    def __init__(self, bits_per_channel=1):
        self.bits_per_channel = bits_per_channel
        self.bit_mask = (1 << bits_per_channel) - 1
        self.clear_mask = 255 - self.bit_mask
    
    def calculate_capacity(self, image_path):
        """Calculate maximum capacity in bytes"""
        with Image.open(image_path) as img:
            if img.mode not in ['RGB', 'RGBA']:
                img = img.convert('RGB')
            
            width, height = img.size
            channels = 3  # RGB
            
            total_bits = width * height * channels * self.bits_per_channel
            header_bits = 32 * 8  # 32 byte header
            
            if total_bits <= header_bits:
                return 0
            
            available_bits = total_bits - header_bits
            return available_bits // 8
    
    def _bytes_to_bits(self, data):
        """Convert bytes to bit string"""
        return ''.join(format(byte, '08b') for byte in data)
    
    def _bits_to_bytes(self, bits):
        """Convert bit string to bytes"""
        # Pad to multiple of 8
        while len(bits) % 8 != 0:
            bits += '0'
        
        result = bytearray()
        for i in range(0, len(bits), 8):
            byte_bits = bits[i:i+8]
            result.append(int(byte_bits, 2))
        
        return bytes(result)
    
    def _create_header(self, payload_size):
        """Create simple header"""
        header = bytearray(32)
        header[0:4] = b'STEG'  # Magic bytes
        header[4:8] = struct.pack('>I', payload_size)  # Payload size
        return bytes(header)
    
    def _parse_header(self, header_bytes):
        """Parse header to get payload size"""
        if len(header_bytes) != 32:
            raise ValueError("Invalid header size")
        
        if header_bytes[0:4] != b'STEG':
            raise ValueError("Invalid magic bytes - no hidden data found")
        
        payload_size = struct.unpack('>I', header_bytes[4:8])[0]
        return payload_size
    
    def embed_text(self, cover_image_path, text, output_path):
        """Embed text into cover image"""
        # Load cover image
        with Image.open(cover_image_path) as img:
            if img.mode not in ['RGB', 'RGBA']:
                img = img.convert('RGB')
            
            # Check capacity
            capacity = self.calculate_capacity(cover_image_path)
            text_bytes = text.encode('utf-8')
            
            if len(text_bytes) > capacity:
                raise ValueError(f"Text too large. Max capacity: {capacity} bytes")
            
            # Create header and combine with data
            header = self._create_header(len(text_bytes))
            full_data = header + text_bytes
            
            # Convert to bits
            bits = self._bytes_to_bits(full_data)
            
            # Get pixel data
            pixels = list(img.getdata())
            flat_pixels = []
            for pixel in pixels:
                flat_pixels.extend(pixel[:3])  # Only RGB channels
            
            # Embed bits
            for i, bit in enumerate(bits):
                if i >= len(flat_pixels):
                    break
                
                # Clear LSB and set new bit
                flat_pixels[i] = (flat_pixels[i] & self.clear_mask) | int(bit)
            
            # Reconstruct image
            new_pixels = []
            for i in range(0, len(flat_pixels), 3):
                new_pixels.append((flat_pixels[i], flat_pixels[i+1], flat_pixels[i+2]))
            
            # Create new image
            new_img = Image.new('RGB', img.size)
            new_img.putdata(new_pixels)
            new_img.save(output_path, 'PNG')
    
    def extract_text(self, stego_image_path):
        """Extract text from stego image"""
        with Image.open(stego_image_path) as img:
            if img.mode not in ['RGB', 'RGBA']:
                img = img.convert('RGB')
            
            # Get pixel data
            pixels = list(img.getdata())
            flat_pixels = []
            for pixel in pixels:
                flat_pixels.extend(pixel[:3])  # Only RGB channels
            
            # Extract header bits
            header_bits = 32 * 8
            header_bit_string = ''
            
            for i in range(header_bits):
                if i < len(flat_pixels):
                    lsb = flat_pixels[i] & self.bit_mask
                    header_bit_string += str(lsb)
            
            # Parse header
            header_bytes = self._bits_to_bytes(header_bit_string)
            payload_size = self._parse_header(header_bytes)
            
            # Extract payload bits
            payload_bits = payload_size * 8
            total_bits_needed = header_bits + payload_bits
            
            payload_bit_string = ''
            for i in range(header_bits, total_bits_needed):
                if i < len(flat_pixels):
                    lsb = flat_pixels[i] & self.bit_mask
                    payload_bit_string += str(lsb)
            
            # Convert to bytes and then text
            payload_bytes = self._bits_to_bytes(payload_bit_string)
            text = payload_bytes[:payload_size].decode('utf-8')
            
            return text


def create_test_image():
    """Create a simple test image"""
    # Create a blue gradient image
    img = Image.new('RGB', (200, 200))
    pixels = []
    
    for y in range(200):
        for x in range(200):
            # Blue gradient
            blue = int(255 * (x + y) / 400)
            pixels.append((0, 50, blue))
    
    img.putdata(pixels)
    img.save('test_cover.png')
    return 'test_cover.png'


def main():
    """Run simple steganography demonstration"""
    print("=" * 50)
    print("SIMPLE STEGANOGRAPHY DEMONSTRATION")
    print("=" * 50)
    
    try:
        # Create test image
        print("Creating test image...")
        cover_image = create_test_image()
        print(f"✓ Created: {cover_image}")
        
        # Initialize steganography
        steg = SimpleLSBSteganography(bits_per_channel=1)
        
        # Check capacity
        capacity = steg.calculate_capacity(cover_image)
        print(f"✓ Image capacity: {capacity} bytes")
        
        # Test message
        secret_message = "This is a secret message hidden using LSB steganography!"
        print(f"✓ Secret message: '{secret_message}'")
        print(f"✓ Message size: {len(secret_message.encode('utf-8'))} bytes")
        
        # Embed message
        print("\nEmbedding message...")
        stego_image = 'test_stego.png'
        steg.embed_text(cover_image, secret_message, stego_image)
        print(f"✓ Message embedded in: {stego_image}")
        
        # Extract message
        print("\nExtracting message...")
        extracted_message = steg.extract_text(stego_image)
        print(f"✓ Extracted message: '{extracted_message}'")
        
        # Verify
        if extracted_message == secret_message:
            print("\n🎉 SUCCESS! Messages match perfectly!")
        else:
            print("\n❌ FAILED! Messages don't match!")
        
        # Show file sizes
        original_size = os.path.getsize(cover_image)
        stego_size = os.path.getsize(stego_image)
        print(f"\n📊 File sizes:")
        print(f"   Original: {original_size:,} bytes")
        print(f"   Stego:    {stego_size:,} bytes")
        print(f"   Difference: {stego_size - original_size:,} bytes")
        
        # Calculate simple quality metric
        with Image.open(cover_image) as orig, Image.open(stego_image) as stego:
            orig_pixels = list(orig.getdata())
            stego_pixels = list(stego.getdata())
            
            differences = 0
            total_pixels = len(orig_pixels)
            
            for i in range(total_pixels):
                if orig_pixels[i] != stego_pixels[i]:
                    differences += 1
            
            change_percentage = (differences / total_pixels) * 100
            print(f"   Pixels changed: {differences:,} out of {total_pixels:,} ({change_percentage:.2f}%)")
        
        print("\n" + "=" * 50)
        print("DEMONSTRATION COMPLETE!")
        print("=" * 50)
        print("Key takeaways:")
        print("• LSB steganography successfully hides data in images")
        print("• Changes are minimal and barely perceptible")
        print("• File size remains almost identical")
        print("• Data can be perfectly recovered")
        print("• This demonstrates the basic principles")
        
        # Cleanup option
        cleanup = input("\nClean up test files? (y/N): ").lower().strip()
        if cleanup.startswith('y'):
            os.remove(cover_image)
            os.remove(stego_image)
            print("✓ Test files cleaned up")
        else:
            print(f"✓ Test files preserved: {cover_image}, {stego_image}")
    
    except Exception as e:
        print(f"\n❌ Error: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())
