#!/usr/bin/env python3
"""
Steganography Tool - GUI Launcher
Creates a standalone executable for the GUI application
"""

import sys
import os
import tkinter as tk
from tkinter import messagebox, filedialog, ttk
import subprocess
from pathlib import Path
import threading

# Add current directory to path to import our modules
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

try:
    from core_demo import CoreLSBSteganography
except ImportError:
    print("Error: Could not import steganography modules")
    sys.exit(1)


class SteganographyGUI:
    """Simple tkinter-based GUI for steganography"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Steganography Tool - Hide Messages in Images")
        self.root.geometry("800x700")
        self.root.configure(bg='#f0f0f0')
        
        # Variables
        self.cover_image_path = tk.StringVar()
        self.stego_image_path = tk.StringVar()
        self.message_text = tk.StringVar()
        self.password_var = tk.StringVar()
        self.use_password = tk.BooleanVar()
        self.use_compression = tk.BooleanVar(value=True)
        self.bits_per_channel = tk.IntVar(value=1)
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the user interface"""
        # Title
        title_label = tk.Label(
            self.root, 
            text="🔒 Steganography Tool 🔒", 
            font=("Arial", 20, "bold"),
            bg='#f0f0f0',
            fg='#2c3e50'
        )
        title_label.pack(pady=10)
        
        subtitle_label = tk.Label(
            self.root, 
            text="Hide and Extract Secret Messages in Images", 
            font=("Arial", 12),
            bg='#f0f0f0',
            fg='#7f8c8d'
        )
        subtitle_label.pack(pady=(0, 20))
        
        # Create notebook for tabs
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Create frames for tabs
        embed_frame = ttk.Frame(notebook)
        extract_frame = ttk.Frame(notebook)
        
        notebook.add(embed_frame, text="Hide Message")
        notebook.add(extract_frame, text="Extract Message")
        
        self.setup_embed_tab(embed_frame)
        self.setup_extract_tab(extract_frame)
    
    def setup_embed_tab(self, parent):
        """Setup the embed message tab"""
        # Cover image selection
        img_frame = tk.LabelFrame(parent, text="1. Select Cover Image", padx=10, pady=10)
        img_frame.pack(fill='x', padx=10, pady=5)
        
        tk.Button(
            img_frame, 
            text="Browse for Cover Image", 
            command=self.browse_cover_image,
            bg='#3498db',
            fg='white',
            font=("Arial", 10, "bold")
        ).pack(pady=5)
        
        self.cover_label = tk.Label(img_frame, text="No image selected", wraplength=400)
        self.cover_label.pack(pady=5)
        
        # Message input
        msg_frame = tk.LabelFrame(parent, text="2. Enter Secret Message", padx=10, pady=10)
        msg_frame.pack(fill='x', padx=10, pady=5)
        
        tk.Label(msg_frame, text="Message:").pack(anchor='w')
        self.message_entry = tk.Text(msg_frame, height=4, wrap='word')
        self.message_entry.pack(fill='x', pady=5)
        
        # Settings
        settings_frame = tk.LabelFrame(parent, text="3. Security Settings", padx=10, pady=10)
        settings_frame.pack(fill='x', padx=10, pady=5)
        
        # Password
        tk.Checkbutton(
            settings_frame, 
            text="Use password protection", 
            variable=self.use_password,
            command=self.toggle_password
        ).pack(anchor='w')
        
        self.password_entry = tk.Entry(settings_frame, textvariable=self.password_var, show='*', state='disabled')
        self.password_entry.pack(fill='x', pady=5)
        
        # Compression
        tk.Checkbutton(
            settings_frame, 
            text="Enable compression (recommended)", 
            variable=self.use_compression
        ).pack(anchor='w')
        
        # Bits per channel
        bits_frame = tk.Frame(settings_frame)
        bits_frame.pack(fill='x', pady=5)
        
        tk.Label(bits_frame, text="Security Level:").pack(side='left')
        tk.Radiobutton(bits_frame, text="1 (Best Quality)", variable=self.bits_per_channel, value=1).pack(side='left', padx=10)
        tk.Radiobutton(bits_frame, text="2 (Balanced)", variable=self.bits_per_channel, value=2).pack(side='left', padx=10)
        tk.Radiobutton(bits_frame, text="3 (Most Capacity)", variable=self.bits_per_channel, value=3).pack(side='left', padx=10)
        
        # Capacity info
        self.capacity_label = tk.Label(parent, text="Select an image to see capacity", bg='#ecf0f1', relief='sunken')
        self.capacity_label.pack(fill='x', padx=10, pady=5)
        
        # Embed button
        tk.Button(
            parent, 
            text="4. Hide Message in Image", 
            command=self.embed_message,
            bg='#27ae60',
            fg='white',
            font=("Arial", 12, "bold"),
            height=2
        ).pack(pady=10)
    
    def setup_extract_tab(self, parent):
        """Setup the extract message tab"""
        # Stego image selection
        img_frame = tk.LabelFrame(parent, text="1. Select Image with Hidden Message", padx=10, pady=10)
        img_frame.pack(fill='x', padx=10, pady=5)
        
        tk.Button(
            img_frame, 
            text="Browse for Stego Image", 
            command=self.browse_stego_image,
            bg='#3498db',
            fg='white',
            font=("Arial", 10, "bold")
        ).pack(pady=5)
        
        self.stego_label = tk.Label(img_frame, text="No image selected", wraplength=400)
        self.stego_label.pack(pady=5)
        
        # Extraction settings
        settings_frame = tk.LabelFrame(parent, text="2. Extraction Settings", padx=10, pady=10)
        settings_frame.pack(fill='x', padx=10, pady=5)
        
        self.extract_use_password = tk.BooleanVar()
        self.extract_password_var = tk.StringVar()
        self.extract_bits = tk.IntVar(value=1)
        
        tk.Checkbutton(
            settings_frame, 
            text="Image is password protected", 
            variable=self.extract_use_password,
            command=self.toggle_extract_password
        ).pack(anchor='w')
        
        self.extract_password_entry = tk.Entry(settings_frame, textvariable=self.extract_password_var, show='*', state='disabled')
        self.extract_password_entry.pack(fill='x', pady=5)
        
        # Security level
        bits_frame = tk.Frame(settings_frame)
        bits_frame.pack(fill='x', pady=5)
        
        tk.Label(bits_frame, text="Security Level Used:").pack(side='left')
        tk.Radiobutton(bits_frame, text="1", variable=self.extract_bits, value=1).pack(side='left', padx=10)
        tk.Radiobutton(bits_frame, text="2", variable=self.extract_bits, value=2).pack(side='left', padx=10)
        tk.Radiobutton(bits_frame, text="3", variable=self.extract_bits, value=3).pack(side='left', padx=10)
        
        # Extract button
        tk.Button(
            parent, 
            text="3. Extract Hidden Message", 
            command=self.extract_message,
            bg='#e74c3c',
            fg='white',
            font=("Arial", 12, "bold"),
            height=2
        ).pack(pady=10)
        
        # Result display
        result_frame = tk.LabelFrame(parent, text="4. Extracted Message", padx=10, pady=10)
        result_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        self.result_text = tk.Text(result_frame, wrap='word', state='disabled')
        self.result_text.pack(fill='both', expand=True, pady=5)
        
        tk.Button(
            result_frame, 
            text="Save Message to File", 
            command=self.save_message,
            bg='#f39c12',
            fg='white'
        ).pack(pady=5)
    
    def toggle_password(self):
        """Toggle password entry state"""
        if self.use_password.get():
            self.password_entry.config(state='normal')
        else:
            self.password_entry.config(state='disabled')
            self.password_var.set('')
    
    def toggle_extract_password(self):
        """Toggle extract password entry state"""
        if self.extract_use_password.get():
            self.extract_password_entry.config(state='normal')
        else:
            self.extract_password_entry.config(state='disabled')
            self.extract_password_var.set('')
    
    def browse_cover_image(self):
        """Browse for cover image"""
        filename = filedialog.askopenfilename(
            title="Select Cover Image",
            filetypes=[
                ("Image files", "*.png *.bmp *.tiff *.tif"),
                ("PNG files", "*.png"),
                ("BMP files", "*.bmp"),
                ("TIFF files", "*.tiff *.tif"),
                ("All files", "*.*")
            ]
        )
        
        if filename:
            self.cover_image_path.set(filename)
            self.cover_label.config(text=f"Selected: {os.path.basename(filename)}")
            self.update_capacity()
    
    def browse_stego_image(self):
        """Browse for stego image"""
        filename = filedialog.askopenfilename(
            title="Select Image with Hidden Message",
            filetypes=[
                ("Image files", "*.png *.bmp *.tiff *.tif"),
                ("PNG files", "*.png"),
                ("BMP files", "*.bmp"),
                ("TIFF files", "*.tiff *.tif"),
                ("All files", "*.*")
            ]
        )
        
        if filename:
            self.stego_image_path.set(filename)
            self.stego_label.config(text=f"Selected: {os.path.basename(filename)}")
    
    def update_capacity(self):
        """Update capacity information"""
        if not self.cover_image_path.get():
            return
        
        try:
            steg = CoreLSBSteganography(bits_per_channel=self.bits_per_channel.get())
            capacity = steg.calculate_capacity(self.cover_image_path.get())
            
            message = self.message_entry.get("1.0", tk.END).strip()
            message_size = len(message.encode('utf-8'))
            
            if capacity > 0:
                self.capacity_label.config(
                    text=f"Capacity: {capacity:,} bytes | Message: {message_size} bytes",
                    bg='#d5f4e6' if message_size <= capacity else '#f8d7da'
                )
            else:
                self.capacity_label.config(text="Error calculating capacity", bg='#f8d7da')
        except Exception as e:
            self.capacity_label.config(text=f"Error: {e}", bg='#f8d7da')
    
    def embed_message(self):
        """Embed message in image"""
        if not self.cover_image_path.get():
            messagebox.showerror("Error", "Please select a cover image")
            return
        
        message = self.message_entry.get("1.0", tk.END).strip()
        if not message:
            messagebox.showerror("Error", "Please enter a message to hide")
            return
        
        # Get password if needed
        password = None
        if self.use_password.get():
            password = self.password_var.get()
            if not password:
                messagebox.showerror("Error", "Please enter a password")
                return
        
        # Get output filename
        output_file = filedialog.asksaveasfilename(
            title="Save Stego Image",
            defaultextension=".png",
            filetypes=[("PNG files", "*.png"), ("BMP files", "*.bmp")]
        )
        
        if not output_file:
            return
        
        # Show progress
        progress_window = tk.Toplevel(self.root)
        progress_window.title("Processing...")
        progress_window.geometry("300x100")
        progress_window.transient(self.root)
        progress_window.grab_set()
        
        tk.Label(progress_window, text="Hiding message in image...").pack(pady=20)
        progress_bar = ttk.Progressbar(progress_window, mode='indeterminate')
        progress_bar.pack(pady=10)
        progress_bar.start()
        
        def embed_worker():
            try:
                steg = CoreLSBSteganography(bits_per_channel=self.bits_per_channel.get())
                steg.embed_text(
                    self.cover_image_path.get(),
                    message,
                    output_file,
                    password=password,
                    compress=self.use_compression.get()
                )
                
                # Close progress window
                progress_window.destroy()
                
                # Show success
                messagebox.showinfo(
                    "Success!", 
                    f"Message hidden successfully!\n\nOutput: {os.path.basename(output_file)}\n\n"
                    f"You can now share this image to transmit your secret message."
                )
                
            except Exception as e:
                progress_window.destroy()
                messagebox.showerror("Error", f"Failed to hide message: {e}")
        
        # Run in thread to prevent GUI freezing
        threading.Thread(target=embed_worker, daemon=True).start()
    
    def extract_message(self):
        """Extract message from image"""
        if not self.stego_image_path.get():
            messagebox.showerror("Error", "Please select an image")
            return
        
        # Get password if needed
        password = None
        if self.extract_use_password.get():
            password = self.extract_password_var.get()
            if not password:
                messagebox.showerror("Error", "Please enter the password")
                return
        
        # Show progress
        progress_window = tk.Toplevel(self.root)
        progress_window.title("Processing...")
        progress_window.geometry("300x100")
        progress_window.transient(self.root)
        progress_window.grab_set()
        
        tk.Label(progress_window, text="Extracting message from image...").pack(pady=20)
        progress_bar = ttk.Progressbar(progress_window, mode='indeterminate')
        progress_bar.pack(pady=10)
        progress_bar.start()
        
        def extract_worker():
            try:
                steg = CoreLSBSteganography(bits_per_channel=self.extract_bits.get())
                message = steg.extract_text(self.stego_image_path.get(), password=password)
                
                # Close progress window
                progress_window.destroy()
                
                # Display message
                self.result_text.config(state='normal')
                self.result_text.delete("1.0", tk.END)
                self.result_text.insert("1.0", message)
                self.result_text.config(state='disabled')
                
                # Show success
                messagebox.showinfo(
                    "Success!", 
                    f"Message extracted successfully!\n\n"
                    f"Length: {len(message)} characters\n"
                    f"Preview: {message[:50]}{'...' if len(message) > 50 else ''}"
                )
                
            except Exception as e:
                progress_window.destroy()
                messagebox.showerror("Error", f"Failed to extract message: {e}")
        
        # Run in thread to prevent GUI freezing
        threading.Thread(target=extract_worker, daemon=True).start()
    
    def save_message(self):
        """Save extracted message to file"""
        message = self.result_text.get("1.0", tk.END).strip()
        if not message:
            messagebox.showwarning("Warning", "No message to save")
            return
        
        filename = filedialog.asksaveasfilename(
            title="Save Extracted Message",
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(message)
                messagebox.showinfo("Success", f"Message saved to {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save message: {e}")


def main():
    """Main application entry point"""
    root = tk.Tk()
    app = SteganographyGUI(root)
    
    # Center window on screen
    root.update_idletasks()
    x = (root.winfo_screenwidth() // 2) - (root.winfo_width() // 2)
    y = (root.winfo_screenheight() // 2) - (root.winfo_height() // 2)
    root.geometry(f"+{x}+{y}")
    
    root.mainloop()


if __name__ == "__main__":
    main()
