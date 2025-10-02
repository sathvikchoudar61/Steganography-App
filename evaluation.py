#!/usr/bin/env python3
"""
Evaluation and Analysis Module for LSB Steganography
Generates comprehensive analysis including PSNR, SSIM, histograms, and capacity tests
"""

import os
import numpy as np
import matplotlib.pyplot as plt
from PIL import Image
import seaborn as sns
from skimage.metrics import peak_signal_noise_ratio, structural_similarity
from steg_lsb import LSBSteganography, SteganographyError
import time
import json
from pathlib import Path


class SteganographyEvaluator:
    """Comprehensive evaluation suite for steganography methods"""
    
    def __init__(self, output_dir: str = "evaluation_results"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # Configure matplotlib for better plots
        plt.style.use('seaborn-v0_8')
        sns.set_palette("husl")
    
    def create_test_images(self):
        """Create various test images for evaluation"""
        test_images_dir = self.output_dir / "test_images"
        test_images_dir.mkdir(exist_ok=True)
        
        images = {}
        
        # 1. Solid color image
        solid = Image.new('RGB', (512, 512), color='blue')
        solid_path = test_images_dir / "solid_blue.png"
        solid.save(solid_path)
        images['solid'] = str(solid_path)
        
        # 2. Gradient image
        gradient = np.zeros((512, 512, 3), dtype=np.uint8)
        for i in range(512):
            gradient[i, :, 0] = int(255 * i / 511)  # Red gradient
            gradient[:, i, 1] = int(255 * i / 511)  # Green gradient
        gradient[:, :, 2] = 128  # Constant blue
        
        gradient_img = Image.fromarray(gradient)
        gradient_path = test_images_dir / "gradient.png"
        gradient_img.save(gradient_path)
        images['gradient'] = str(gradient_path)
        
        # 3. Noise image
        noise = np.random.randint(0, 256, (512, 512, 3), dtype=np.uint8)
        noise_img = Image.fromarray(noise)
        noise_path = test_images_dir / "noise.png"
        noise_img.save(noise_path)
        images['noise'] = str(noise_path)
        
        # 4. Checkerboard pattern
        checkerboard = np.zeros((512, 512, 3), dtype=np.uint8)
        block_size = 32
        for i in range(0, 512, block_size):
            for j in range(0, 512, block_size):
                if (i // block_size + j // block_size) % 2 == 0:
                    checkerboard[i:i+block_size, j:j+block_size] = [255, 255, 255]
                else:
                    checkerboard[i:i+block_size, j:j+block_size] = [0, 0, 0]
        
        checker_img = Image.fromarray(checkerboard)
        checker_path = test_images_dir / "checkerboard.png"
        checker_img.save(checker_path)
        images['checkerboard'] = str(checker_path)
        
        # 5. Natural-like image (circular patterns)
        x, y = np.meshgrid(np.linspace(-1, 1, 512), np.linspace(-1, 1, 512))
        natural = np.zeros((512, 512, 3), dtype=np.uint8)
        
        # Create circular patterns
        natural[:, :, 0] = ((np.sin(5 * np.sqrt(x**2 + y**2)) + 1) * 127.5).astype(np.uint8)
        natural[:, :, 1] = ((np.cos(3 * np.arctan2(y, x)) + 1) * 127.5).astype(np.uint8)
        natural[:, :, 2] = ((np.sin(2 * x) * np.cos(2 * y) + 1) * 127.5).astype(np.uint8)
        
        natural_img = Image.fromarray(natural)
        natural_path = test_images_dir / "natural_pattern.png"
        natural_img.save(natural_path)
        images['natural'] = str(natural_path)
        
        return images
    
    def evaluate_capacity(self, test_images: dict):
        """Evaluate capacity for different bit depths"""
        print("Evaluating capacity...")
        
        results = {}
        bits_range = [1, 2, 3]
        
        for name, image_path in test_images.items():
            results[name] = {}
            for bits in bits_range:
                steg = LSBSteganography(bits_per_channel=bits)
                capacity = steg.calculate_capacity(image_path)
                results[name][f'{bits}_bit'] = capacity
        
        # Create capacity comparison plot
        fig, ax = plt.subplots(figsize=(12, 8))
        
        image_names = list(test_images.keys())
        x = np.arange(len(image_names))
        width = 0.25
        
        for i, bits in enumerate(bits_range):
            capacities = [results[name][f'{bits}_bit'] for name in image_names]
            ax.bar(x + i * width, capacities, width, label=f'{bits} bit(s)')
        
        ax.set_xlabel('Image Type')
        ax.set_ylabel('Capacity (bytes)')
        ax.set_title('Steganography Capacity by Bit Depth')
        ax.set_xticks(x + width)
        ax.set_xticklabels(image_names)
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(self.output_dir / "capacity_analysis.png", dpi=300, bbox_inches='tight')
        plt.close()
        
        return results
    
    def evaluate_quality_metrics(self, test_images: dict):
        """Evaluate image quality metrics (PSNR, SSIM) for different configurations"""
        print("Evaluating quality metrics...")
        
        results = []
        test_messages = [
            "Short message",
            "This is a medium length message that contains more text to test the impact of payload size on image quality metrics.",
            "This is a very long message " * 50  # Very long message
        ]
        
        for name, image_path in test_images.items():
            for bits in [1, 2, 3]:
                for msg_idx, message in enumerate(test_messages):
                    try:
                        steg = LSBSteganography(bits_per_channel=bits)
                        
                        # Check if message fits
                        capacity = steg.calculate_capacity(image_path)
                        if len(message.encode('utf-8')) > capacity:
                            continue
                        
                        # Create stego image
                        stego_path = self.output_dir / f"temp_stego_{name}_{bits}_{msg_idx}.png"
                        steg.embed_text(image_path, message, str(stego_path))
                        
                        # Calculate metrics
                        analysis = steg.analyze_image(image_path, str(stego_path))
                        
                        results.append({
                            'image_type': name,
                            'bits_per_channel': bits,
                            'message_length': len(message),
                            'message_bytes': len(message.encode('utf-8')),
                            'psnr': analysis['psnr'],
                            'ssim': analysis['ssim'],
                            'mse': analysis['mse'],
                            'capacity_used_percent': (len(message.encode('utf-8')) / capacity) * 100
                        })
                        
                        # Clean up temporary file
                        os.remove(stego_path)
                        
                    except Exception as e:
                        print(f"Error with {name}, {bits} bits, message {msg_idx}: {e}")
        
        # Create quality analysis plots
        self.plot_quality_analysis(results)
        
        return results
    
    def plot_quality_analysis(self, results):
        """Create comprehensive quality analysis plots"""
        # Convert to DataFrame for easier plotting
        import pandas as pd
        df = pd.DataFrame(results)
        
        # 1. PSNR vs Bits per Channel
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        
        # PSNR by bits per channel
        sns.boxplot(data=df, x='bits_per_channel', y='psnr', ax=axes[0, 0])
        axes[0, 0].set_title('PSNR by Bits per Channel')
        axes[0, 0].set_ylabel('PSNR (dB)')
        
        # SSIM by bits per channel
        sns.boxplot(data=df, x='bits_per_channel', y='ssim', ax=axes[0, 1])
        axes[0, 1].set_title('SSIM by Bits per Channel')
        axes[0, 1].set_ylabel('SSIM')
        
        # PSNR by image type
        sns.boxplot(data=df, x='image_type', y='psnr', ax=axes[1, 0])
        axes[1, 0].set_title('PSNR by Image Type')
        axes[1, 0].set_ylabel('PSNR (dB)')
        axes[1, 0].tick_params(axis='x', rotation=45)
        
        # Capacity usage vs PSNR
        scatter = axes[1, 1].scatter(df['capacity_used_percent'], df['psnr'], 
                                   c=df['bits_per_channel'], cmap='viridis', alpha=0.7)
        axes[1, 1].set_xlabel('Capacity Used (%)')
        axes[1, 1].set_ylabel('PSNR (dB)')
        axes[1, 1].set_title('PSNR vs Capacity Usage')
        plt.colorbar(scatter, ax=axes[1, 1], label='Bits per Channel')
        
        plt.tight_layout()
        plt.savefig(self.output_dir / "quality_analysis.png", dpi=300, bbox_inches='tight')
        plt.close()
        
        # 2. Detailed comparison plot
        fig, ax = plt.subplots(figsize=(12, 8))
        
        for image_type in df['image_type'].unique():
            subset = df[df['image_type'] == image_type]
            ax.scatter(subset['ssim'], subset['psnr'], label=image_type, alpha=0.7, s=60)
        
        ax.set_xlabel('SSIM')
        ax.set_ylabel('PSNR (dB)')
        ax.set_title('PSNR vs SSIM for Different Image Types')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(self.output_dir / "psnr_ssim_comparison.png", dpi=300, bbox_inches='tight')
        plt.close()
    
    def analyze_histograms(self, test_images: dict):
        """Analyze histogram changes before and after embedding"""
        print("Analyzing histograms...")
        
        # Select one test image for detailed histogram analysis
        test_image = test_images['natural']
        message = "This is a test message for histogram analysis."
        
        fig, axes = plt.subplots(3, 4, figsize=(16, 12))
        
        for bits_idx, bits in enumerate([1, 2, 3]):
            steg = LSBSteganography(bits_per_channel=bits)
            
            # Load original image
            original = np.array(Image.open(test_image))
            
            # Create stego image
            stego_path = self.output_dir / f"temp_histogram_{bits}.png"
            steg.embed_text(test_image, message, str(stego_path))
            stego = np.array(Image.open(stego_path))
            
            # Plot histograms for each channel
            colors = ['red', 'green', 'blue', 'gray']
            channel_names = ['Red', 'Green', 'Blue', 'Combined']
            
            for channel in range(4):
                ax = axes[bits_idx, channel]
                
                if channel < 3:
                    # Individual color channels
                    orig_hist, bins = np.histogram(original[:, :, channel], bins=256, range=(0, 256))
                    stego_hist, _ = np.histogram(stego[:, :, channel], bins=bins)
                    
                    ax.plot(bins[:-1], orig_hist, color=colors[channel], alpha=0.7, label='Original')
                    ax.plot(bins[:-1], stego_hist, color='black', alpha=0.7, linestyle='--', label='Stego')
                    ax.set_title(f'{channel_names[channel]} Channel - {bits} bit(s)')
                else:
                    # Combined histogram
                    orig_gray = np.mean(original, axis=2).flatten()
                    stego_gray = np.mean(stego, axis=2).flatten()
                    
                    ax.hist(orig_gray, bins=50, alpha=0.7, color='gray', label='Original')
                    ax.hist(stego_gray, bins=50, alpha=0.7, color='black', label='Stego')
                    ax.set_title(f'Grayscale - {bits} bit(s)')
                
                ax.set_xlabel('Pixel Value')
                ax.set_ylabel('Frequency')
                ax.legend()
                ax.grid(True, alpha=0.3)
            
            # Clean up
            os.remove(stego_path)
        
        plt.tight_layout()
        plt.savefig(self.output_dir / "histogram_analysis.png", dpi=300, bbox_inches='tight')
        plt.close()
    
    def test_security_features(self, test_images: dict):
        """Test encryption and compression features"""
        print("Testing security features...")
        
        test_image = test_images['gradient']
        messages = [
            "Unencrypted message",
            "Password protected message with compression",
            "Very long message that should benefit from compression: " + "Lorem ipsum " * 100
        ]
        
        results = []
        
        for msg_idx, message in enumerate(messages):
            for use_encryption in [False, True]:
                for use_compression in [False, True]:
                    try:
                        steg = LSBSteganography(bits_per_channel=1)
                        
                        password = "test_password_123" if use_encryption else None
                        
                        # Measure embedding time
                        start_time = time.time()
                        
                        stego_path = self.output_dir / f"temp_security_{msg_idx}_{use_encryption}_{use_compression}.png"
                        steg.embed_text(test_image, message, str(stego_path), 
                                      password=password, compress=use_compression)
                        
                        embed_time = time.time() - start_time
                        
                        # Measure extraction time
                        start_time = time.time()
                        extracted = steg.extract_text(str(stego_path), password=password)
                        extract_time = time.time() - start_time
                        
                        # Verify correctness
                        is_correct = extracted == message
                        
                        # Calculate file size
                        file_size = os.path.getsize(stego_path)
                        
                        results.append({
                            'message_length': len(message),
                            'encrypted': use_encryption,
                            'compressed': use_compression,
                            'embed_time': embed_time,
                            'extract_time': extract_time,
                            'file_size': file_size,
                            'correct_extraction': is_correct
                        })
                        
                        # Clean up
                        os.remove(stego_path)
                        
                    except Exception as e:
                        print(f"Error in security test: {e}")
        
        # Create performance comparison plot
        import pandas as pd
        df = pd.DataFrame(results)
        
        if not df.empty:
            fig, axes = plt.subplots(2, 2, figsize=(12, 10))
            
            # Embedding time comparison
            df_pivot = df.pivot_table(values='embed_time', 
                                    index=['encrypted', 'compressed'], 
                                    aggfunc='mean').reset_index()
            
            x_labels = [f"Enc:{row['encrypted']}, Comp:{row['compressed']}" 
                       for _, row in df_pivot.iterrows()]
            
            axes[0, 0].bar(range(len(df_pivot)), df_pivot['embed_time'])
            axes[0, 0].set_title('Average Embedding Time')
            axes[0, 0].set_ylabel('Time (seconds)')
            axes[0, 0].set_xticks(range(len(df_pivot)))
            axes[0, 0].set_xticklabels(x_labels, rotation=45)
            
            # Extraction time comparison
            df_pivot_extract = df.pivot_table(values='extract_time', 
                                            index=['encrypted', 'compressed'], 
                                            aggfunc='mean').reset_index()
            
            axes[0, 1].bar(range(len(df_pivot_extract)), df_pivot_extract['extract_time'])
            axes[0, 1].set_title('Average Extraction Time')
            axes[0, 1].set_ylabel('Time (seconds)')
            axes[0, 1].set_xticks(range(len(df_pivot_extract)))
            axes[0, 1].set_xticklabels(x_labels, rotation=45)
            
            # Message length vs processing time
            axes[1, 0].scatter(df['message_length'], df['embed_time'], 
                             c=df['encrypted'].astype(int), cmap='coolwarm', alpha=0.7)
            axes[1, 0].set_xlabel('Message Length (characters)')
            axes[1, 0].set_ylabel('Embedding Time (seconds)')
            axes[1, 0].set_title('Message Length vs Embedding Time')
            
            # Success rate
            success_rate = df['correct_extraction'].mean() * 100
            axes[1, 1].bar(['Success Rate'], [success_rate])
            axes[1, 1].set_ylim(0, 100)
            axes[1, 1].set_ylabel('Success Rate (%)')
            axes[1, 1].set_title(f'Extraction Success Rate: {success_rate:.1f}%')
            
            plt.tight_layout()
            plt.savefig(self.output_dir / "security_performance.png", dpi=300, bbox_inches='tight')
            plt.close()
        
        return results
    
    def detect_lsb_steganography(self, test_images: dict):
        """Simple LSB steganography detection using chi-square test"""
        print("Testing LSB detection...")
        
        def chi_square_test(image_array, bits_per_channel=1):
            """Simple chi-square test for LSB steganography detection"""
            flat_pixels = image_array.flatten()
            
            # Count LSB patterns
            lsb_mask = (1 << bits_per_channel) - 1
            lsb_values = flat_pixels & lsb_mask
            
            # Expected uniform distribution
            expected_freq = len(flat_pixels) / (2 ** bits_per_channel)
            
            # Calculate chi-square statistic
            observed_freqs = np.bincount(lsb_values, minlength=2**bits_per_channel)
            chi_square = np.sum((observed_freqs - expected_freq) ** 2 / expected_freq)
            
            return chi_square
        
        results = []
        test_message = "This message will be detected by statistical analysis."
        
        for name, image_path in test_images.items():
            for bits in [1, 2, 3]:
                try:
                    # Original image
                    original = np.array(Image.open(image_path))
                    original_chi = chi_square_test(original, bits)
                    
                    # Stego image
                    steg = LSBSteganography(bits_per_channel=bits)
                    capacity = steg.calculate_capacity(image_path)
                    
                    if len(test_message.encode('utf-8')) <= capacity:
                        stego_path = self.output_dir / f"temp_detect_{name}_{bits}.png"
                        steg.embed_text(image_path, test_message, str(stego_path))
                        
                        stego = np.array(Image.open(stego_path))
                        stego_chi = chi_square_test(stego, bits)
                        
                        results.append({
                            'image_type': name,
                            'bits_per_channel': bits,
                            'original_chi_square': original_chi,
                            'stego_chi_square': stego_chi,
                            'chi_square_increase': stego_chi - original_chi
                        })
                        
                        os.remove(stego_path)
                        
                except Exception as e:
                    print(f"Error in detection test: {e}")
        
        # Plot detection results
        if results:
            import pandas as pd
            df = pd.DataFrame(results)
            
            fig, axes = plt.subplots(1, 2, figsize=(12, 5))
            
            # Chi-square comparison
            x = np.arange(len(df))
            width = 0.35
            
            axes[0].bar(x - width/2, df['original_chi_square'], width, label='Original', alpha=0.7)
            axes[0].bar(x + width/2, df['stego_chi_square'], width, label='Stego', alpha=0.7)
            axes[0].set_xlabel('Test Cases')
            axes[0].set_ylabel('Chi-Square Statistic')
            axes[0].set_title('Chi-Square Test Results')
            axes[0].legend()
            axes[0].grid(True, alpha=0.3)
            
            # Chi-square increase by bits
            sns.boxplot(data=df, x='bits_per_channel', y='chi_square_increase', ax=axes[1])
            axes[1].set_title('Chi-Square Increase by Bits per Channel')
            axes[1].set_ylabel('Chi-Square Increase')
            
            plt.tight_layout()
            plt.savefig(self.output_dir / "detection_analysis.png", dpi=300, bbox_inches='tight')
            plt.close()
        
        return results
    
    def run_full_evaluation(self):
        """Run complete evaluation suite"""
        print("Starting comprehensive steganography evaluation...")
        print("=" * 50)
        
        # Create test images
        test_images = self.create_test_images()
        print(f"Created {len(test_images)} test images")
        
        # Run all evaluations
        results = {}
        
        results['capacity'] = self.evaluate_capacity(test_images)
        results['quality'] = self.evaluate_quality_metrics(test_images)
        self.analyze_histograms(test_images)
        results['security'] = self.test_security_features(test_images)
        results['detection'] = self.detect_lsb_steganography(test_images)
        
        # Save results to JSON
        with open(self.output_dir / "evaluation_results.json", 'w') as f:
            json.dump(results, f, indent=2, default=str)
        
        # Generate summary report
        self.generate_summary_report(results)
        
        print("\n" + "=" * 50)
        print(f"Evaluation complete! Results saved in: {self.output_dir}")
        print("Generated files:")
        for file in self.output_dir.glob("*.png"):
            print(f"  - {file.name}")
        print(f"  - evaluation_results.json")
        print(f"  - evaluation_summary.txt")
    
    def generate_summary_report(self, results):
        """Generate a text summary of evaluation results"""
        with open(self.output_dir / "evaluation_summary.txt", 'w') as f:
            f.write("STEGANOGRAPHY EVALUATION SUMMARY\n")
            f.write("=" * 50 + "\n\n")
            
            # Capacity analysis
            f.write("CAPACITY ANALYSIS\n")
            f.write("-" * 20 + "\n")
            
            if 'capacity' in results:
                for image_type, capacities in results['capacity'].items():
                    f.write(f"{image_type.upper()}:\n")
                    for bit_config, capacity in capacities.items():
                        f.write(f"  {bit_config}: {capacity:,} bytes\n")
                    f.write("\n")
            
            # Quality metrics summary
            f.write("QUALITY METRICS SUMMARY\n")
            f.write("-" * 25 + "\n")
            
            if 'quality' in results and results['quality']:
                import pandas as pd
                df = pd.DataFrame(results['quality'])
                
                f.write(f"Average PSNR: {df['psnr'].mean():.2f} dB\n")
                f.write(f"Average SSIM: {df['ssim'].mean():.4f}\n")
                f.write(f"PSNR Range: {df['psnr'].min():.2f} - {df['psnr'].max():.2f} dB\n")
                f.write(f"SSIM Range: {df['ssim'].min():.4f} - {df['ssim'].max():.4f}\n\n")
                
                # Best/worst performing configurations
                best_psnr = df.loc[df['psnr'].idxmax()]
                worst_psnr = df.loc[df['psnr'].idxmin()]
                
                f.write(f"Best PSNR: {best_psnr['psnr']:.2f} dB ")
                f.write(f"({best_psnr['image_type']}, {best_psnr['bits_per_channel']} bits)\n")
                f.write(f"Worst PSNR: {worst_psnr['psnr']:.2f} dB ")
                f.write(f"({worst_psnr['image_type']}, {worst_psnr['bits_per_channel']} bits)\n\n")
            
            # Security features
            f.write("SECURITY FEATURES\n")
            f.write("-" * 18 + "\n")
            
            if 'security' in results and results['security']:
                import pandas as pd
                df = pd.DataFrame(results['security'])
                
                success_rate = df['correct_extraction'].mean() * 100
                f.write(f"Extraction Success Rate: {success_rate:.1f}%\n")
                
                avg_embed_time = df['embed_time'].mean()
                avg_extract_time = df['extract_time'].mean()
                f.write(f"Average Embedding Time: {avg_embed_time:.3f} seconds\n")
                f.write(f"Average Extraction Time: {avg_extract_time:.3f} seconds\n\n")
            
            # Recommendations
            f.write("RECOMMENDATIONS\n")
            f.write("-" * 15 + "\n")
            f.write("1. Use 1 bit per channel for best invisibility\n")
            f.write("2. Use compression for longer messages\n")
            f.write("3. Always use password protection for sensitive data\n")
            f.write("4. Avoid using steganography in lossy image formats\n")
            f.write("5. Consider the trade-off between capacity and detectability\n")


def main():
    """Main function to run evaluation"""
    evaluator = SteganographyEvaluator()
    evaluator.run_full_evaluation()


if __name__ == "__main__":
    main()
