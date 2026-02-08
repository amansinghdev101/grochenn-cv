# ui/training_widget.py
"""
Training Widget
Interface for training new products
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QLineEdit, QComboBox, QTextEdit,
                             QGroupBox, QCheckBox, QProgressBar, QMessageBox)
from PyQt6.QtCore import Qt, QThread, pyqtSignal

from ai_brain.training.auto_trainer import get_auto_trainer


class TrainingThread(QThread):
    """Background thread for training"""
    
    log_signal = pyqtSignal(str)
    progress_signal = pyqtSignal(int)
    finished_signal = pyqtSignal(bool)
    
    def __init__(self, product_name, category, use_rotation, manual_capture):
        super().__init__()
        self.product_name = product_name
        self.category = category
        self.use_rotation = use_rotation
        self.manual_capture = manual_capture
    
    def run(self):
        """Run training in background"""
        try:
            self.log_signal.emit(f"Starting training for: {self.product_name}\n")
            
            trainer = get_auto_trainer()
            success = trainer.train_new_product(
                self.product_name,
                self.category,
                use_rotation=self.use_rotation,
                manual_capture=self.manual_capture
            )
            
            self.finished_signal.emit(success)
            
        except Exception as e:
            self.log_signal.emit(f"\n❌ Error: {e}\n")
            self.finished_signal.emit(False)


class ExistingDatasetThread(QThread):
    """Background thread for training existing dataset"""
    
    log_signal = pyqtSignal(str)
    progress_signal = pyqtSignal(int)
    finished_signal = pyqtSignal(bool)
    
    def __init__(self, product_name, category):
        super().__init__()
        self.product_name = product_name
        self.category = category
    
    def run(self):
        """Run training on existing dataset"""
        try:
            self.log_signal.emit(f"Training existing dataset: {self.product_name}\n")
            
            trainer = get_auto_trainer()
            success = trainer.train_existing_dataset(
                self.product_name,
                self.category
            )
            
            self.finished_signal.emit(success)
            
        except Exception as e:
            self.log_signal.emit(f"\n❌ Error: {e}\n")
            self.finished_signal.emit(False)


class TrainingWidget(QWidget):
    """Training tab widget"""
    
    def __init__(self):
        super().__init__()
        
        self.training_thread = None
        self.is_training = False
        
        # UI setup
        self.setup_ui()
        
        print("[TRAINING WIDGET] Initialized")
    
    def setup_ui(self):
        """Setup UI components"""
        layout = QVBoxLayout()
        
        # Header
        header = QLabel("🎓 Train New Product")
        header.setStyleSheet("font-size: 24px; font-weight: bold;")
        layout.addWidget(header)
        
        # Product information group
        info_group = QGroupBox("Product Information")
        info_layout = QVBoxLayout()
        
        # Product name
        name_layout = QHBoxLayout()
        name_layout.addWidget(QLabel("Product Name:"))
        self.product_name_input = QLineEdit()
        self.product_name_input.setPlaceholderText("e.g., Chings Noodles")
        name_layout.addWidget(self.product_name_input)
        info_layout.addLayout(name_layout)
        
        # Category
        category_layout = QHBoxLayout()
        category_layout.addWidget(QLabel("Category:"))
        self.category_combo = QComboBox()
        self.category_combo.addItems(["General", "Food", "Beverage", "Snacks", 
                                     "Household", "Personal Care", "Other"])
        self.category_combo.setEditable(True)
        category_layout.addWidget(self.category_combo)
        info_layout.addLayout(category_layout)
        
        info_group.setLayout(info_layout)
        layout.addWidget(info_group)
        
        # Capture settings group
        capture_group = QGroupBox("Capture Settings")
        capture_layout = QVBoxLayout()
        
        self.use_rotation_checkbox = QCheckBox("Use Rotating Disk (360° capture)")
        self.use_rotation_checkbox.setChecked(True)
        capture_layout.addWidget(self.use_rotation_checkbox)
        
        self.manual_capture_checkbox = QCheckBox("Manual Capture Mode (press 's' to save)")
        self.manual_capture_checkbox.setChecked(False)
        capture_layout.addWidget(self.manual_capture_checkbox)
        
        capture_group.setLayout(capture_layout)
        layout.addWidget(capture_group)
        
        # Instructions
        instructions = QLabel(
            "<b>Training Options:</b><br>"
            "<b>Option 1 - New Product (Full Pipeline):</b><br>"
            "1. Enter product name and category<br>"
            "2. Click 'Start Training'<br>"
            "3. Images captured → Auto-labeled → Trained<br><br>"
            "<b>Option 2 - Existing Dataset:</b><br>"
            "1. Enter product name (with existing images/labels)<br>"
            "2. Click 'Train Existing Dataset'<br>"
            "3. Skips capture/labeling → Directly trains<br>"
            "   (Useful if you already captured and labeled images)"
        )
        instructions.setWordWrap(True)
        instructions.setStyleSheet("background-color: #e8f4f8; padding: 10px; border-radius: 5px;")
        layout.addWidget(instructions)
        
        # Progress
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)
        
        # Log output
        self.log_output = QTextEdit()
        self.log_output.setReadOnly(True)
        self.log_output.setMaximumHeight(200)
        self.log_output.setStyleSheet("background-color: #000; color: #0f0; font-family: monospace;")
        layout.addWidget(self.log_output)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        self.start_btn = QPushButton("▶ Start Training")
        self.start_btn.clicked.connect(self.start_training)
        self.start_btn.setMinimumHeight(40)
        self.start_btn.setStyleSheet("font-size: 14px; font-weight: bold; background-color: #4CAF50; color: white;")
        button_layout.addWidget(self.start_btn)
        
        self.train_existing_btn = QPushButton("🔄 Train Existing Dataset")
        self.train_existing_btn.clicked.connect(self.train_existing_dataset)
        self.train_existing_btn.setMinimumHeight(40)
        self.train_existing_btn.setStyleSheet("font-size: 14px; font-weight: bold; background-color: #2196F3; color: white;")
        self.train_existing_btn.setToolTip("Train using already captured and labeled images")
        button_layout.addWidget(self.train_existing_btn)
        
        self.clear_log_btn = QPushButton("Clear Log")
        self.clear_log_btn.clicked.connect(self.log_output.clear)
        button_layout.addWidget(self.clear_log_btn)
        
        layout.addLayout(button_layout)
        
        # Stretch
        layout.addStretch()
        
        self.setLayout(layout)
    
    def start_training(self):
        """Start training process"""
        if self.is_training:
            QMessageBox.warning(self, "Training in Progress",
                              "Training is already in progress!")
            return
        
        # Validate input
        product_name = self.product_name_input.text().strip()
        if not product_name:
            QMessageBox.warning(self, "Invalid Input",
                              "Please enter a product name!")
            return
        
        category = self.category_combo.currentText().strip()
        use_rotation = self.use_rotation_checkbox.isChecked()
        manual_capture = self.manual_capture_checkbox.isChecked()
        
        # Confirm
        reply = QMessageBox.question(
            self, "Start Training",
            f"Start training for:\n\n"
            f"Product: {product_name}\n"
            f"Category: {category}\n"
            f"Rotating Disk: {'Yes' if use_rotation else 'No'}\n"
            f"Manual Capture: {'Yes' if manual_capture else 'No'}\n\n"
            f"This process may take 10-30 minutes.\n"
            f"Continue?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply != QMessageBox.StandardButton.Yes:
            return
        
        # Start training thread
        self.is_training = True
        self.start_btn.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 0)  # Indeterminate progress
        
        self.log_output.clear()
        self.append_log(f"[{product_name}] Training started...\n")
        
        self.training_thread = TrainingThread(
            product_name, category, use_rotation, manual_capture
        )
        
        self.training_thread.log_signal.connect(self.append_log)
        self.training_thread.progress_signal.connect(self.update_progress)
        self.training_thread.finished_signal.connect(self.training_finished)
        
        self.training_thread.start()
    
    def train_existing_dataset(self):
        """Train existing dataset without capture"""
        if self.is_training:
            QMessageBox.warning(self, "Training in Progress",
                              "Training is already in progress!")
            return
        
        # Validate input
        product_name = self.product_name_input.text().strip()
        if not product_name:
            QMessageBox.warning(self, "Invalid Input",
                              "Please enter a product name!")
            return
        
        category = self.category_combo.currentText().strip()
        
        # Confirm
        reply = QMessageBox.question(
            self, "Train Existing Dataset",
            f"Train existing dataset for:\n\n"
            f"Product: {product_name}\n"
            f"Category: {category}\n\n"
            f"This will skip image capture and labeling.\n"
            f"Make sure images and labels already exist in:\n"
            f"  dataset/{product_name}/images/raw/\n"
            f"  dataset/{product_name}/labels/raw/\n\n"
            f"Continue?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply != QMessageBox.StandardButton.Yes:
            return
        
        # Start training thread
        self.is_training = True
        self.start_btn.setEnabled(False)
        self.train_existing_btn.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 0)  # Indeterminate progress
        
        self.log_output.clear()
        self.append_log(f"[{product_name}] Training existing dataset...\n")
        
        self.training_thread = ExistingDatasetThread(product_name, category)
        
        self.training_thread.log_signal.connect(self.append_log)
        self.training_thread.progress_signal.connect(self.update_progress)
        self.training_thread.finished_signal.connect(self.training_finished)
        
        self.training_thread.start()
    
    def append_log(self, message: str):
        """Append message to log output"""
        self.log_output.append(message)
        
        # Auto-scroll to bottom
        scrollbar = self.log_output.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
    
    def update_progress(self, value: int):
        """Update progress bar"""
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(value)
    
    def training_finished(self, success: bool):
        """Handle training completion"""
        self.is_training = False
        self.start_btn.setEnabled(True)
        self.train_existing_btn.setEnabled(True)
        self.progress_bar.setVisible(False)
        
        if success:
            self.append_log("\n✅ Training completed successfully!\n")
            QMessageBox.information(
                self, "Success",
                f"Training completed successfully!\n\n"
                f"Product: {self.product_name_input.text()}\n"
                f"The model has been updated and the product is now registered.\n\n"
                f"Go to the 'Live Detection' tab to test it!"
            )
            
            # Clear form
            self.product_name_input.clear()
            self.category_combo.setCurrentIndex(0)
        else:
            self.append_log("\n❌ Training failed. Check log for errors.\n")
            QMessageBox.warning(
                self, "Training Failed",
                "Training failed. Please check the log output for details."
            )
