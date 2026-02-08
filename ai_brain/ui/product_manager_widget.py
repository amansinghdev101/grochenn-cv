# ui/product_manager_widget.py
"""
Product Manager Widget
View, edit, and manage registered products
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QTableWidget, QTableWidgetItem,
                             QHeaderView, QMessageBox, QGroupBox)
from PyQt6.QtCore import Qt

from ai_brain.core.product_registry import get_product_registry


class ProductManagerWidget(QWidget):
    """Product manager tab widget"""
    
    def __init__(self):
        super().__init__()
        
        self.product_registry = get_product_registry()
        
        # UI setup
        self.setup_ui()
        
        # Load products
        self.refresh()
        
        print("[PRODUCT MANAGER] Initialized")
    
    def setup_ui(self):
        """Setup UI components"""
        layout = QVBoxLayout()
        
        # Header
        header_layout = QHBoxLayout()
        
        header = QLabel("📦 Product Manager")
        header.setStyleSheet("font-size: 24px; font-weight: bold;")
        header_layout.addWidget(header)
        
        header_layout.addStretch()
        
        # Refresh button
        refresh_btn = QPushButton("🔄 Refresh")
        refresh_btn.clicked.connect(self.refresh)
        header_layout.addWidget(refresh_btn)
        
        layout.addLayout(header_layout)
        
        # Statistics group
        stats_group = QGroupBox("Registry Statistics")
        stats_layout = QHBoxLayout()
        
        self.total_products_label = QLabel("Total: 0")
        stats_layout.addWidget(self.total_products_label)
        
        self.active_products_label = QLabel("Active: 0")
        stats_layout.addWidget(self.active_products_label)
        
        self.total_detections_label = QLabel("Total Detections: 0")
        stats_layout.addWidget(self.total_detections_label)
        
        stats_group.setLayout(stats_layout)
        layout.addWidget(stats_group)
        
        # Products table
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "SKU", "Product Name", "Category", "Class ID",
            "Training Images", "Detection Count", "Avg Confidence", "Date Added"
        ])
        
        # Table settings
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        
        layout.addWidget(self.table)
        
        # Action buttons
        button_layout = QHBoxLayout()
        
        self.view_details_btn = QPushButton("View Details")
        self.view_details_btn.clicked.connect(self.view_details)
        button_layout.addWidget(self.view_details_btn)
        
        self.delete_btn = QPushButton("Delete Product")
        self.delete_btn.clicked.connect(self.delete_product)
        self.delete_btn.setStyleSheet("background-color: #ff4444; color: white;")
        button_layout.addWidget(self.delete_btn)
        
        button_layout.addStretch()
        
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def refresh(self):
        """Refresh products table"""
        print("[PRODUCT MANAGER] Refreshing...")
        
        # Reload from database
        self.product_registry.reload()
        
        # Get products
        products = self.product_registry.get_all_products(active_only=False)
        
        # Update statistics
        stats = self.product_registry.get_statistics()
        self.total_products_label.setText(f"Total: {stats['total_products']}")
        self.active_products_label.setText(f"Active: {stats['active_products']}")
        self.total_detections_label.setText(f"Total Detections: {stats['total_detections']}")
        
        # Update table
        self.table.setRowCount(len(products))
        
        for i, product in enumerate(products):
            # SKU
            self.table.setItem(i, 0, QTableWidgetItem(product['sku']))
            
            # Product Name
            name_item = QTableWidgetItem(product['name'])
            if not product.get('active', True):
                name_item.setForeground(Qt.GlobalColor.gray)
            self.table.setItem(i, 1, name_item)
            
            # Category
            self.table.setItem(i, 2, QTableWidgetItem(product.get('category', 'N/A')))
            
            # Class ID
            class_id = str(product.get('class_id', 'N/A'))
            self.table.setItem(i, 3, QTableWidgetItem(class_id))
            
            # Training Images
            training_images = str(product.get('training_images', 0))
            self.table.setItem(i, 4, QTableWidgetItem(training_images))
            
            # Detection Count
            detection_count = str(product.get('detection_count', 0))
            self.table.setItem(i, 5, QTableWidgetItem(detection_count))
            
            # Avg Confidence
            avg_conf = product.get('model_confidence_avg', 0.0)
            conf_item = QTableWidgetItem(f"{avg_conf:.2f}")
            self.table.setItem(i, 6, conf_item)
            
            # Date Added
            date_added = product.get('date_added', 'N/A')
            if date_added != 'N/A':
                # Format date
                from datetime import datetime
                try:
                    dt = datetime.fromisoformat(date_added)
                    date_str = dt.strftime("%Y-%m-%d")
                except:
                    date_str = date_added
            else:
                date_str = 'N/A'
            self.table.setItem(i, 7, QTableWidgetItem(date_str))
        
        print(f"[PRODUCT MANAGER] Loaded {len(products)} products")
    
    def get_selected_product(self):
        """Get currently selected product"""
        selected_rows = self.table.selectedIndexes()
        if not selected_rows:
            return None
        
        row = selected_rows[0].row()
        sku = self.table.item(row, 0).text()
        
        return self.product_registry.find_by_sku(sku)
    
    def view_details(self):
        """View product details"""
        product = self.get_selected_product()
        
        if not product:
            QMessageBox.warning(self, "No Selection",
                              "Please select a product first!")
            return
        
        # Format details
        details = f"""
        <h2>{product['name']}</h2>
        
        <p><b>SKU:</b> {product['sku']}</p>
        <p><b>Category:</b> {product.get('category', 'N/A')}</p>
        <p><b>Class ID:</b> {product.get('class_id', 'N/A')}</p>
        
        <h3>Training Information</h3>
        <p><b>Training Images:</b> {product.get('training_images', 0)}</p>
        <p><b>Date Added:</b> {product.get('date_added', 'N/A')}</p>
        
        <h3>Detection Statistics</h3>
        <p><b>Total Detections:</b> {product.get('detection_count', 0)}</p>
        <p><b>Average Confidence:</b> {product.get('model_confidence_avg', 0.0):.2f}</p>
        <p><b>Last Detected:</b> {product.get('last_detected', 'Never')}</p>
        
        <h3>Status</h3>
        <p><b>Active:</b> {'Yes' if product.get('active', True) else 'No'}</p>
        """
        
        QMessageBox.information(self, f"Product Details: {product['name']}", details)
    
    def delete_product(self):
        """Delete selected product"""
        product = self.get_selected_product()
        
        if not product:
            QMessageBox.warning(self, "No Selection",
                              "Please select a product first!")
            return
        
        # Confirm deletion
        reply = QMessageBox.question(
            self, "Delete Product",
            f"Delete product '{product['name']}'?\n\n"
            f"SKU: {product['sku']}\n"
            f"This action cannot be undone!\n\n"
            f"Note: The trained model will not be affected,\n"
            f"but detection logging will stop for this product.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            if self.product_registry.delete_product(product['sku']):
                QMessageBox.information(self, "Success",
                                      f"Product '{product['name']}' deleted successfully!")
                self.refresh()
            else:
                QMessageBox.warning(self, "Failed",
                                  "Failed to delete product!")
