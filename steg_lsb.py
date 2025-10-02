"""
Core Steganography Library using LSB (Least Significant Bit) manipulation
Supports text hiding in PNG/BMP images with optional encryption and compression
"""

import os
import struct
import zlib
from typing import Optional, Tuple, Union
from PIL import Image
import numpy as np
from Crypto.Cipher import AES
from Crypto.Protocol.KDF import PBKDF2
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad, unpad


class SteganographyError(Exception):
    """Custom exception for steganography operations"""
    pass


class LSBSteganography:
    """
    LSB Steganography implementation for hiding text in images
    """
    
    MAGIC_BYTES = b'STEG'
    VERSION = 1
    HEADER_SIZE = 32  # bytes
    
    # Flags
    FLAG_COMPRESSED = 0x01
    FLAG_ENCRYPTED = 0x02
    
    def __init__(self, bits_per_channel: int = 1):
        """
        Initialize LSB steganography
        
        Args:
            bits_per_channel: Number of LSBs to use per color channel (1-3)
        """
        if bits_per_channel not in [1, 2, 3]:
            raise ValueError("bits_per_channel must be 1, 2, or 3")
        
        self.bits_per_channel = bits_per_channel
        self.bit_mask = (1 << bits_per_channel) - 1
        self.clear_mask = 255 - self.bit_mask
    
    def calculate_capacity(self, image_path: str) -> int:
        """
        Calculate maximum capacity for text storage in bytes
        
        Args:
            image_path: Path to cover image
            
        Returns:
            Maximum capacity in bytes
        """
        try:
            with Image.open(image_path) as img:
                if img.mode not in ['RGB', 'RGBA']:
                    img = img.convert('RGB')
                
                width, height = img.size
                channels = len(img.getbands())
                
                # Total bits available for data (excluding header)
                total_bits = width * height * channels * self.bits_per_channel
                header_bits = self.HEADER_SIZE * 8
                
                if total_bits <= header_bits:
                    return 0
                
                available_bits = total_bits - header_bits
                return available_bits // 8
                
        except Exception as e:
            raise SteganographyError(f"Error calculating capacity: {e}")
    
    def _create_header(self, payload_size: int, flags: int = 0) -> bytes:
        """
        Create header with metadata
        
        Format:
        - Magic bytes (4 bytes): 'STEG'
        - Version (1 byte): version number
        - Flags (1 byte): compression/encryption flags
        - Payload size (4 bytes): size of hidden data
        - Salt (16 bytes): for encryption (if encrypted)
        - Reserved (6 bytes): for future use
        """
        header = bytearray(self.HEADER_SIZE)
        
        # Magic bytes
        header[0:4] = self.MAGIC_BYTES
        
        # Version
        header[4] = self.VERSION
        
        # Flags
        header[5] = flags
        
        # Payload size (4 bytes, big-endian)
        header[6:10] = struct.pack('>I', payload_size)
        
        # Salt (16 bytes) - will be filled if encryption is used
        # Reserved bytes remain zero
        
        return bytes(header)
    
    def _parse_header(self, header_bytes: bytes) -> Tuple[int, int, bytes]:
        """
        Parse header to extract metadata
        
        Returns:
            Tuple of (payload_size, flags, salt)
        """
        if len(header_bytes) != self.HEADER_SIZE:
            raise SteganographyError("Invalid header size")
        
        # Check magic bytes
        if header_bytes[0:4] != self.MAGIC_BYTES:
            raise SteganographyError("Invalid magic bytes - no hidden data found")
        
        # Check version
        version = header_bytes[4]
        if version != self.VERSION:
            raise SteganographyError(f"Unsupported version: {version}")
        
        # Extract flags and payload size
        flags = header_bytes[5]
        payload_size = struct.unpack('>I', header_bytes[6:10])[0]
        salt = header_bytes[10:26]
        
        return payload_size, flags, salt
    
    def _prepare_data(self, text: str, password: Optional[str] = None, 
                     compress: bool = True) -> Tuple[bytes, int]:
        """
        Prepare text data for embedding (compression + encryption)
        
        Returns:
            Tuple of (prepared_data, flags)
        """
        # Convert text to bytes
        data = text.encode('utf-8')
        flags = 0
        
        # Compression
        if compress:
            compressed = zlib.compress(data, level=9)
            if len(compressed) < len(data):
                data = compressed
                flags |= self.FLAG_COMPRESSED
        
        # Encryption
        if password:
            # Generate salt
            salt = get_random_bytes(16)
            
            # Derive key from password
            key = PBKDF2(password, salt, 32, count=100000)
            
            # Encrypt data
            cipher = AES.new(key, AES.MODE_CBC)
            iv = cipher.iv
            encrypted_data = cipher.encrypt(pad(data, AES.block_size))
            
            # Prepend IV to encrypted data
            data = iv + encrypted_data
            flags |= self.FLAG_ENCRYPTED
            
            # Store salt in header (will be set when creating header)
            self._encryption_salt = salt
        
        return data, flags
    
    def _bits_to_bytes(self, bits: str) -> bytes:
        """Convert bit string to bytes"""
        # Pad to multiple of 8
        while len(bits) % 8 != 0:
            bits += '0'
        
        bytes_data = bytearray()
        for i in range(0, len(bits), 8):
            byte_bits = bits[i:i+8]
            bytes_data.append(int(byte_bits, 2))
        
        return bytes(bytes_data)
    
    def _bytes_to_bits(self, data: bytes) -> str:
        """Convert bytes to bit string"""
        return ''.join(format(byte, '08b') for byte in data)
    
    def _embed_bits_in_pixels(self, pixels: np.ndarray, bits: str) -> np.ndarray:
        """Embed bits into pixel LSBs"""
        flat_pixels = pixels.flatten()
        
        for i, bit in enumerate(bits):
            if i >= len(flat_pixels):
                break
            
            # Clear LSBs and set new bit
            flat_pixels[i] = (flat_pixels[i] & self.clear_mask) | (int(bit) << (self.bits_per_channel - 1))
        
        return flat_pixels.reshape(pixels.shape)
    
    def _extract_bits_from_pixels(self, pixels: np.ndarray, num_bits: int) -> str:
        """Extract bits from pixel LSBs"""
        flat_pixels = pixels.flatten()
        bits = []
        
        for i in range(min(num_bits, len(flat_pixels))):
            # Extract LSBs
            lsb = (flat_pixels[i] & self.bit_mask) >> (self.bits_per_channel - 1)
            bits.append(str(lsb))
        
        return ''.join(bits)
    
    def embed_text(self, cover_image_path: str, text: str, output_path: str, 
                   password: Optional[str] = None, compress: bool = True) -> None:
        """
        Embed text into cover image
        
        Args:
            cover_image_path: Path to cover image
            text: Text to hide
            output_path: Path for output stego image
            password: Optional password for encryption
            compress: Whether to compress the text
        """
        try:
            # Load and validate cover image
            with Image.open(cover_image_path) as img:
                if img.mode not in ['RGB', 'RGBA']:
                    img = img.convert('RGB')
                
                # Check capacity
                max_capacity = self.calculate_capacity(cover_image_path)
                if len(text.encode('utf-8')) > max_capacity:
                    raise SteganographyError(
                        f"Text too large. Max capacity: {max_capacity} bytes, "
                        f"text size: {len(text.encode('utf-8'))} bytes"
                    )
                
                # Prepare data
                data, flags = self._prepare_data(text, password, compress)
                
                # Create header
                header = bytearray(self._create_header(len(data), flags))
                
                # Add salt to header if encrypted
                if password and hasattr(self, '_encryption_salt'):
                    header[10:26] = self._encryption_salt
                
                # Combine header and data
                full_data = bytes(header) + data
                
                # Convert to bits
                bits = self._bytes_to_bits(full_data)
                
                # Get pixel array
                pixels = np.array(img)
                
                # Embed bits
                stego_pixels = self._embed_bits_in_pixels(pixels, bits)
                
                # Create and save stego image
                stego_image = Image.fromarray(stego_pixels.astype('uint8'))
                stego_image.save(output_path, format='PNG', optimize=False)
                
        except Exception as e:
            raise SteganographyError(f"Error embedding text: {e}")
    
    def extract_text(self, stego_image_path: str, 
                    password: Optional[str] = None) -> str:
        """
        Extract hidden text from stego image
        
        Args:
            stego_image_path: Path to stego image
            password: Password for decryption (if encrypted)
            
        Returns:
            Extracted text
        """
        try:
            # Load stego image
            with Image.open(stego_image_path) as img:
                if img.mode not in ['RGB', 'RGBA']:
                    img = img.convert('RGB')
                
                pixels = np.array(img)
                
                # Extract header bits
                header_bits = self.HEADER_SIZE * 8
                header_bit_string = self._extract_bits_from_pixels(pixels, header_bits)
                header_bytes = self._bits_to_bytes(header_bit_string)
                
                # Parse header
                payload_size, flags, salt = self._parse_header(header_bytes)
                
                # Extract payload bits
                payload_bits = payload_size * 8
                total_bits_needed = header_bits + payload_bits
                
                all_bits = self._extract_bits_from_pixels(pixels, total_bits_needed)
                payload_bit_string = all_bits[header_bits:]
                payload_bytes = self._bits_to_bytes(payload_bit_string)
                
                # Process payload
                data = payload_bytes[:payload_size]
                
                # Decrypt if needed
                if flags & self.FLAG_ENCRYPTED:
                    if not password:
                        raise SteganographyError("Password required for encrypted data")
                    
                    # Derive key
                    key = PBKDF2(password, salt, 32, count=100000)
                    
                    # Extract IV and encrypted data
                    iv = data[:16]
                    encrypted_data = data[16:]
                    
                    # Decrypt
                    cipher = AES.new(key, AES.MODE_CBC, iv)
                    try:
                        data = unpad(cipher.decrypt(encrypted_data), AES.block_size)
                    except ValueError:
                        raise SteganographyError("Invalid password or corrupted data")
                
                # Decompress if needed
                if flags & self.FLAG_COMPRESSED:
                    data = zlib.decompress(data)
                
                # Convert to text
                text = data.decode('utf-8')
                return text
                
        except Exception as e:
            raise SteganographyError(f"Error extracting text: {e}")
    
    def analyze_image(self, original_path: str, stego_path: str) -> dict:
        """
        Analyze differences between original and stego images
        
        Returns:
            Dictionary with analysis results
        """
        try:
            from skimage.metrics import peak_signal_noise_ratio, structural_similarity
            
            # Load images
            with Image.open(original_path) as orig_img:
                orig_img = orig_img.convert('RGB')
                orig_array = np.array(orig_img)
            
            with Image.open(stego_path) as stego_img:
                stego_img = stego_img.convert('RGB')
                stego_array = np.array(stego_img)
            
            # Calculate PSNR
            psnr = peak_signal_noise_ratio(orig_array, stego_array)
            
            # Calculate SSIM
            ssim = structural_similarity(orig_array, stego_array, 
                                       channel_axis=2, data_range=255)
            
            # Calculate MSE
            mse = np.mean((orig_array - stego_array) ** 2)
            
            # Calculate capacity used
            capacity = self.calculate_capacity(original_path)
            
            return {
                'psnr': psnr,
                'ssim': ssim,
                'mse': mse,
                'capacity_bytes': capacity,
                'bits_per_channel': self.bits_per_channel
            }
            
        except Exception as e:
            raise SteganographyError(f"Error analyzing images: {e}")


def demo():
    """Simple demo of the steganography functionality"""
    print("LSB Steganography Demo")
    print("=" * 30)
    
    # Create a simple test image
    test_img = Image.new('RGB', (100, 100), color='blue')
    test_img.save('test_cover.png')
    
    # Initialize steganography
    steg = LSBSteganography(bits_per_channel=1)
    
    # Test message
    secret_message = "This is a secret message hidden in the image!"
    print(f"Original message: {secret_message}")
    
    # Calculate capacity
    capacity = steg.calculate_capacity('test_cover.png')
    print(f"Image capacity: {capacity} bytes")
    
    # Embed message
    try:
        steg.embed_text('test_cover.png', secret_message, 'test_stego.png', 
                       password='mypassword', compress=True)
        print("Message embedded successfully!")
        
        # Extract message
        extracted = steg.extract_text('test_stego.png', password='mypassword')
        print(f"Extracted message: {extracted}")
        
        # Verify
        if extracted == secret_message:
            print("✓ Extraction successful!")
        else:
            print("✗ Extraction failed!")
            
        # Analyze
        analysis = steg.analyze_image('test_cover.png', 'test_stego.png')
        print(f"PSNR: {analysis['psnr']:.2f} dB")
        print(f"SSIM: {analysis['ssim']:.4f}")
        
    except SteganographyError as e:
        print(f"Error: {e}")
    
    # Cleanup
    for file in ['test_cover.png', 'test_stego.png']:
        if os.path.exists(file):
            os.remove(file)


if __name__ == "__main__":
    demo()
