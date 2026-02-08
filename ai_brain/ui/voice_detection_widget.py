# ui/voice_detection_widget.py
"""
Voice Detection Widget
Dedicated tab for voice-based product ordering
Shows both raw recognition and parsed interpretation
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QPushButton, QTextEdit, QGroupBox, QSplitter)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QFont

from ai_brain.core.audio_detector import get_audio_detector
from ai_brain.core.product_registry import get_product_registry


class VoiceDetectionWidget(QWidget):
    """Voice detection tab widget"""
    
    # Qt Signal for thread-safe UI updates
    voice_command_signal = pyqtSignal(dict)
    
    def __init__(self):
        super().__init__()
        
        self.audio_detector = None
        self.product_registry = None
        self.is_listening = False
        
        # Connect signal to slot
        self.voice_command_signal.connect(self._update_displays)
        
        # UI setup
        self.setup_ui()
        
        print("[VOICE WIDGET] Initialized")
    
    def setup_ui(self):
        """Setup UI components"""
        layout = QVBoxLayout()
        
        # Header
        header = QLabel("🎤 Voice Detection & Ordering")
        header.setStyleSheet("font-size: 24px; font-weight: bold; color: #2196F3;")
        layout.addWidget(header)
        
        # Instructions
        instructions = QLabel(
            "<b>How to use:</b><br>"
            "1. Click 'Start Listening'<br>"
            "2. Speak your order clearly (e.g., '10 packet Maggie', 'do kilo chawal')<br>"
            "3. See raw recognition and parsed interpretation below<br>"
            "4. Supports Hindi, English, and Hinglish!"
        )
        instructions.setWordWrap(True)
        instructions.setStyleSheet("background-color: #e3f2fd; padding: 10px; border-radius: 5px;")
        layout.addWidget(instructions)
        
        # Control buttons
        button_layout = QHBoxLayout()
        
        self.start_btn = QPushButton("🎤 Start Listening")
        self.start_btn.clicked.connect(self.toggle_listening)
        self.start_btn.setMinimumHeight(50)
        self.start_btn.setStyleSheet(
            "font-size: 16px; font-weight: bold; "
            "background-color: #4CAF50; color: white; border-radius: 5px;"
        )
        button_layout.addWidget(self.start_btn)
        
        self.clear_btn = QPushButton("🗑️ Clear All")
        self.clear_btn.clicked.connect(self.clear_all)
        self.clear_btn.setMinimumHeight(50)
        self.clear_btn.setStyleSheet("font-size: 14px;")
        button_layout.addWidget(self.clear_btn)
        
        layout.addLayout(button_layout)
        
        # Status indicator
        self.status_label = QLabel("⏸️ Not listening")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet(
            "font-size: 18px; font-weight: bold; "
            "padding: 10px; background-color: #f5f5f5; border-radius: 5px;"
        )
        layout.addWidget(self.status_label)
        
        # Create splitter for two panels
        splitter = QSplitter(Qt.Orientation.Vertical)
        
        # Raw Recognition Panel
        raw_group = QGroupBox("📝 Raw Speech Recognition")
        raw_group.setStyleSheet("QGroupBox { font-weight: bold; font-size: 14px; }")
        raw_layout = QVBoxLayout()
        
        self.raw_display = QTextEdit()
        self.raw_display.setReadOnly(True)
        self.raw_display.setPlaceholderText(
            "Raw speech recognition will appear here...\n"
            "Example: 'do packet Maggie' or '10 kilo rice'"
        )
        self.raw_display.setStyleSheet(
            "background-color: #fff8e1; color: #000; "
            "font-family: 'Consolas', 'Courier New', monospace; "
            "font-size: 13px; padding: 10px;"
        )
        raw_layout.addWidget(self.raw_display)
        raw_group.setLayout(raw_layout)
        splitter.addWidget(raw_group)
        
        # Parsed Interpretation Panel
        parsed_group = QGroupBox("🎯 Parsed Interpretation")
        parsed_group.setStyleSheet("QGroupBox { font-weight: bold; font-size: 14px; }")
        parsed_layout = QVBoxLayout()
        
        self.parsed_display = QTextEdit()
        self.parsed_display.setReadOnly(True)
        self.parsed_display.setPlaceholderText(
            "Parsed product orders will appear here...\n"
            "Shows: Product, Quantity, Unit, and Match Status"
        )
        self.parsed_display.setStyleSheet(
            "background-color: #e8f5e9; color: #000; "
            "font-family: 'Segoe UI', Arial, sans-serif; "
            "font-size: 13px; padding: 10px;"
        )
        parsed_layout.addWidget(self.parsed_display)
        parsed_group.setLayout(parsed_layout)
        splitter.addWidget(parsed_group)
        
        # Set splitter sizes (50-50)
        splitter.setSizes([300, 300])
        
        layout.addWidget(splitter)
        
        self.setLayout(layout)
    
    def toggle_listening(self):
        """Toggle voice listening on/off"""
        if self.is_listening:
            self.stop_listening()
        else:
            self.start_listening()
    
    def start_listening(self):
        """Start voice detection"""
        if self.is_listening:
            return
        
        print("[VOICE] Starting voice detection...")
        
        try:
            # Initialize audio detector
            if self.audio_detector is None:
                self.audio_detector = get_audio_detector()
                if not self.audio_detector.initialize():
                    self.show_error(
                        "❌ Audio initialization failed!\n\n"
                        "Install dependencies:\n"
                        "pip install SpeechRecognition pyaudio\n\n"
                        "Windows users:\n"
                        "pip install pipwin\n"
                        "pipwin install pyaudio"
                    )
                    return
            
            # Initialize product registry
            if self.product_registry is None:
                self.product_registry = get_product_registry()
                print(f"[VOICE] Product registry initialized with {len(self.product_registry.get_all_products())} products")
            
            # Start continuous listening
            self.audio_detector.listen_continuous(self.on_voice_command)
            self.is_listening = True
            
            # Update UI
            self.start_btn.setText("⏸️ Stop Listening")
            self.start_btn.setStyleSheet(
                "font-size: 16px; font-weight: bold; "
                "background-color: #f44336; color: white; border-radius: 5px;"
            )
            self.status_label.setText("🎤 Listening... Speak now!")
            self.status_label.setStyleSheet(
                "font-size: 18px; font-weight: bold; "
                "padding: 10px; background-color: #c8e6c9; border-radius: 5px; "
                "color: #2e7d32;"
            )
            
            # Add welcome message
            self.raw_display.append(
                "="*60 + "\n"
                "🎤 Voice Detection Started!\n"
                "="*60 + "\n"
                "Speak your order clearly...\n"
                "Examples: '10 packet Maggie', 'do kilo chawal'\n"
                "---\n\n"
            )
            
            print("[VOICE] ✓ Voice detection started")
            
        except Exception as e:
            print(f"[VOICE] ❌ Error: {e}")
            self.show_error(f"Error starting voice detection:\n{e}")
    
    def stop_listening(self):
        """Stop voice detection"""
        if not self.is_listening:
            return
        
        print("[VOICE] Stopping voice detection...")
        
        if self.audio_detector:
            self.audio_detector.stop_listening()
        
        self.is_listening = False
        
        # Update UI
        self.start_btn.setText("🎤 Start Listening")
        self.start_btn.setStyleSheet(
            "font-size: 16px; font-weight: bold; "
            "background-color: #4CAF50; color: white; border-radius: 5px;"
        )
        self.status_label.setText("⏸️ Not listening")
        self.status_label.setStyleSheet(
            "font-size: 18px; font-weight: bold; "
            "padding: 10px; background-color: #f5f5f5; border-radius: 5px;"
        )
        
        self.raw_display.append(
            "\n" + "="*60 + "\n"
            "⏸️ Voice Detection Stopped\n"
            "="*60 + "\n\n"
        )
        
        print("[VOICE] ✓ Voice detection stopped")
    
    def on_voice_command(self, command: dict):
        """
        Handle voice command (called from background thread)
        Emit Qt signal for thread-safe UI update
        
        Args:
            command: Dictionary with product_name, quantity, unit, original_text
        """
        print(f"[VOICE WIDGET] Received command: {command}")
        
        # Emit signal (Qt will handle thread-safety automatically)
        try:
            self.voice_command_signal.emit(command)
            print(f"[VOICE WIDGET] Signal emitted successfully")
        except Exception as e:
            print(f"[VOICE WIDGET] ❌ Error emitting signal: {e}")
            import traceback
            traceback.print_exc()
    
    def _update_displays(self, command: dict):
        """
        Update both raw and parsed displays (runs in main thread via Qt signal)
        
        Args:
            command: Dictionary with product_name, quantity, unit, original_text
        """
        try:
            print(f"[VOICE WIDGET] _update_displays called with: {command}")
            
            original_text = command.get('original_text', '')
            product_name = command.get('product_name', '')
            quantity = command.get('quantity', 0)
            unit = command.get('unit', '')
            
            if not original_text:
                print("[VOICE WIDGET] ⚠️ Empty original_text, skipping update")
                return
            
            # Update RAW display
            from datetime import datetime
            timestamp = datetime.now().strftime("%H:%M:%S")
            
            self.raw_display.append(
                f"[{timestamp}] 🎤 Heard:\n"
                f"   '{original_text}'\n"
                f"---\n\n"
            )
            
            # Auto-scroll raw display
            cursor = self.raw_display.textCursor()
            cursor.movePosition(cursor.MoveOperation.End)
            self.raw_display.setTextCursor(cursor)
            
            # Update PARSED display
            # Try to find matching product in registry
            product = self.product_registry.find_by_name(product_name)
            
            if product:
                # Product found!
                parsed_text = (
                    f"[{timestamp}] ✅ ORDER RECOGNIZED:\n"
                    f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                    f"📦 Product: {product['name']}\n"
                    f"🏷️  SKU: {product['sku']}\n"
                    f"📊 Quantity: {quantity} {unit}\n"
                    f"💬 Original: '{original_text}'\n"
                    f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
                )
                self.parsed_display.append(parsed_text)
                
                # Log the order
                print(f"[VOICE ORDER] ✅ {product['name']}: {quantity} {unit}")
                
            else:
                # Product not found
                parsed_text = (
                    f"[{timestamp}] ⚠️ PRODUCT NOT FOUND:\n"
                    f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                    f"🔍 Detected: {product_name}\n"
                    f"📊 Quantity: {quantity} {unit}\n"
                    f"💬 Original: '{original_text}'\n"
                    f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                    f"💡 Suggestion: Train this product first!\n"
                    f"   Go to Training tab → Train '{product_name}'\n"
                    f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
                )
                self.parsed_display.append(parsed_text)
                
                print(f"[VOICE ORDER] ⚠️ Product not found: {product_name}")
            
            # Auto-scroll parsed display
            cursor = self.parsed_display.textCursor()
            cursor.movePosition(cursor.MoveOperation.End)
            self.parsed_display.setTextCursor(cursor)
            
            print(f"[VOICE WIDGET] ✓ Displays updated successfully")
            
        except Exception as e:
            print(f"[VOICE WIDGET] ❌ Error in _update_displays: {e}")
            import traceback
            traceback.print_exc()
            # Show error in UI
            try:
                self.raw_display.append(f"\n❌ ERROR updating display: {e}\n")
                self.parsed_display.append(f"\n❌ ERROR: {e}\n")
            except:
                pass  # If even error display fails, just log it
    
    def clear_all(self):
        """Clear both displays"""
        self.raw_display.clear()
        self.parsed_display.clear()
        print("[VOICE] Displays cleared")
    
    def show_error(self, message: str):
        """Show error message in displays"""
        self.raw_display.append(f"\n❌ ERROR:\n{message}\n\n")
        self.parsed_display.append(f"\n❌ ERROR:\n{message}\n\n")

