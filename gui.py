#!/usr/bin/env python3
"""
GUI Application for LSB Steganography using PyQt5
Features: drag-and-drop, image preview, password protection, real-time capacity calculation
"""

import sys
import os
from pathlib import Path
from typing import Optional

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QTextEdit, QPushButton, QFileDialog, QMessageBox, QProgressBar,
    QTabWidget, QGroupBox, QSpinBox, QCheckBox, QLineEdit, QSplitter,
    QScrollArea, QFrame, QSlider, QComboBox
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QTimer, QMimeData
from PyQt5.QtGui import QPixmap, QFont, QIcon, QPalette, QColor, QDragEnterEvent, QDropEvent

from steg_lsb import LSBSteganography, SteganographyError


class WorkerThread(QThread):
    """Worker thread for steganography operations to prevent GUI freezing"""
    
    finished = pyqtSignal(bool, str)  # success, message
    progress = pyqtSignal(int)
    
    def __init__(self, operation, **kwargs):
        super().__init__()
        self.operation = operation
        self.kwargs = kwargs
    
    def run(self):
        try:
            if self.operation == 'embed':
                self.embed_operation()
            elif self.operation == 'extract':
                self.extract_operation()
            elif self.operation == 'analyze':
                self.analyze_operation()
        except Exception as e:
            self.finished.emit(False, str(e))
    
    def embed_operation(self):
        steg = LSBSteganography(bits_per_channel=self.kwargs['bits'])
        self.progress.emit(25)
        
        steg.embed_text(
            cover_image_path=self.kwargs['cover_path'],
            text=self.kwargs['message'],
            output_path=self.kwargs['output_path'],
            password=self.kwargs.get('password'),
            compress=self.kwargs.get('compress', True)
        )
        self.progress.emit(100)
        self.finished.emit(True, "Message embedded successfully!")
    
    def extract_operation(self):
        steg = LSBSteganography(bits_per_channel=self.kwargs['bits'])
        self.progress.emit(25)
        
        message = steg.extract_text(
            stego_image_path=self.kwargs['stego_path'],
            password=self.kwargs.get('password')
        )
        self.progress.emit(100)
        self.finished.emit(True, message)
    
    def analyze_operation(self):
        steg = LSBSteganography(bits_per_channel=self.kwargs['bits'])
        self.progress.emit(50)
        
        analysis = steg.analyze_image(
            original_path=self.kwargs['original_path'],
            stego_path=self.kwargs['stego_path']
        )
        self.progress.emit(100)
        
        result = (f"PSNR: {analysis['psnr']:.2f} dB\n"
                 f"SSIM: {analysis['ssim']:.4f}\n"
                 f"MSE: {analysis['mse']:.2f}")
        self.finished.emit(True, result)


class ImageLabel(QLabel):
    """Custom QLabel that supports drag and drop for images"""
    
    image_dropped = pyqtSignal(str)
    
    def __init__(self, text="Drop image here or click to browse"):
        super().__init__(text)
        self.setAcceptDrops(True)
        self.setAlignment(Qt.AlignCenter)
        self.setStyleSheet("""
            QLabel {
                border: 3px dashed #dee2e6;
                border-radius: 12px;
                padding: 30px;
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #ffffff, stop:1 #f8f9fa);
                color: #6c757d;
                font-size: 16px;
                font-weight: 500;
                min-height: 200px;
            }
            QLabel:hover {
                border-color: #007bff;
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #f8f9ff, stop:1 #e3f2fd);
                color: #007bff;
                transform: scale(1.02);
            }
        """)
        self.setMinimumSize(350, 250)
        self.clicked = False
    
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            file_path, _ = QFileDialog.getOpenFileName(
                self, "Select Image", "",
                "Image Files (*.png *.bmp *.tiff *.tif *.jpg *.jpeg)"
            )
            if file_path:
                self.image_dropped.emit(file_path)
    
    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.accept()
        else:
            event.ignore()
    
    def dropEvent(self, event: QDropEvent):
        files = [u.toLocalFile() for u in event.mimeData().urls()]
        if files:
            file_path = files[0]
            valid_extensions = {'.png', '.bmp', '.tiff', '.tif', '.jpg', '.jpeg'}
            if Path(file_path).suffix.lower() in valid_extensions:
                self.image_dropped.emit(file_path)
            else:
                QMessageBox.warning(self, "Invalid File", 
                                  "Please select a valid image file.")


class SteganographyGUI(QMainWindow):
    """Main GUI application for steganography"""
    
    def __init__(self):
        super().__init__()
        self.cover_image_path = None
        self.stego_image_path = None
        self.worker_thread = None
        
        self.init_ui()
        self.apply_style()
        
        # Timer for real-time capacity calculation
        self.capacity_timer = QTimer()
        self.capacity_timer.timeout.connect(self.update_capacity)
        self.capacity_timer.setSingleShot(True)
    
    def init_ui(self):
        """Initialize the user interface"""
        self.setWindowTitle("🔐 Steganography Tool - Hide Messages in Images")
        self.setGeometry(100, 100, 1400, 900)
        
        # Set window icon if available
        try:
            self.setWindowIcon(QIcon("icon.png"))
        except:
            pass
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Create tab widget
        self.tab_widget = QTabWidget()
        central_widget_layout = QVBoxLayout(central_widget)
        central_widget_layout.setContentsMargins(20, 20, 20, 20)
        central_widget_layout.addWidget(self.tab_widget)
        
        # Create tabs
        self.create_embed_tab()
        self.create_extract_tab()
        self.create_analyze_tab()
        
        # Status bar
        self.statusBar().showMessage("Ready to hide secrets! 🕵️")
        
        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.statusBar().addPermanentWidget(self.progress_bar)
    
    def create_embed_tab(self):
        """Create the embed message tab"""
        embed_widget = QWidget()
        self.tab_widget.addTab(embed_widget, "🔒 Hide Message")
        
        layout = QVBoxLayout(embed_widget)
        
        # Main splitter
        splitter = QSplitter(Qt.Horizontal)
        layout.addWidget(splitter)
        
        # Left panel - Image
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        
        # Image group
        image_group = QGroupBox("📷 Cover Image")
        image_layout = QVBoxLayout(image_group)
        
        self.cover_image_label = ImageLabel("Drop cover image here or click to browse")
        self.cover_image_label.image_dropped.connect(self.load_cover_image)
        image_layout.addWidget(self.cover_image_label)
        
        # Image info
        self.image_info_label = QLabel("No image loaded")
        self.image_info_label.setStyleSheet("color: #666; font-size: 12px;")
        image_layout.addWidget(self.image_info_label)
        
        left_layout.addWidget(image_group)
        splitter.addWidget(left_panel)
        
        # Right panel - Controls
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        
        # Message group
        message_group = QGroupBox("💬 Secret Message")
        message_layout = QVBoxLayout(message_group)
        
        self.message_text = QTextEdit()
        self.message_text.setPlaceholderText("Enter your secret message here...")
        self.message_text.textChanged.connect(self.on_message_changed)
        message_layout.addWidget(self.message_text)
        
        # Message info
        self.message_info_label = QLabel("Message: 0 characters, 0 bytes")
        self.message_info_label.setStyleSheet("color: #666; font-size: 12px;")
        message_layout.addWidget(self.message_info_label)
        
        right_layout.addWidget(message_group)
        
        # Settings group
        settings_group = QGroupBox("⚙️ Security Settings")
        settings_layout = QGridLayout(settings_group)
        
        # Bits per channel
        settings_layout.addWidget(QLabel("Bits per channel:"), 0, 0)
        self.bits_spin = QSpinBox()
        self.bits_spin.setRange(1, 3)
        self.bits_spin.setValue(1)
        self.bits_spin.valueChanged.connect(self.update_capacity)
        settings_layout.addWidget(self.bits_spin, 0, 1)
        
        # Password
        self.password_check = QCheckBox("Use password protection")
        settings_layout.addWidget(self.password_check, 1, 0, 1, 2)
        
        self.password_edit = QLineEdit()
        self.password_edit.setPlaceholderText("Enter password")
        self.password_edit.setEchoMode(QLineEdit.Password)
        self.password_edit.setEnabled(False)
        self.password_check.toggled.connect(self.password_edit.setEnabled)
        settings_layout.addWidget(self.password_edit, 2, 0, 1, 2)
        
        # Compression
        self.compress_check = QCheckBox("Enable compression")
        self.compress_check.setChecked(True)
        settings_layout.addWidget(self.compress_check, 3, 0, 1, 2)
        
        right_layout.addWidget(settings_group)
        
        # Capacity info
        self.capacity_label = QLabel("Capacity: Unknown")
        self.capacity_label.setStyleSheet("""
            QLabel {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #f8f9fa, stop:1 #e9ecef);
                border: 2px solid #dee2e6;
                border-radius: 12px;
                padding: 16px;
                font-weight: 700;
                font-size: 15px;
                color: #495057;
                min-height: 20px;
            }
        """)
        right_layout.addWidget(self.capacity_label)
        
        # Embed button
        self.embed_button = QPushButton("🔒 Embed Message")
        self.embed_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #28a745, stop:1 #20c997);
                color: white;
                border: none;
                border-radius: 12px;
                padding: 16px 24px;
                font-size: 16px;
                font-weight: 700;
                min-height: 24px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #218838, stop:1 #1e7e34);
                transform: translateY(-2px);
                box-shadow: 0 4px 12px rgba(40, 167, 69, 0.3);
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #1e7e34, stop:1 #155724);
                transform: translateY(0px);
            }
            QPushButton:disabled {
                background: #e9ecef;
                color: #6c757d;
                transform: none;
                box-shadow: none;
            }
        """)
        self.embed_button.clicked.connect(self.embed_message)
        self.embed_button.setEnabled(False)
        right_layout.addWidget(self.embed_button)
        
        splitter.addWidget(right_panel)
        splitter.setSizes([400, 400])
    
    def create_extract_tab(self):
        """Create the extract message tab"""
        extract_widget = QWidget()
        self.tab_widget.addTab(extract_widget, "🔓 Extract Message")
        
        layout = QVBoxLayout(extract_widget)
        
        # Main splitter
        splitter = QSplitter(Qt.Horizontal)
        layout.addWidget(splitter)
        
        # Left panel - Image
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        
        # Image group
        image_group = QGroupBox("📷 Stego Image")
        image_layout = QVBoxLayout(image_group)
        
        self.stego_image_label = ImageLabel("Drop stego image here or click to browse")
        self.stego_image_label.image_dropped.connect(self.load_stego_image)
        image_layout.addWidget(self.stego_image_label)
        
        left_layout.addWidget(image_group)
        splitter.addWidget(left_panel)
        
        # Right panel - Controls
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        
        # Settings group
        settings_group = QGroupBox("🔧 Extraction Settings")
        settings_layout = QGridLayout(settings_group)
        
        # Bits per channel
        settings_layout.addWidget(QLabel("Bits per channel:"), 0, 0)
        self.extract_bits_spin = QSpinBox()
        self.extract_bits_spin.setRange(1, 3)
        self.extract_bits_spin.setValue(1)
        settings_layout.addWidget(self.extract_bits_spin, 0, 1)
        
        # Password
        self.extract_password_check = QCheckBox("Image is password protected")
        settings_layout.addWidget(self.extract_password_check, 1, 0, 1, 2)
        
        self.extract_password_edit = QLineEdit()
        self.extract_password_edit.setPlaceholderText("Enter password")
        self.extract_password_edit.setEchoMode(QLineEdit.Password)
        self.extract_password_edit.setEnabled(False)
        self.extract_password_check.toggled.connect(self.extract_password_edit.setEnabled)
        settings_layout.addWidget(self.extract_password_edit, 2, 0, 1, 2)
        
        right_layout.addWidget(settings_group)
        
        # Extract button
        self.extract_button = QPushButton("🔓 Extract Message")
        self.extract_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #007bff, stop:1 #0056b3);
                color: white;
                border: none;
                border-radius: 12px;
                padding: 16px 24px;
                font-size: 16px;
                font-weight: 700;
                min-height: 24px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #0056b3, stop:1 #004085);
                transform: translateY(-2px);
                box-shadow: 0 4px 12px rgba(0, 123, 255, 0.3);
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #004085, stop:1 #002752);
                transform: translateY(0px);
            }
            QPushButton:disabled {
                background: #e9ecef;
                color: #6c757d;
                transform: none;
                box-shadow: none;
            }
        """)
        self.extract_button.clicked.connect(self.extract_message)
        self.extract_button.setEnabled(False)
        right_layout.addWidget(self.extract_button)
        
        # Extracted message group
        message_group = QGroupBox("💬 Extracted Message")
        message_layout = QVBoxLayout(message_group)
        
        self.extracted_text = QTextEdit()
        self.extracted_text.setReadOnly(True)
        self.extracted_text.setPlaceholderText("Extracted message will appear here...")
        message_layout.addWidget(self.extracted_text)
        
        # Save button
        self.save_message_button = QPushButton("💾 Save Message to File")
        self.save_message_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #17a2b8, stop:1 #138496);
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 16px;
                font-size: 14px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #138496, stop:1 #117a8b);
            }
            QPushButton:disabled {
                background: #e9ecef;
                color: #6c757d;
            }
        """)
        self.save_message_button.clicked.connect(self.save_extracted_message)
        self.save_message_button.setEnabled(False)
        message_layout.addWidget(self.save_message_button)
        
        right_layout.addWidget(message_group)
        
        splitter.addWidget(right_panel)
        splitter.setSizes([400, 400])
    
    def create_analyze_tab(self):
        """Create the image analysis tab"""
        analyze_widget = QWidget()
        self.tab_widget.addTab(analyze_widget, "📊 Image Analysis")
        
        layout = QVBoxLayout(analyze_widget)
        
        # File selection
        file_group = QGroupBox("📁 Select Images for Analysis")
        file_layout = QGridLayout(file_group)
        
        file_layout.addWidget(QLabel("Original Image:"), 0, 0)
        self.original_path_edit = QLineEdit()
        self.original_path_edit.setReadOnly(True)
        file_layout.addWidget(self.original_path_edit, 0, 1)
        
        self.browse_original_button = QPushButton("📂 Browse")
        self.browse_original_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #6c757d, stop:1 #495057);
                color: white;
                border: none;
                border-radius: 8px;
                padding: 8px 16px;
                font-size: 13px;
                font-weight: 600;
                min-width: 80px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #5a6268, stop:1 #343a40);
            }
        """)
        self.browse_original_button.clicked.connect(self.browse_original_image)
        file_layout.addWidget(self.browse_original_button, 0, 2)
        
        file_layout.addWidget(QLabel("Stego Image:"), 1, 0)
        self.stego_path_edit = QLineEdit()
        self.stego_path_edit.setReadOnly(True)
        file_layout.addWidget(self.stego_path_edit, 1, 1)
        
        self.browse_stego_button = QPushButton("📂 Browse")
        self.browse_stego_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #6c757d, stop:1 #495057);
                color: white;
                border: none;
                border-radius: 8px;
                padding: 8px 16px;
                font-size: 13px;
                font-weight: 600;
                min-width: 80px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #5a6268, stop:1 #343a40);
            }
        """)
        self.browse_stego_button.clicked.connect(self.browse_stego_image)
        file_layout.addWidget(self.browse_stego_button, 1, 2)
        
        layout.addWidget(file_group)
        
        # Analysis settings
        settings_group = QGroupBox("⚙️ Analysis Settings")
        settings_layout = QGridLayout(settings_group)
        
        settings_layout.addWidget(QLabel("Bits per channel:"), 0, 0)
        self.analyze_bits_spin = QSpinBox()
        self.analyze_bits_spin.setRange(1, 3)
        self.analyze_bits_spin.setValue(1)
        settings_layout.addWidget(self.analyze_bits_spin, 0, 1)
        
        layout.addWidget(settings_group)
        
        # Analyze button
        self.analyze_button = QPushButton("📊 Analyze Images")
        self.analyze_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #fd7e14, stop:1 #e83e8c);
                color: white;
                border: none;
                border-radius: 12px;
                padding: 16px 24px;
                font-size: 16px;
                font-weight: 700;
                min-height: 24px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #e55a00, stop:1 #d63384);
                transform: translateY(-2px);
                box-shadow: 0 4px 12px rgba(253, 126, 20, 0.3);
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #d63384, stop:1 #b02a37);
                transform: translateY(0px);
            }
            QPushButton:disabled {
                background: #e9ecef;
                color: #6c757d;
                transform: none;
                box-shadow: none;
            }
        """)
        self.analyze_button.clicked.connect(self.analyze_images)
        self.analyze_button.setEnabled(False)
        layout.addWidget(self.analyze_button)
        
        # Results
        results_group = QGroupBox("📈 Analysis Results")
        results_layout = QVBoxLayout(results_group)
        
        self.analysis_results = QTextEdit()
        self.analysis_results.setReadOnly(True)
        self.analysis_results.setPlaceholderText("Analysis results will appear here...")
        results_layout.addWidget(self.analysis_results)
        
        layout.addWidget(results_group)
    
    def apply_style(self):
        """Apply modern Material Design styling to the application"""
        self.setStyleSheet("""
            /* Main Window */
            QMainWindow {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #f8f9fa, stop:1 #e9ecef);
                color: #212529;
            }
            
            /* Tab Widget */
            QTabWidget::pane {
                border: 1px solid #dee2e6;
                border-radius: 8px;
                background-color: #ffffff;
                margin-top: -1px;
            }
            
            QTabBar::tab {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #f8f9fa, stop:1 #e9ecef);
                border: 1px solid #dee2e6;
                border-bottom: none;
                padding: 12px 24px;
                margin-right: 2px;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
                font-weight: 600;
                font-size: 14px;
                color: #6c757d;
                min-width: 120px;
            }
            
            QTabBar::tab:selected {
                background: #ffffff;
                color: #495057;
                border-bottom: 2px solid #007bff;
                font-weight: 700;
            }
            
            QTabBar::tab:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #ffffff, stop:1 #f8f9fa);
                color: #495057;
            }
            
            /* Group Boxes */
            QGroupBox {
                font-weight: 700;
                font-size: 16px;
                color: #495057;
                border: 2px solid #e9ecef;
                border-radius: 12px;
                margin-top: 16px;
                padding-top: 20px;
                background-color: #ffffff;
            }
            
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 16px;
                padding: 0 12px 0 12px;
                background-color: #ffffff;
                color: #007bff;
            }
            
            /* Labels */
            QLabel {
                color: #495057;
                font-size: 14px;
            }
            
            /* Text Edit */
            QTextEdit {
                border: 2px solid #e9ecef;
                border-radius: 8px;
                padding: 12px;
                font-size: 14px;
                background-color: #ffffff;
                selection-background-color: #007bff;
            }
            
            QTextEdit:focus {
                border-color: #007bff;
                box-shadow: 0 0 0 3px rgba(0, 123, 255, 0.25);
            }
            
            /* Line Edit */
            QLineEdit {
                border: 2px solid #e9ecef;
                border-radius: 8px;
                padding: 10px 12px;
                font-size: 14px;
                background-color: #ffffff;
                selection-background-color: #007bff;
            }
            
            QLineEdit:focus {
                border-color: #007bff;
            }
            
            QLineEdit:disabled {
                background-color: #f8f9fa;
                color: #6c757d;
            }
            
            /* Spin Box */
            QSpinBox {
                border: 2px solid #e9ecef;
                border-radius: 8px;
                padding: 8px 12px;
                font-size: 14px;
                background-color: #ffffff;
                min-width: 80px;
            }
            
            QSpinBox:focus {
                border-color: #007bff;
            }
            
            QSpinBox::up-button {
                subcontrol-origin: border;
                subcontrol-position: top right;
                width: 20px;
                border-left: 1px solid #e9ecef;
                border-top-right-radius: 6px;
                background-color: #f8f9fa;
            }
            
            QSpinBox::up-button:hover {
                background-color: #e9ecef;
            }
            
            QSpinBox::down-button {
                subcontrol-origin: border;
                subcontrol-position: bottom right;
                width: 20px;
                border-left: 1px solid #e9ecef;
                border-bottom-right-radius: 6px;
                background-color: #f8f9fa;
            }
            
            QSpinBox::down-button:hover {
                background-color: #e9ecef;
            }
            
            /* Check Box */
            QCheckBox {
                font-size: 14px;
                color: #495057;
                spacing: 8px;
            }
            
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border: 2px solid #e9ecef;
                border-radius: 4px;
                background-color: #ffffff;
            }
            
            QCheckBox::indicator:checked {
                background-color: #007bff;
                border-color: #007bff;
                image: url(data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMTIiIGhlaWdodD0iMTIiIHZpZXdCb3g9IjAgMCAxMiAxMiIgZmlsbD0ibm9uZSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj4KPHBhdGggZD0iTTEwIDNMNC41IDguNUwyIDYiIHN0cm9rZT0id2hpdGUiIHN0cm9rZS13aWR0aD0iMiIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIi8+Cjwvc3ZnPgo=);
            }
            
            QCheckBox::indicator:hover {
                border-color: #007bff;
            }
            
            /* Progress Bar */
            QProgressBar {
                border: 2px solid #e9ecef;
                border-radius: 8px;
                text-align: center;
                font-weight: 600;
                background-color: #f8f9fa;
            }
            
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #007bff, stop:1 #0056b3);
                border-radius: 6px;
            }
            
            /* Status Bar */
            QStatusBar {
                background-color: #f8f9fa;
                border-top: 1px solid #dee2e6;
                color: #6c757d;
                font-size: 13px;
            }
            
            /* Scroll Area */
            QScrollArea {
                border: none;
                background-color: transparent;
            }
            
            QScrollBar:vertical {
                background-color: #f8f9fa;
                width: 12px;
                border-radius: 6px;
            }
            
            QScrollBar::handle:vertical {
                background-color: #dee2e6;
                border-radius: 6px;
                min-height: 20px;
            }
            
            QScrollBar::handle:vertical:hover {
                background-color: #adb5bd;
            }
            
            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical {
                height: 0px;
            }
        """)
    
    def load_cover_image(self, image_path: str):
        """Load cover image and update preview"""
        try:
            self.cover_image_path = image_path
            
            # Load and display image
            pixmap = QPixmap(image_path)
            if not pixmap.isNull():
                # Scale image to fit label while maintaining aspect ratio
                scaled_pixmap = pixmap.scaled(
                    self.cover_image_label.size(),
                    Qt.KeepAspectRatio,
                    Qt.SmoothTransformation
                )
                self.cover_image_label.setPixmap(scaled_pixmap)
                
                # Update image info
                file_size = os.path.getsize(image_path) / 1024  # KB
                self.image_info_label.setText(
                    f"Size: {pixmap.width()}×{pixmap.height()}, "
                    f"File: {file_size:.1f} KB"
                )
                
                # Update capacity
                self.update_capacity()
                
                # Enable embed button if message exists
                self.update_embed_button_state()
                
            else:
                QMessageBox.warning(self, "Error", "Could not load image file.")
                
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error loading image: {e}")
    
    def load_stego_image(self, image_path: str):
        """Load stego image for extraction"""
        try:
            self.stego_image_path = image_path
            
            # Load and display image
            pixmap = QPixmap(image_path)
            if not pixmap.isNull():
                scaled_pixmap = pixmap.scaled(
                    self.stego_image_label.size(),
                    Qt.KeepAspectRatio,
                    Qt.SmoothTransformation
                )
                self.stego_image_label.setPixmap(scaled_pixmap)
                
                # Enable extract button
                self.extract_button.setEnabled(True)
                
            else:
                QMessageBox.warning(self, "Error", "Could not load image file.")
                
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error loading image: {e}")
    
    def on_message_changed(self):
        """Handle message text changes"""
        text = self.message_text.toPlainText()
        char_count = len(text)
        byte_count = len(text.encode('utf-8'))
        
        self.message_info_label.setText(
            f"Message: {char_count} characters, {byte_count} bytes"
        )
        
        self.update_embed_button_state()
        
        # Delay capacity update to avoid too frequent calculations
        self.capacity_timer.stop()
        self.capacity_timer.start(300)
    
    def update_capacity(self):
        """Update capacity information"""
        if not self.cover_image_path:
            self.capacity_label.setText("Capacity: No image loaded")
            return
        
        try:
            steg = LSBSteganography(bits_per_channel=self.bits_spin.value())
            capacity = steg.calculate_capacity(self.cover_image_path)
            
            message = self.message_text.toPlainText()
            message_size = len(message.encode('utf-8'))
            
            if message_size > capacity:
                self.capacity_label.setText(
                    f"⚠️ MESSAGE TOO LARGE!\nCapacity: {capacity:,} bytes\nMessage: {message_size:,} bytes"
                )
                self.capacity_label.setStyleSheet("""
                    QLabel {
                        background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                            stop:0 #fff5f5, stop:1 #fed7d7);
                        border: 2px solid #f56565;
                        border-radius: 12px;
                        padding: 16px;
                        font-weight: 700;
                        font-size: 15px;
                        color: #c53030;
                        min-height: 20px;
                    }
                """)
            else:
                usage_percent = (message_size / capacity * 100) if capacity > 0 else 0
                self.capacity_label.setText(
                    f"✅ Ready to embed\nCapacity: {capacity:,} bytes\nUsing: {message_size:,} bytes ({usage_percent:.1f}%)"
                )
                self.capacity_label.setStyleSheet("""
                    QLabel {
                        background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                            stop:0 #f0fff4, stop:1 #c6f6d5);
                        border: 2px solid #48bb78;
                        border-radius: 12px;
                        padding: 16px;
                        font-weight: 700;
                        font-size: 15px;
                        color: #2f855a;
                        min-height: 20px;
                    }
                """)
                
        except Exception as e:
            self.capacity_label.setText(f"Capacity: Error - {e}")
    
    def update_embed_button_state(self):
        """Update embed button enabled state"""
        has_image = self.cover_image_path is not None
        has_message = len(self.message_text.toPlainText().strip()) > 0
        self.embed_button.setEnabled(has_image and has_message)
    
    def embed_message(self):
        """Embed message in cover image"""
        if not self.cover_image_path:
            QMessageBox.warning(self, "Error", "Please select a cover image.")
            return
        
        message = self.message_text.toPlainText().strip()
        if not message:
            QMessageBox.warning(self, "Error", "Please enter a message to embed.")
            return
        
        # Get output file path
        output_path, _ = QFileDialog.getSaveFileName(
            self, "Save Stego Image", "",
            "PNG Files (*.png);;BMP Files (*.bmp)"
        )
        if not output_path:
            return
        
        # Validate password
        password = None
        if self.password_check.isChecked():
            password = self.password_edit.text().strip()
            if not password:
                QMessageBox.warning(self, "Error", "Please enter a password.")
                return
        
        # Start embedding in worker thread
        self.worker_thread = WorkerThread(
            'embed',
            cover_path=self.cover_image_path,
            message=message,
            output_path=output_path,
            password=password,
            compress=self.compress_check.isChecked(),
            bits=self.bits_spin.value()
        )
        
        self.worker_thread.finished.connect(self.on_embed_finished)
        self.worker_thread.progress.connect(self.progress_bar.setValue)
        
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        self.embed_button.setEnabled(False)
        self.statusBar().showMessage("Embedding message...")
        
        self.worker_thread.start()
    
    def on_embed_finished(self, success: bool, message: str):
        """Handle embed operation completion"""
        self.progress_bar.setVisible(False)
        self.embed_button.setEnabled(True)
        
        if success:
            self.statusBar().showMessage("Message embedded successfully!", 3000)
            QMessageBox.information(self, "Success", message)
        else:
            self.statusBar().showMessage("Embedding failed!", 3000)
            QMessageBox.critical(self, "Error", f"Embedding failed: {message}")
        
        self.worker_thread = None
    
    def extract_message(self):
        """Extract message from stego image"""
        if not self.stego_image_path:
            QMessageBox.warning(self, "Error", "Please select a stego image.")
            return
        
        # Get password if needed
        password = None
        if self.extract_password_check.isChecked():
            password = self.extract_password_edit.text().strip()
            if not password:
                QMessageBox.warning(self, "Error", "Please enter the password.")
                return
        
        # Start extraction in worker thread
        self.worker_thread = WorkerThread(
            'extract',
            stego_path=self.stego_image_path,
            password=password,
            bits=self.extract_bits_spin.value()
        )
        
        self.worker_thread.finished.connect(self.on_extract_finished)
        self.worker_thread.progress.connect(self.progress_bar.setValue)
        
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        self.extract_button.setEnabled(False)
        self.statusBar().showMessage("Extracting message...")
        
        self.worker_thread.start()
    
    def on_extract_finished(self, success: bool, message: str):
        """Handle extract operation completion"""
        self.progress_bar.setVisible(False)
        self.extract_button.setEnabled(True)
        
        if success:
            self.extracted_text.setPlainText(message)
            self.save_message_button.setEnabled(True)
            self.statusBar().showMessage("Message extracted successfully!", 3000)
        else:
            self.statusBar().showMessage("Extraction failed!", 3000)
            QMessageBox.critical(self, "Error", f"Extraction failed: {message}")
        
        self.worker_thread = None
    
    def save_extracted_message(self):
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
                QMessageBox.information(self, "Success", 
                                      f"Message saved to {file_path}")
            except Exception as e:
                QMessageBox.critical(self, "Error", 
                                   f"Error saving file: {e}")
    
    def browse_original_image(self):
        """Browse for original image in analysis tab"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select Original Image", "",
            "Image Files (*.png *.bmp *.tiff *.tif *.jpg *.jpeg)"
        )
        if file_path:
            self.original_path_edit.setText(file_path)
            self.update_analyze_button_state()
    
    def browse_stego_image(self):
        """Browse for stego image in analysis tab"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select Stego Image", "",
            "Image Files (*.png *.bmp *.tiff *.tif *.jpg *.jpeg)"
        )
        if file_path:
            self.stego_path_edit.setText(file_path)
            self.update_analyze_button_state()
    
    def update_analyze_button_state(self):
        """Update analyze button enabled state"""
        has_original = bool(self.original_path_edit.text().strip())
        has_stego = bool(self.stego_path_edit.text().strip())
        self.analyze_button.setEnabled(has_original and has_stego)
    
    def analyze_images(self):
        """Analyze image quality differences"""
        original_path = self.original_path_edit.text().strip()
        stego_path = self.stego_path_edit.text().strip()
        
        if not original_path or not stego_path:
            QMessageBox.warning(self, "Error", "Please select both images.")
            return
        
        # Start analysis in worker thread
        self.worker_thread = WorkerThread(
            'analyze',
            original_path=original_path,
            stego_path=stego_path,
            bits=self.analyze_bits_spin.value()
        )
        
        self.worker_thread.finished.connect(self.on_analyze_finished)
        self.worker_thread.progress.connect(self.progress_bar.setValue)
        
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        self.analyze_button.setEnabled(False)
        self.statusBar().showMessage("Analyzing images...")
        
        self.worker_thread.start()
    
    def on_analyze_finished(self, success: bool, message: str):
        """Handle analyze operation completion"""
        self.progress_bar.setVisible(False)
        self.analyze_button.setEnabled(True)
        
        if success:
            self.analysis_results.setPlainText(message)
            self.statusBar().showMessage("Analysis completed!", 3000)
        else:
            self.statusBar().showMessage("Analysis failed!", 3000)
            QMessageBox.critical(self, "Error", f"Analysis failed: {message}")
        
        self.worker_thread = None


def main():
    """Main entry point for GUI application"""
    app = QApplication(sys.argv)
    app.setApplicationName("Steganography Tool")
    app.setOrganizationName("Cryptography Project")
    
    # Set application icon if available
    try:
        app.setWindowIcon(QIcon("icon.png"))
    except:
        pass
    
    # Create and show main window
    window = SteganographyGUI()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
