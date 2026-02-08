#!/usr/bin/env python3
"""
GROCHENN - AI Product Detection System
Main application launcher

Usage:
    python main.py              # Launch GUI application
    python main.py --cli        # CLI mode (future)
"""

import sys
import os
from pathlib import Path

# Add project root to Python path
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

def check_dependencies():
    """Check करें कि सभी required packages installed हैं"""
    missing_packages = []
    
    try:
        import cv2
    except ImportError:
        missing_packages.append("opencv-python")
    
    try:
        from PyQt6.QtWidgets import QApplication
    except ImportError:
        missing_packages.append("PyQt6")
    
    try:
        from ultralytics import YOLO
    except ImportError:
        missing_packages.append("ultralytics")
    
    try:
        import yaml
    except ImportError:
        missing_packages.append("PyYAML")
    
    if missing_packages:
        print("❌ Missing required packages:")
        for pkg in missing_packages:
            print(f"   - {pkg}")
        print("\n💡 Install करें:")
        print("   pip install -r requirements.txt\n")
        return False
    
    return True


def main():
    """Main application entry point"""
    print("="*60)
    print("🚀 GROCHENN - AI Product Detection System")
    print("="*60)
    print()
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    print("✓ All dependencies installed")
    print()
    
    # Import PyQt6 application
    try:
        from PyQt6.QtWidgets import QApplication
        from ai_brain.ui.main_window import MainWindow
        
        # Create Qt Application
        app = QApplication(sys.argv)
        app.setApplicationName("GROCHENN Product Identifier")
        app.setOrganizationName("GROCHENN")
        
        # Create and show main window
        window = MainWindow()
        window.show()
        
        # Start event loop
        sys.exit(app.exec())
        
    except Exception as e:
        print(f"❌ Error starting application: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
