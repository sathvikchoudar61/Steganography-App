#!/usr/bin/env python3
"""
Steganography Tool - Direct GUI Launcher
Double-click this file to directly open the GUI (no console window)
"""

import sys
import os
import tkinter as tk
from tkinter import messagebox, filedialog, ttk
import threading
from pathlib import Path

# Add current directory to path
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

# Check if we can import required modules
try:
    from core_demo import CoreLSBSteganography
    modules_available = True
except ImportError:
    modules_available = False


class SteganographyApp:
    """Direct GUI Application for Steganography"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("🔒 Steganography Tool - Hide Messages in Images")
        self.root.geometry("900x750")
        self.root.configure(bg='#f0f8ff')
        
        # Center window on screen
        self.center_window()
        
        # Variables
        self.cover_image_path = None
        self.stego_image_path = None
        
        # Check if modules are available
        if not modules_available:
            self.show_setup_error()
            return
        
        self.create_gui()
    
    def center_window(self):
        """Center the window on screen"""
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() // 2) - (450)  # 900/2
        y = (self.root.winfo_screenheight() // 2) - (375)  # 750/2
        self.root.geometry(f"900x750+{x}+{y}")
    
    def show_setup_error(self):
        """Show error if setup is not complete"""
        error_frame = tk.Frame(self.root, bg='#f0f8ff')
        error_frame.pack(expand=True, fill='both', padx=20, pady=20)
        
        tk.Label(
            error_frame,
            text="⚠️ Setup Required",
            font=("Arial", 24, "bold"),
            bg='#f0f8ff',
            fg='#e74c3c'
        ).pack(pady=20)
        
        tk.Label(
            error_frame,
            text="Please run setup first:",
            font=("Arial", 14),
            bg='#f0f8ff'
        ).pack(pady=10)
        
        tk.Label(
            error_frame,
            text="1. Open command prompt in this folder\n"
                 "2. Run: venv\\Scripts\\python.exe -m pip install -r requirements.txt\n"
                 "3. Then double-click this file again",
            font=("Arial", 12),
            bg='#f0f8ff',
            justify='left'
        ).pack(pady=20)
        
        tk.Button(
            error_frame,
            text="Close",
            command=self.root.quit,
            font=("Arial", 12),
            bg='#e74c3c',
            fg='white'
        ).pack(pady=20)
    
    def create_gui(self):
        """Create the main GUI"""
        # Title
        title_frame = tk.Frame(self.root, bg='#f0f8ff')
        title_frame.pack(fill='x', pady=10)
        
        tk.Label(
            title_frame,
            text="🔒 Steganography Tool",
            font=("Arial", 24, "bold"),
            bg='#f0f8ff',
            fg='#2c3e50'
        ).pack()
        
        tk.Label(
            title_frame,
            text="Hide and Extract Secret Messages in Images",
            font=("Arial", 14),
            bg='#f0f8ff',
            fg='#7f8c8d'
        ).pack()
        
        # Create notebook for tabs
        style = ttk.Style()
        style.configure('TNotebook.Tab', padding=[20, 10])
        
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Create tabs
        self.hide_frame = tk.Frame(self.notebook, bg='#f8f9fa')
        self.extract_frame = tk.Frame(self.notebook, bg='#f8f9fa')
        
        self.notebook.add(self.hide_frame, text="🔒 Hide Message")
        self.notebook.add(self.extract_frame, text="🔓 Extract Message")
        
        self.create_hide_tab()
        self.create_extract_tab()
        
        # Status bar
        self.status_bar = tk.Label(
            self.root,
            text="Ready to hide or extract messages",
            relief='sunken',
            anchor='w',
            bg='#ecf0f1',
            font=("Arial", 10)
        )
        self.status_bar.pack(side='bottom', fill='x')
    
    def create_hide_tab(self):
        """Create the hide message tab"""
        # Step 1: Select Image
        step1_frame = tk.LabelFrame(
            self.hide_frame,
            text="📁 Step 1: Select Cover Image",
            font=("Arial", 12, "bold"),
            bg='#f8f9fa',
            fg='#2c3e50'
        )
        step1_frame.pack(fill='x', padx=15, pady=10)
        
        # Image selection button
        self.select_cover_btn = tk.Button(
            step1_frame,
            text="🖼️ Click to Select Cover Image",
            command=self.select_cover_image,
            font=("Arial", 12),
            bg='#3498db',
            fg='white',
            relief='raised',
            bd=2,
            height=2
        )
        self.select_cover_btn.pack(pady=15, padx=20, fill='x')
        
        # Image info
        self.cover_info_label = tk.Label(
            step1_frame,
            text="No image selected - Choose PNG, BMP, or TIFF format",
            font=("Arial", 10),
            bg='#f8f9fa',
            fg='#7f8c8d'
        )
        self.cover_info_label.pack(pady=(0, 15))
        
        # Step 2: Enter Message
        step2_frame = tk.LabelFrame(
            self.hide_frame,
            text="✏️ Step 2: Enter Secret Message",
            font=("Arial", 12, "bold"),
            bg='#f8f9fa',
            fg='#2c3e50'
        )
        step2_frame.pack(fill='both', expand=True, padx=15, pady=10)
        
        tk.Label(
            step2_frame,
            text="Type your secret message:",
            font=("Arial", 11),
            bg='#f8f9fa'
        ).pack(anchor='w', padx=15, pady=(15, 5))
        
        self.message_text = tk.Text(
            step2_frame,
            height=5,
            wrap='word',
            font=("Arial", 11),
            relief='sunken',
            bd=2
        )
        self.message_text.pack(fill='both', expand=True, padx=15, pady=(0, 5))
        self.message_text.bind('<KeyRelease>', self.on_message_change)
        
        # Message info
        self.message_info = tk.Label(
            step2_frame,
            text="Message: 0 characters, 0 bytes",
            font=("Arial", 10),
            bg='#f8f9fa',
            fg='#7f8c8d'
        )
        self.message_info.pack(anchor='w', padx=15, pady=(0, 15))
        
        # Step 3: Settings
        step3_frame = tk.LabelFrame(
            self.hide_frame,
            text="⚙️ Step 3: Security Settings",
            font=("Arial", 12, "bold"),
            bg='#f8f9fa',
            fg='#2c3e50'
        )
        step3_frame.pack(fill='x', padx=15, pady=10)
        
        # Settings in a grid
        settings_grid = tk.Frame(step3_frame, bg='#f8f9fa')
        settings_grid.pack(fill='x', padx=15, pady=15)
        
        # Password protection
        self.use_password = tk.BooleanVar()
        password_check = tk.Checkbutton(
            settings_grid,
            text="🔐 Password Protection",
            variable=self.use_password,
            command=self.toggle_password,
            font=("Arial", 11),
            bg='#f8f9fa'
        )
        password_check.grid(row=0, column=0, sticky='w', pady=5)
        
        self.password_entry = tk.Entry(
            settings_grid,
            show='*',
            state='disabled',
            font=("Arial", 11),
            width=20
        )
        self.password_entry.grid(row=0, column=1, sticky='w', padx=(20, 0), pady=5)
        
        # Compression
        self.use_compression = tk.BooleanVar(value=True)
        compress_check = tk.Checkbutton(
            settings_grid,
            text="📦 Enable Compression",
            variable=self.use_compression,
            font=("Arial", 11),
            bg='#f8f9fa'
        )
        compress_check.grid(row=1, column=0, sticky='w', pady=5)
        
        # Security level
        tk.Label(
            settings_grid,
            text="🔒 Security Level:",
            font=("Arial", 11),
            bg='#f8f9fa'
        ).grid(row=2, column=0, sticky='w', pady=5)
        
        self.security_level = tk.IntVar(value=1)
        level_frame = tk.Frame(settings_grid, bg='#f8f9fa')
        level_frame.grid(row=2, column=1, sticky='w', padx=(20, 0), pady=5)
        
        tk.Radiobutton(level_frame, text="1 (Best Quality)", variable=self.security_level, value=1, bg='#f8f9fa').pack(side='left')
        tk.Radiobutton(level_frame, text="2 (Balanced)", variable=self.security_level, value=2, bg='#f8f9fa').pack(side='left', padx=(10, 0))
        tk.Radiobutton(level_frame, text="3 (Max Capacity)", variable=self.security_level, value=3, bg='#f8f9fa').pack(side='left', padx=(10, 0))
        
        # Capacity info
        self.capacity_info = tk.Label(
            self.hide_frame,
            text="Select an image to see capacity information",
            font=("Arial", 11, "bold"),
            bg='#ecf0f1',
            relief='sunken',
            bd=1
        )
        self.capacity_info.pack(fill='x', padx=15, pady=(0, 10))
        
        # Hide button
        self.hide_button = tk.Button(
            self.hide_frame,
            text="🚀 HIDE MESSAGE IN IMAGE",
            command=self.hide_message,
            font=("Arial", 14, "bold"),
            bg='#27ae60',
            fg='white',
            relief='raised',
            bd=3,
            height=2,
            state='disabled'
        )
        self.hide_button.pack(fill='x', padx=15, pady=15)
    
    def create_extract_tab(self):
        """Create the extract message tab"""
        # Step 1: Select Stego Image
        step1_frame = tk.LabelFrame(
            self.extract_frame,
            text="📁 Step 1: Select Image with Hidden Message",
            font=("Arial", 12, "bold"),
            bg='#f8f9fa',
            fg='#2c3e50'
        )
        step1_frame.pack(fill='x', padx=15, pady=15)
        
        self.select_stego_btn = tk.Button(
            step1_frame,
            text="🔍 Click to Select Stego Image",
            command=self.select_stego_image,
            font=("Arial", 12),
            bg='#e74c3c',
            fg='white',
            relief='raised',
            bd=2,
            height=2
        )
        self.select_stego_btn.pack(pady=15, padx=20, fill='x')
        
        self.stego_info_label = tk.Label(
            step1_frame,
            text="No image selected",
            font=("Arial", 10),
            bg='#f8f9fa',
            fg='#7f8c8d'
        )
        self.stego_info_label.pack(pady=(0, 15))
        
        # Step 2: Settings
        step2_frame = tk.LabelFrame(
            self.extract_frame,
            text="⚙️ Step 2: Extraction Settings",
            font=("Arial", 12, "bold"),
            bg='#f8f9fa',
            fg='#2c3e50'
        )
        step2_frame.pack(fill='x', padx=15, pady=15)
        
        settings_grid = tk.Frame(step2_frame, bg='#f8f9fa')
        settings_grid.pack(fill='x', padx=15, pady=15)
        
        # Password
        self.extract_use_password = tk.BooleanVar()
        password_check = tk.Checkbutton(
            settings_grid,
            text="🔐 Image is Password Protected",
            variable=self.extract_use_password,
            command=self.toggle_extract_password,
            font=("Arial", 11),
            bg='#f8f9fa'
        )
        password_check.grid(row=0, column=0, sticky='w', pady=5)
        
        self.extract_password_entry = tk.Entry(
            settings_grid,
            show='*',
            state='disabled',
            font=("Arial", 11),
            width=20
        )
        self.extract_password_entry.grid(row=0, column=1, sticky='w', padx=(20, 0), pady=5)
        
        # Security level
        tk.Label(
            settings_grid,
            text="🔒 Security Level Used:",
            font=("Arial", 11),
            bg='#f8f9fa'
        ).grid(row=1, column=0, sticky='w', pady=5)
        
        self.extract_security_level = tk.IntVar(value=1)
        extract_level_frame = tk.Frame(settings_grid, bg='#f8f9fa')
        extract_level_frame.grid(row=1, column=1, sticky='w', padx=(20, 0), pady=5)
        
        tk.Radiobutton(extract_level_frame, text="1", variable=self.extract_security_level, value=1, bg='#f8f9fa').pack(side='left')
        tk.Radiobutton(extract_level_frame, text="2", variable=self.extract_security_level, value=2, bg='#f8f9fa').pack(side='left', padx=(10, 0))
        tk.Radiobutton(extract_level_frame, text="3", variable=self.extract_security_level, value=3, bg='#f8f9fa').pack(side='left', padx=(10, 0))
        
        # Extract button
        self.extract_button = tk.Button(
            self.extract_frame,
            text="🔓 EXTRACT HIDDEN MESSAGE",
            command=self.extract_message,
            font=("Arial", 14, "bold"),
            bg='#e74c3c',
            fg='white',
            relief='raised',
            bd=3,
            height=2,
            state='disabled'
        )
        self.extract_button.pack(fill='x', padx=15, pady=15)
        
        # Step 3: Results
        step3_frame = tk.LabelFrame(
            self.extract_frame,
            text="📄 Step 3: Extracted Message",
            font=("Arial", 12, "bold"),
            bg='#f8f9fa',
            fg='#2c3e50'
        )
        step3_frame.pack(fill='both', expand=True, padx=15, pady=15)
        
        self.result_text = tk.Text(
            step3_frame,
            wrap='word',
            state='disabled',
            font=("Arial", 11),
            relief='sunken',
            bd=2
        )
        self.result_text.pack(fill='both', expand=True, padx=15, pady=15)
        
        # Save button
        self.save_button = tk.Button(
            step3_frame,
            text="💾 Save Message to File",
            command=self.save_extracted_message,
            font=("Arial", 12),
            bg='#f39c12',
            fg='white',
            state='disabled'
        )
        self.save_button.pack(pady=(0, 15))
    
    def toggle_password(self):
        """Toggle password entry"""
        if self.use_password.get():
            self.password_entry.config(state='normal')
        else:
            self.password_entry.config(state='disabled')
    
    def toggle_extract_password(self):
        """Toggle extract password entry"""
        if self.extract_use_password.get():
            self.extract_password_entry.config(state='normal')
        else:
            self.extract_password_entry.config(state='disabled')
    
    def select_cover_image(self):
        """Select cover image"""
        filename = filedialog.askopenfilename(
            title="Select Cover Image",
            filetypes=[
                ("Recommended formats", "*.png *.bmp *.tiff"),
                ("PNG files", "*.png"),
                ("BMP files", "*.bmp"),
                ("TIFF files", "*.tiff *.tif"),
                ("All files", "*.*")
            ]
        )
        
        if filename:
            self.cover_image_path = filename
            self.cover_info_label.config(text=f"✅ Selected: {os.path.basename(filename)}")
            self.select_cover_btn.config(text=f"🖼️ {os.path.basename(filename)}")
            self.update_capacity()
            self.update_hide_button_state()
    
    def select_stego_image(self):
        """Select stego image"""
        filename = filedialog.askopenfilename(
            title="Select Image with Hidden Message",
            filetypes=[
                ("Image files", "*.png *.bmp *.tiff *.tif"),
                ("All files", "*.*")
            ]
        )
        
        if filename:
            self.stego_image_path = filename
            self.stego_info_label.config(text=f"✅ Selected: {os.path.basename(filename)}")
            self.select_stego_btn.config(text=f"🔍 {os.path.basename(filename)}")
            self.extract_button.config(state='normal')
    
    def on_message_change(self, event=None):
        """Handle message text changes"""
        message = self.message_text.get("1.0", tk.END).strip()
        char_count = len(message)
        byte_count = len(message.encode('utf-8'))
        
        self.message_info.config(text=f"Message: {char_count} characters, {byte_count} bytes")
        self.update_capacity()
        self.update_hide_button_state()
    
    def update_capacity(self):
        """Update capacity information"""
        if not self.cover_image_path:
            self.capacity_info.config(text="Select an image to see capacity information", bg='#ecf0f1')
            return
        
        try:
            steg = CoreLSBSteganography(bits_per_channel=self.security_level.get())
            capacity = steg.calculate_capacity(self.cover_image_path)
            
            message = self.message_text.get("1.0", tk.END).strip()
            message_size = len(message.encode('utf-8'))
            
            if message_size == 0:
                self.capacity_info.config(
                    text=f"📊 Capacity: {capacity:,} bytes available",
                    bg='#d5f4e6'
                )
            elif message_size > capacity:
                self.capacity_info.config(
                    text=f"⚠️ MESSAGE TOO LARGE! ({message_size:,} > {capacity:,} bytes)",
                    bg='#f8d7da'
                )
            else:
                usage_percent = (message_size / capacity * 100)
                self.capacity_info.config(
                    text=f"✅ Ready: Using {message_size:,} of {capacity:,} bytes ({usage_percent:.1f}%)",
                    bg='#d5f4e6'
                )
        except Exception as e:
            self.capacity_info.config(text=f"❌ Error: {e}", bg='#f8d7da')
    
    def update_hide_button_state(self):
        """Update hide button state"""
        has_image = self.cover_image_path is not None
        has_message = len(self.message_text.get("1.0", tk.END).strip()) > 0
        
        if has_image and has_message:
            try:
                steg = CoreLSBSteganography(bits_per_channel=self.security_level.get())
                capacity = steg.calculate_capacity(self.cover_image_path)
                message_size = len(self.message_text.get("1.0", tk.END).strip().encode('utf-8'))
                
                if message_size <= capacity:
                    self.hide_button.config(state='normal')
                else:
                    self.hide_button.config(state='disabled')
            except:
                self.hide_button.config(state='disabled')
        else:
            self.hide_button.config(state='disabled')
    
    def hide_message(self):
        """Hide message in image"""
        message = self.message_text.get("1.0", tk.END).strip()
        if not message:
            messagebox.showerror("Error", "Please enter a message to hide")
            return
        
        password = None
        if self.use_password.get():
            password = self.password_entry.get()
            if not password:
                messagebox.showerror("Error", "Please enter a password")
                return
        
        output_file = filedialog.asksaveasfilename(
            title="Save Image with Hidden Message",
            defaultextension=".png",
            filetypes=[("PNG files", "*.png"), ("BMP files", "*.bmp")]
        )
        
        if not output_file:
            return
        
        # Show progress dialog
        progress_window = tk.Toplevel(self.root)
        progress_window.title("Processing...")
        progress_window.geometry("350x150")
        progress_window.transient(self.root)
        progress_window.grab_set()
        
        # Center progress window
        x = self.root.winfo_x() + 275
        y = self.root.winfo_y() + 300
        progress_window.geometry(f"+{x}+{y}")
        
        tk.Label(progress_window, text="🔒 Hiding message in image...", font=("Arial", 12)).pack(pady=20)
        progress_bar = ttk.Progressbar(progress_window, mode='indeterminate')
        progress_bar.pack(pady=10)
        progress_bar.start()
        
        def hide_worker():
            try:
                steg = CoreLSBSteganography(bits_per_channel=self.security_level.get())
                steg.embed_text(
                    self.cover_image_path,
                    message,
                    output_file,
                    password=password,
                    compress=self.use_compression.get()
                )
                
                progress_window.destroy()
                
                messagebox.showinfo(
                    "✅ Success!",
                    f"Message hidden successfully!\n\n"
                    f"📁 Output: {os.path.basename(output_file)}\n"
                    f"📏 Message: {len(message)} characters\n"
                    f"🔒 Security: Level {self.security_level.get()}\n"
                    f"🔐 Password: {'Yes' if password else 'No'}\n\n"
                    f"You can now share this image to transmit your secret message!"
                )
                
                self.status_bar.config(text="✅ Message hidden successfully!")
                
            except Exception as e:
                progress_window.destroy()
                messagebox.showerror("❌ Error", f"Failed to hide message:\n{e}")
                self.status_bar.config(text="❌ Failed to hide message")
        
        threading.Thread(target=hide_worker, daemon=True).start()
    
    def extract_message(self):
        """Extract message from image"""
        password = None
        if self.extract_use_password.get():
            password = self.extract_password_entry.get()
            if not password:
                messagebox.showerror("Error", "Please enter the password")
                return
        
        # Show progress dialog
        progress_window = tk.Toplevel(self.root)
        progress_window.title("Processing...")
        progress_window.geometry("350x150")
        progress_window.transient(self.root)
        progress_window.grab_set()
        
        # Center progress window
        x = self.root.winfo_x() + 275
        y = self.root.winfo_y() + 300
        progress_window.geometry(f"+{x}+{y}")
        
        tk.Label(progress_window, text="🔓 Extracting hidden message...", font=("Arial", 12)).pack(pady=20)
        progress_bar = ttk.Progressbar(progress_window, mode='indeterminate')
        progress_bar.pack(pady=10)
        progress_bar.start()
        
        def extract_worker():
            try:
                steg = CoreLSBSteganography(bits_per_channel=self.extract_security_level.get())
                message = steg.extract_text(self.stego_image_path, password=password)
                
                progress_window.destroy()
                
                # Display message
                self.result_text.config(state='normal')
                self.result_text.delete("1.0", tk.END)
                self.result_text.insert("1.0", message)
                self.result_text.config(state='disabled')
                
                self.save_button.config(state='normal')
                
                messagebox.showinfo(
                    "✅ Success!",
                    f"Message extracted successfully!\n\n"
                    f"📏 Length: {len(message)} characters\n"
                    f"📦 Size: {len(message.encode('utf-8'))} bytes\n"
                    f"🔒 Security: Level {self.extract_security_level.get()}\n"
                    f"🔐 Password: {'Yes' if password else 'No'}\n\n"
                    f"Preview: {message[:50]}{'...' if len(message) > 50 else ''}"
                )
                
                self.status_bar.config(text="✅ Message extracted successfully!")
                
            except Exception as e:
                progress_window.destroy()
                messagebox.showerror("❌ Error", f"Failed to extract message:\n{e}")
                self.status_bar.config(text="❌ Failed to extract message")
        
        threading.Thread(target=extract_worker, daemon=True).start()
    
    def save_extracted_message(self):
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
                messagebox.showinfo("✅ Success", f"Message saved to:\n{filename}")
                self.status_bar.config(text="✅ Message saved to file")
            except Exception as e:
                messagebox.showerror("❌ Error", f"Failed to save message:\n{e}")


def main():
    """Main application entry point"""
    try:
        root = tk.Tk()
        app = SteganographyApp(root)
        root.mainloop()
    except Exception as e:
        # If there's an error, show it in a message box
        root = tk.Tk()
        root.withdraw()  # Hide the main window
        messagebox.showerror(
            "Application Error",
            f"An error occurred while starting the application:\n\n{e}\n\n"
            f"Please make sure all required files are in the same folder."
        )


if __name__ == "__main__":
    main()

