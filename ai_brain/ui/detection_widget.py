# ui/detection_widget.py
"""
Live Detection Widget
Real-time product detection and visualization
"""

import cv2
import numpy as np
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QPushButton, QSlider, QCheckBox, QGroupBox)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QImage, QPixmap

from ai_brain.core.detection_engine import get_detection_engine
from ai_brain.core.camera_manager import CameraManager
from ai_brain.utils.config import get_config


class DetectionWidget(QWidget):
    """Live detection tab widget"""
    
    detection_signal = pyqtSignal(dict)  # Emit detection events
    
    def __init__(self):
        super().__init__()
        
        self.config = get_config()
        self.detection_engine = None
        self.camera = None
        self.is_running = False
        
        # UI setup
        self.setup_ui()
        
        # Timer for frame updates
        self.frame_timer = QTimer()
        self.frame_timer.timeout.connect(self.update_frame)
        
        print("[DETECTION WIDGET] Initialized")
    
    def setup_ui(self):
        """Setup UI components"""
        layout = QVBoxLayout()
        
        # Video display
        self.video_label = QLabel()
        self.video_label.setMinimumSize(640, 480)
        self.video_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.video_label.setStyleSheet("QLabel { background-color: black; }")
        self.video_label.setText("Camera feed will appear here")
        layout.addWidget(self.video_label)
        
        # Controls
        controls_layout = QHBoxLayout()
        
        # Start/Stop button
        self.start_btn = QPushButton("▶ Start Detection")
        self.start_btn.clicked.connect(self.toggle_detection)
        self.start_btn.setMinimumHeight(40)
        controls_layout.addWidget(self.start_btn)
        
        # Settings group
        settings_group = QGroupBox("Settings")
        settings_layout = QVBoxLayout()
        
        # Confidence threshold slider
        conf_layout = QHBoxLayout()
        conf_layout.addWidget(QLabel("Confidence:"))
        self.confidence_slider = QSlider(Qt.Orientation.Horizontal)
        self.confidence_slider.setMinimum(10)
        self.confidence_slider.setMaximum(95)
        self.confidence_slider.setValue(70)
        self.confidence_slider.valueChanged.connect(self.on_confidence_changed)
        conf_layout.addWidget(self.confidence_slider)
        self.confidence_label = QLabel("0.70")
        conf_layout.addWidget(self.confidence_label)
        settings_layout.addLayout(conf_layout)
        
        # Show FPS checkbox
        self.show_fps_checkbox = QCheckBox("Show FPS")
        self.show_fps_checkbox.setChecked(
            self.config.get('ui.show_fps', True)
        )
        settings_layout.addWidget(self.show_fps_checkbox)
        
        # Show confidence checkbox
        self.show_conf_checkbox = QCheckBox("Show Confidence")
        self.show_conf_checkbox.setChecked(
            self.config.get('ui.show_confidence', True)
        )
        settings_layout.addWidget(self.show_conf_checkbox)
        
        # Log detections checkbox
        self.log_detections_checkbox = QCheckBox("Log Detections")
        self.log_detections_checkbox.setChecked(True)
        settings_layout.addWidget(self.log_detections_checkbox)
        
        settings_group.setLayout(settings_layout)
        controls_layout.addWidget(settings_group)
        
        # Stats group
        stats_group = QGroupBox("Statistics")
        stats_layout = QVBoxLayout()
        
        self.fps_label = QLabel("FPS: --")
        stats_layout.addWidget(self.fps_label)
        
        self.detections_label = QLabel("Detections: 0")
        stats_layout.addWidget(self.detections_label)
        
        self.current_products_label = QLabel("Products detected: None")
        stats_layout.addWidget(self.current_products_label)
        
        stats_group.setLayout(stats_layout)
        controls_layout.addWidget(stats_group)
        
        layout.addLayout(controls_layout)
        
        self.setLayout(layout)
    
    def toggle_detection(self):
        """Start or stop detection"""
        if self.is_running:
            self.stop_detection()
        else:
            self.start_detection()
    
    def start_detection(self):
        """Start detection"""
        print("[DETECTION] Starting...")
        
        try:
            # Initialize camera
            if self.camera is None:
                self.camera = CameraManager()
            
            # Initialize detection engine
            if self.detection_engine is None:
                self.detection_engine = get_detection_engine()
            
            # Update button
            self.start_btn.setText("⏸ Stop Detection")
            self.start_btn.setStyleSheet("QPushButton { background-color: #ff4444; }")
            
            # Start timer (30 FPS target)
            self.frame_timer.start(33)
            
            self.is_running = True
            print("[DETECTION] Started")
            
        except Exception as e:
            print(f"❌ Failed to start detection: {e}")
            self.video_label.setText(f"Error: {e}\n\nCheck camera connection")
    
    def stop_detection(self):
        """Stop detection"""
        print("[DETECTION] Stopping...")
        
        # Stop timer
        self.frame_timer.stop()
        
        # Update button
        self.start_btn.setText("▶ Start Detection")
        self.start_btn.setStyleSheet("")
        
        # Clear video label
        self.video_label.setText("Camera feed stopped")
        
        self.is_running = False
        print("[DETECTION] Stopped")
    
    def update_frame(self):
        """Update video frame"""
        if not self.is_running or self.camera is None:
            return
        
        try:
            # Read frame
            ret, frame = self.camera.read()
            
            if not ret:
                print("❌ Failed to read frame")
                return
            
            # Perform detection
            detections = self.detection_engine.detect(
                frame,
                log_detections=self.log_detections_checkbox.isChecked()
            )
            
            # Draw detections
            if detections:
                frame = self.detection_engine.draw_detections(
                    frame,
                    detections,
                    show_confidence=self.show_conf_checkbox.isChecked()
                )
                
                # Update current products label
                products = [d['product_name'] for d in detections]
                unique_products = list(set(products))
                self.current_products_label.setText(
                    f"Products detected: {', '.join(unique_products)}"
                )
            else:
                self.current_products_label.setText("Products detected: None")
            
            # Draw FPS
            if self.show_fps_checkbox.isChecked():
                frame = self.detection_engine.draw_fps(frame)
            
            # Update stats
            stats = self.detection_engine.get_statistics()
            self.fps_label.setText(f"FPS: {int(stats['fps'])}")
            self.detections_label.setText(f"Detections: {stats['total_detections']}")
            
            # Convert frame to Qt format
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            h, w, ch = frame_rgb.shape
            bytes_per_line = ch * w
            qt_image = QImage(frame_rgb.data, w, h, bytes_per_line, 
                            QImage.Format.Format_RGB888)
            
            # Scale to fit label
            scaled_pixmap = QPixmap.fromImage(qt_image).scaled(
                self.video_label.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            
            # Update label
            self.video_label.setPixmap(scaled_pixmap)
            
        except Exception as e:
            print(f"❌ Frame update error: {e}")
    
    def on_confidence_changed(self, value):
        """Handle confidence slider change"""
        conf = value / 100.0
        self.confidence_label.setText(f"{conf:.2f}")
        
        if self.detection_engine:
            self.detection_engine.set_confidence_threshold(conf)
    
    def get_status(self) -> str:
        """Get current status string"""
        if self.is_running:
            stats = self.detection_engine.get_statistics()
            return f"Detection Active | FPS: {int(stats['fps'])} | Detections: {stats['total_detections']}"
        else:
            return "Detection Stopped"
