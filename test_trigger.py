"""
Test Trigger System
Terminal-based testing for trigger listener
"""

import sys
import time
from PyQt6.QtWidgets import QApplication
from ai_brain.ui.main_window import MainWindow


def main():
    """Test trigger system"""
    print("\n" + "="*70)
    print("🎯 TRIGGER SYSTEM TEST")
    print("="*70)
    print("\nStarting application...")
    print("\n📝 INSTRUCTIONS:")
    print("  1. Click 'Tools' → 'Enable Trigger System' in the menu")
    print("  2. Type commands in this terminal:")
    print("     - 'c' or 'Capture' → Start camera detection")
    print("     - 'v' or 'Voice'   → Start voice detection")
    print("  3. Detection will auto-stop after 10 seconds of no commands")
    print("  4. New command within 10 seconds will reset the timer")
    print("="*70 + "\n")
    
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

