# ui/main_window.py
"""
Main Application Window
PyQt6-based desktop application with tabs
"""

from PyQt6.QtWidgets import (QMainWindow, QTabWidget, QWidget, QVBoxLayout,
                             QMenuBar, QMenu, QStatusBar, QMessageBox)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QAction, QIcon

from ai_brain.utils.config import get_config
from ai_brain.ui.detection_widget import DetectionWidget
from ai_brain.ui.voice_detection_widget import VoiceDetectionWidget
from ai_brain.ui.training_widget import TrainingWidget
from ai_brain.ui.product_manager_widget import ProductManagerWidget
from ai_brain.ui.analytics_widget import AnalyticsWidget


class MainWindow(QMainWindow):
    """Main application window"""
    
    def __init__(self):
        super().__init__()
        
        self.config = get_config()
        
        # Window configuration
        self.setWindowTitle(self.config.get('app.window_title', 
                                            'GROCHENN Product Identifier'))
        
        # Window size
        window_size = self.config.get('ui.window_size', [1280, 720])
        self.resize(window_size[0], window_size[1])
        
        # Central widget with tabs
        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)
        
        # Create widgets
        self.setup_widgets()
        
        # Setup menu bar
        self.setup_menubar()
        
        # Setup status bar
        self.setup_statusbar()
        
        # Update timer for status bar
        self.status_timer = QTimer()
        self.status_timer.timeout.connect(self.update_status)
        self.status_timer.start(1000)  # Update every second
        
        print("[MAIN WINDOW] Application initialized")
    
    def setup_widgets(self):
        """Create and setup tab widgets"""
        
        # Detection Tab
        self.detection_widget = DetectionWidget()
        self.tabs.addTab(self.detection_widget, "🎥 Live Detection")
        
        # Voice Detection Tab (NEW!)
        self.voice_detection_widget = VoiceDetectionWidget()
        self.tabs.addTab(self.voice_detection_widget, "🎤 Voice Detection")
        
        # Training Tab
        self.training_widget = TrainingWidget()
        self.tabs.addTab(self.training_widget, "🎓 Train New Product")
        
        # Product Manager Tab
        self.product_manager_widget = ProductManagerWidget()
        self.tabs.addTab(self.product_manager_widget, "📦 Product Manager")
        
        # Analytics Tab
        self.analytics_widget = AnalyticsWidget()
        self.tabs.addTab(self.analytics_widget, "📊 Analytics & Logs")
        
        # Connect tab change signal
        self.tabs.currentChanged.connect(self.on_tab_changed)
    
    def setup_menubar(self):
        """Create menu bar"""
        menubar = self.menuBar()
        
        # File Menu
        file_menu = menubar.addMenu("&File")
        
        refresh_action = QAction("Refresh All", self)
        refresh_action.setShortcut("F5")
        refresh_action.triggered.connect(self.refresh_all)
        file_menu.addAction(refresh_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("Exit", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # View Menu
        view_menu = menubar.addMenu("&View")
        
        fullscreen_action = QAction("Toggle Fullscreen", self)
        fullscreen_action.setShortcut("F11")
        fullscreen_action.triggered.connect(self.toggle_fullscreen)
        view_menu.addAction(fullscreen_action)
        
        # Tools Menu
        tools_menu = menubar.addMenu("&Tools")
        
        reload_config_action = QAction("Reload Configuration", self)
        reload_config_action.triggered.connect(self.reload_configuration)
        tools_menu.addAction(reload_config_action)
        
        tools_menu.addSeparator()
        
        calibrate_disk_action = QAction("Calibrate Rotating Disk", self)
        calibrate_disk_action.triggered.connect(self.calibrate_disk)
        tools_menu.addAction(calibrate_disk_action)
        
        # Help Menu
        help_menu = menubar.addMenu("&Help")
        
        about_action = QAction("About", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
    
    def setup_statusbar(self):
        """Create status bar"""
        self.statusbar = QStatusBar()
        self.setStatusBar(self.statusbar)
        
        self.statusbar.showMessage("Ready")
    
    def on_tab_changed(self, index: int):
        """Handle tab change"""
        tab_names = ["Live Detection", "Voice Detection", "Train New Product", 
                    "Product Manager", "Analytics & Logs"]
        
        if index < len(tab_names):
            self.statusbar.showMessage(f"Switched to: {tab_names[index]}")
            
            # Stop detection when leaving detection tab
            if index != 0 and hasattr(self.detection_widget, 'stop_detection'):
                self.detection_widget.stop_detection()
            
            # Stop voice detection when leaving voice tab
            if index != 1 and hasattr(self.voice_detection_widget, 'stop_listening'):
                self.voice_detection_widget.stop_listening()
    
    def update_status(self):
        """Update status bar with current info"""
        # Get current tab
        current_index = self.tabs.currentIndex()
        
        # Update based on current tab
        if current_index == 0:  # Detection tab
            if hasattr(self.detection_widget, 'get_status'):
                status = self.detection_widget.get_status()
                self.statusbar.showMessage(status)
        elif current_index == 1:  # Voice Detection tab
            if hasattr(self.voice_detection_widget, 'is_listening'):
                status = "🎤 Listening..." if self.voice_detection_widget.is_listening else "Voice Detection Ready"
                self.statusbar.showMessage(status)
    
    def refresh_all(self):
        """Refresh all widgets"""
        print("[MAIN WINDOW] Refreshing all widgets...")
        
        # Refresh product manager
        if hasattr(self.product_manager_widget, 'refresh'):
            self.product_manager_widget.refresh()
        
        # Refresh analytics
        if hasattr(self.analytics_widget, 'refresh'):
            self.analytics_widget.refresh()
        
        self.statusbar.showMessage("All widgets refreshed", 3000)
    
    def toggle_fullscreen(self):
        """Toggle fullscreen mode"""
        if self.isFullScreen():
            self.showNormal()
        else:
            self.showFullScreen()
    
    def reload_configuration(self):
        """Reload configuration from file"""
        from ai_brain.utils.config import reload_config
        
        reload_config()
        self.statusbar.showMessage("Configuration reloaded", 3000)
        
        QMessageBox.information(self, "Configuration Reloaded",
                              "Configuration has been reloaded from file.\n"
                              "Restart application to apply all changes.")
    
    def calibrate_disk(self):
        """Calibrate rotating disk"""
        from ai_brain.hardware.disk_controller import get_disk_controller
        
        reply = QMessageBox.question(self, "Calibrate Disk",
                                    "Start disk calibration?\n\n"
                                    "This will test rotation and set home position.",
                                    QMessageBox.StandardButton.Yes | 
                                    QMessageBox.StandardButton.No)
        
        if reply == QMessageBox.StandardButton.Yes:
            disk = get_disk_controller()
            
            if disk.calibrate():
                QMessageBox.information(self, "Success",
                                      "Disk calibration completed successfully!")
            else:
                QMessageBox.warning(self, "Failed",
                                  "Disk calibration failed. Check connections.")
    
    def show_about(self):
        """Show about dialog"""
        about_text = f"""
        <h2>{self.config.get('app.name', 'GROCHENN Product Identifier')}</h2>
        <p><b>Version:</b> {self.config.get('app.version', '1.0.0')}</p>
        <p><b>Description:</b> AI-powered product detection and data logging system</p>
        
        <p><b>Features:</b></p>
        <ul>
            <li>Real-time product detection with YOLOv8</li>
            <li>Voice-based product ordering (Hindi/English/Hinglish)</li>
            <li>SKU-based product tracking</li>
            <li>Automated training pipeline with SAM2</li>
            <li>360° rotating disk capture</li>
            <li>JSON data logging and analytics</li>
        </ul>
        
        <p><b>Technologies:</b></p>
        <ul>
            <li>PyQt6 - Desktop UI</li>
            <li>YOLOv8 - Object Detection</li>
            <li>SAM2 - Image Segmentation</li>
            <li>OpenCV - Computer Vision</li>
            <li>PyTorch - Deep Learning</li>
        </ul>
        
        <p><i>Built with ❤️ by GROCHENN Team</i></p>
        """
        
        QMessageBox.about(self, "About", about_text)
    
    def closeEvent(self, event):
        """Handle window close event"""
        reply = QMessageBox.question(self, "Exit",
                                    "Are you sure you want to exit?",
                                    QMessageBox.StandardButton.Yes | 
                                    QMessageBox.StandardButton.No)
        
        if reply == QMessageBox.StandardButton.Yes:
            # Cleanup
            print("[MAIN WINDOW] Shutting down...")
            
            # Stop detection
            if hasattr(self.detection_widget, 'stop_detection'):
                self.detection_widget.stop_detection()
            
            # Stop voice detection
            if hasattr(self.voice_detection_widget, 'stop_listening'):
                self.voice_detection_widget.stop_listening()
            
            # Flush data logger
            from ai_brain.core.data_logger import get_data_logger
            logger = get_data_logger()
            logger.close()
            
            event.accept()
        else:
            event.ignore()
