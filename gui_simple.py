#!/usr/bin/env python3
"""
Simplified GUI for Steganography - Works without numpy
"""

import sys
import os
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QTextEdit, QPushButton, QFileDialog, QMessageBox,
    QTabWidget, QGroupBox, QSpinBox, QCheckBox, QLineEdit
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap, QFont

from core_demo import CoreLSBSteganography


class SimpleImageLabel(QLabel):
    """Simple image display label"""
    
    def __init__(self, text="Click to select image"):
        super().__init__(text)
        self.setAlignment(Qt.AlignCenter)
        self.setStyleSheet("""
            QLabel {
                border: 2px dashed #aaa;
                border-radius: 5px;
                padding: 20px;
                background-color: #f8f8f8;
                color: #666;
                font-size: 14px;
            }
            QLabel:hover {
                border-color: #666;
                background-color: #f0f0f0;
            }
        """)
        self.setMinimumSize(300, 200)
        self.image_path = None
    
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            file_path, _ = QFileDialog.getOpenFileName(
                self, "Select Image", "",
                "Image Files (*.png *.bmp *.tiff *.tif)"
            )
            if file_path:
                self.load_image(file_path)
    
    def load_image(self, file_path):
        self.image_path = file_path
        pixmap = QPixmap(file_path)
        if not pixmap.isNull():
            scaled_pixmap = pixmap.scaled(
                self.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation
            )
            self.setPixmap(scaled_pixmap)
            
            # Update text to show filename
            filename = os.path.basename(file_path)
            file_size = os.path.getsize(file_path) / 1024  # KB
            self.setToolTip(f"{filename}\nSize: {file_size:.1f} KB")


class SimpleSteganographyGUI(QMainWindow):
    """Simplified GUI for steganography"""
    
    def __init__(self):
        super().__init__()
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle("🔐 Steganography Tool - Simple Interface")
        self.setGeometry(100, 100, 1000, 800)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Create tab widget
        self.tab_widget = QTabWidget()
        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.addWidget(self.tab_widget)
        
        # Create tabs
        self.create_embed_tab()
        self.create_extract_tab()
        
        # Status bar
        self.statusBar().showMessage("Ready to hide secrets! 🕵️")
    
    def create_embed_tab(self):
        """Create the embed message tab"""
        embed_widget = QWidget()
        self.tab_widget.addTab(embed_widget, "🔒 Hide Message")
        
        layout = QVBoxLayout(embed_widget)
        
        # Image selection
        image_group = QGroupBox("1. Select Cover Image")
        image_layout = QVBoxLayout(image_group)
        
        self.cover_image_label = SimpleImageLabel("Click here to select cover image")
        image_layout.addWidget(self.cover_image_label)
        
        self.image_info_label = QLabel("No image selected")
        self.image_info_label.setStyleSheet("color: #666; font-size: 12px;")
        image_layout.addWidget(self.image_info_label)
        
        layout.addWidget(image_group)
        
        # Message input
        message_group = QGroupBox("2. Enter Secret Message")
        message_layout = QVBoxLayout(message_group)
        
        self.message_text = QTextEdit()
        self.message_text.setPlaceholderText("Type your secret message here...")
        self.message_text.textChanged.connect(self.update_message_info)
        message_layout.addWidget(self.message_text)
        
        self.message_info_label = QLabel("Message: 0 characters, 0 bytes")
        self.message_info_label.setStyleSheet("color: #666; font-size: 12px;")
        message_layout.addWidget(self.message_info_label)
        
        layout.addWidget(message_group)
        
        # Settings
        settings_group = QGroupBox("3. Security Settings")
        settings_layout = QVBoxLayout(settings_group)
        
        # Password
        self.password_check = QCheckBox("Protect with password")
        settings_layout.addWidget(self.password_check)
        
        self.password_edit = QLineEdit()
        self.password_edit.setPlaceholderText("Enter password (optional)")
        self.password_edit.setEchoMode(QLineEdit.Password)
        self.password_edit.setEnabled(False)
        self.password_check.toggled.connect(self.password_edit.setEnabled)
        settings_layout.addWidget(self.password_edit)
        
        # Compression
        self.compress_check = QCheckBox("Enable compression (recommended)")
        self.compress_check.setChecked(True)
        settings_layout.addWidget(self.compress_check)
        
        # Bits per channel
        bits_layout = QHBoxLayout()
        bits_layout.addWidget(QLabel("Security level:"))
        self.bits_spin = QSpinBox()
        self.bits_spin.setRange(1, 3)
        self.bits_spin.setValue(1)
        self.bits_spin.setToolTip("1=High quality, 3=High capacity")
        bits_layout.addWidget(self.bits_spin)
        bits_layout.addWidget(QLabel("(1=Best quality, 3=Most capacity)"))
        bits_layout.addStretch()
        settings_layout.addLayout(bits_layout)
        
        layout.addWidget(settings_group)
        
        # Capacity info
        self.capacity_label = QLabel("Select an image to see capacity")
        self.capacity_label.setStyleSheet("""
            QLabel {
                background-color: #e8f4f8;
                border: 1px solid #4CAF50;
                border-radius: 3px;
                padding: 8px;
                font-weight: bold;
            }
        """)
        layout.addWidget(self.capacity_label)
        
        # Embed button
        self.embed_button = QPushButton("4. Hide Message in Image")
        self.embed_button.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 12px;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:disabled {
                background-color: #cccccc;
                color: #666666;
            }
        """)
        self.embed_button.clicked.connect(self.embed_message)
        self.embed_button.setEnabled(False)
        layout.addWidget(self.embed_button)
        
        # Connect image selection to update capacity
        self.cover_image_label.image_path = None
        
    def create_extract_tab(self):
        """Create the extract message tab"""
        extract_widget = QWidget()
        self.tab_widget.addTab(extract_widget, "🔓 Extract Message")
        
        layout = QVBoxLayout(extract_widget)
        
        # Image selection
        image_group = QGroupBox("1. Select Image with Hidden Message")
        image_layout = QVBoxLayout(image_group)
        
        self.stego_image_label = SimpleImageLabel("Click here to select image")
        image_layout.addWidget(self.stego_image_label)
        
        layout.addWidget(image_group)
        
        # Settings
        settings_group = QGroupBox("2. Extraction Settings")
        settings_layout = QVBoxLayout(settings_group)
        
        # Password
        self.extract_password_check = QCheckBox("Image is password protected")
        settings_layout.addWidget(self.extract_password_check)
        
        self.extract_password_edit = QLineEdit()
        self.extract_password_edit.setPlaceholderText("Enter password")
        self.extract_password_edit.setEchoMode(QLineEdit.Password)
        self.extract_password_edit.setEnabled(False)
        self.extract_password_check.toggled.connect(self.extract_password_edit.setEnabled)
        settings_layout.addWidget(self.extract_password_edit)
        
        # Bits per channel
        bits_layout = QHBoxLayout()
        bits_layout.addWidget(QLabel("Security level used:"))
        self.extract_bits_spin = QSpinBox()
        self.extract_bits_spin.setRange(1, 3)
        self.extract_bits_spin.setValue(1)
        bits_layout.addWidget(self.extract_bits_spin)
        bits_layout.addStretch()
        settings_layout.addLayout(bits_layout)
        
        layout.addWidget(settings_group)
        
        # Extract button
        self.extract_button = QPushButton("3. Extract Hidden Message")
        self.extract_button.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 12px;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
            QPushButton:disabled {
                background-color: #cccccc;
                color: #666666;
            }
        """)
        self.extract_button.clicked.connect(self.extract_message)
        self.extract_button.setEnabled(False)
        layout.addWidget(self.extract_button)
        
        # Extracted message
        message_group = QGroupBox("4. Extracted Message")
        message_layout = QVBoxLayout(message_group)
        
        self.extracted_text = QTextEdit()
        self.extracted_text.setReadOnly(True)
        self.extracted_text.setPlaceholderText("Extracted message will appear here...")
        message_layout.addWidget(self.extracted_text)
        
        # Save button
        self.save_button = QPushButton("Save Message to File")
        self.save_button.clicked.connect(self.save_message)
        self.save_button.setEnabled(False)
        message_layout.addWidget(self.save_button)
        
        layout.addWidget(message_group)
        
        # Connect image selection to enable extract button
        self.stego_image_label.mousePressEvent = self.on_stego_image_selected
    
    def on_stego_image_selected(self, event):
        """Handle stego image selection"""
        if event.button() == Qt.LeftButton:
            file_path, _ = QFileDialog.getOpenFileName(
                self, "Select Image with Hidden Message", "",
                "Image Files (*.png *.bmp *.tiff *.tif)"
            )
            if file_path:
                self.stego_image_label.load_image(file_path)
                self.extract_button.setEnabled(True)
    
    def update_message_info(self):
        """Update message information and capacity check"""
        text = self.message_text.toPlainText()
        char_count = len(text)
        byte_count = len(text.encode('utf-8'))
        
        self.message_info_label.setText(
            f"Message: {char_count} characters, {byte_count} bytes"
        )
        
        # Update embed button state and capacity
        self.update_capacity_and_button()
    
    def update_capacity_and_button(self):
        """Update capacity info and embed button state"""
        if not hasattr(self.cover_image_label, 'image_path') or not self.cover_image_label.image_path:
            self.capacity_label.setText("Select an image to see capacity")
            self.embed_button.setEnabled(False)
            return
        
        try:
            steg = CoreLSBSteganography(bits_per_channel=self.bits_spin.value())
            capacity = steg.calculate_capacity(self.cover_image_label.image_path)
            
            message = self.message_text.toPlainText()
            message_size = len(message.encode('utf-8'))
            
            if message_size == 0:
                self.capacity_label.setText(f"Capacity: {capacity:,} bytes available")
                self.capacity_label.setStyleSheet("""
                    QLabel {
                        background-color: #e8f4f8;
                        border: 1px solid #2196F3;
                        border-radius: 3px;
                        padding: 8px;
                        font-weight: bold;
                    }
                """)
                self.embed_button.setEnabled(False)
            elif message_size > capacity:
                self.capacity_label.setText(f"MESSAGE TOO LARGE! ({message_size:,} > {capacity:,} bytes)")
                self.capacity_label.setStyleSheet("""
                    QLabel {
                        background-color: #ffebee;
                        border: 1px solid #f44336;
                        border-radius: 3px;
                        padding: 8px;
                        font-weight: bold;
                        color: #c62828;
                    }
                """)
                self.embed_button.setEnabled(False)
            else:
                usage_percent = (message_size / capacity * 100)
                self.capacity_label.setText(
                    f"✓ Ready: Using {message_size:,} of {capacity:,} bytes ({usage_percent:.1f}%)"
                )
                self.capacity_label.setStyleSheet("""
                    QLabel {
                        background-color: #e8f5e8;
                        border: 1px solid #4caf50;
                        border-radius: 3px;
                        padding: 8px;
                        font-weight: bold;
                        color: #2e7d32;
                    }
                """)
                self.embed_button.setEnabled(True)
        
        except Exception as e:
            self.capacity_label.setText(f"Error: {e}")
            self.embed_button.setEnabled(False)
    
    def mousePressEvent_cover(self, event):
        """Handle cover image selection"""
        if event.button() == Qt.LeftButton:
            file_path, _ = QFileDialog.getOpenFileName(
                self, "Select Cover Image", "",
                "Image Files (*.png *.bmp *.tiff *.tif)"
            )
            if file_path:
                self.cover_image_label.load_image(file_path)
                
                # Update image info
                file_size = os.path.getsize(file_path) / 1024  # KB
                self.image_info_label.setText(f"File: {os.path.basename(file_path)} ({file_size:.1f} KB)")
                
                # Update capacity
                self.update_capacity_and_button()
    
    def embed_message(self):
        """Embed message in cover image"""
        if not self.cover_image_label.image_path:
            QMessageBox.warning(self, "Error", "Please select a cover image.")
            return
        
        message = self.message_text.toPlainText().strip()
        if not message:
            QMessageBox.warning(self, "Error", "Please enter a message.")
            return
        
        # Get password if needed
        password = None
        if self.password_check.isChecked():
            password = self.password_edit.text().strip()
            if not password:
                QMessageBox.warning(self, "Error", "Please enter a password.")
                return
        
        # Get output file
        output_path, _ = QFileDialog.getSaveFileName(
            self, "Save Image with Hidden Message", "",
            "PNG Files (*.png)"
        )
        if not output_path:
            return
        
        try:
            # Embed message
            steg = CoreLSBSteganography(bits_per_channel=self.bits_spin.value())
            steg.embed_text(
                self.cover_image_label.image_path,
                message,
                output_path,
                password=password,
                compress=self.compress_check.isChecked()
            )
            
            # Show success
            original_size = os.path.getsize(self.cover_image_label.image_path)
            stego_size = os.path.getsize(output_path)
            
            QMessageBox.information(
                self, "Success!", 
                f"Message hidden successfully!\n\n"
                f"Output: {os.path.basename(output_path)}\n"
                f"Size: {original_size:,} → {stego_size:,} bytes\n"
                f"Share this image to transmit your secret message."
            )
            
            self.statusBar().showMessage("Message embedded successfully!", 3000)
        
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to embed message: {e}")
    
    def extract_message(self):
        """Extract message from stego image"""
        if not self.stego_image_label.image_path:
            QMessageBox.warning(self, "Error", "Please select an image.")
            return
        
        # Get password if needed
        password = None
        if self.extract_password_check.isChecked():
            password = self.extract_password_edit.text().strip()
            if not password:
                QMessageBox.warning(self, "Error", "Please enter the password.")
                return
        
        try:
            # Extract message
            steg = CoreLSBSteganography(bits_per_channel=self.extract_bits_spin.value())
            message = steg.extract_text(self.stego_image_label.image_path, password=password)
            
            # Display message
            self.extracted_text.setPlainText(message)
            self.save_button.setEnabled(True)
            
            QMessageBox.information(
                self, "Success!", 
                f"Message extracted successfully!\n\n"
                f"Length: {len(message)} characters\n"
                f"Preview: {message[:50]}{'...' if len(message) > 50 else ''}"
            )
            
            self.statusBar().showMessage("Message extracted successfully!", 3000)
        
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to extract message: {e}")
    
    def save_message(self):
        """Save extracted message to file"""
        message = self.extracted_text.toPlainText()
        if not message:
            return
        
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Save Message", "extracted_message.txt",
            "Text Files (*.txt);;All Files (*)"
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(message)
                QMessageBox.information(self, "Success", f"Message saved to {file_path}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Error saving file: {e}")
    
    # Override the mousePressEvent for the cover image
    def __init__(self):
        super().__init__()
        self.init_ui()
        
        # Override the cover image click handler
        original_mouse_event = self.cover_image_label.mousePressEvent
        self.cover_image_label.mousePressEvent = self.mousePressEvent_cover


def main():
    """Main GUI application"""
    app = QApplication(sys.argv)
    app.setApplicationName("Simple Steganography Tool")
    
    window = SimpleSteganographyGUI()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
