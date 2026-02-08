# ui/analytics_widget.py
"""
Analytics Widget
Detection logs, statistics, and data export
"""

from datetime import datetime, timedelta
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QTableWidget, QTableWidgetItem,
                             QHeaderView, QGroupBox, QComboBox, QFileDialog,
                             QMessageBox, QDateEdit)
from PyQt6.QtCore import Qt, QDate

from ai_brain.core.data_logger import get_data_logger
from ai_brain.core.product_registry import get_product_registry


class AnalyticsWidget(QWidget):
    """Analytics and logs tab widget"""
    
    def __init__(self):
        super().__init__()
        
        self.data_logger = get_data_logger()
        self.product_registry = get_product_registry()
        
        # UI setup
        self.setup_ui()
        
        # Load today's logs
        self.load_today_logs()
        
        print("[ANALYTICS] Initialized")
    
    def setup_ui(self):
        """Setup UI components"""
        layout = QVBoxLayout()
        
        # Header
        header = QLabel("📊 Analytics & Detection Logs")
        header.setStyleSheet("font-size: 24px; font-weight: bold;")
        layout.addWidget(header)
        
        # Statistics group
        stats_group = QGroupBox("Session Statistics")
        stats_layout = QHBoxLayout()
        
        self.session_detections_label = QLabel("Session Detections: 0")
        stats_layout.addWidget(self.session_detections_label)
        
        self.unique_products_label = QLabel("Unique Products: 0")
        stats_layout.addWidget(self.unique_products_label)
        
        self.buffer_size_label = QLabel("Buffer: 0")
        stats_layout.addWidget(self.buffer_size_label)
        
        stats_group.setLayout(stats_layout)
        layout.addWidget(stats_group)
        
        # Filters group
        filters_group = QGroupBox("Filters")
        filters_layout = QHBoxLayout()
        
        filters_layout.addWidget(QLabel("Date:"))
        self.date_selector = QComboBox()
        self.date_selector.addItems(["Today", "Yesterday", "Last 7 Days", "Custom"])
        self.date_selector.currentIndexChanged.connect(self.on_date_filter_changed)
        filters_layout.addWidget(self.date_selector)
        
        filters_layout.addWidget(QLabel("Product:"))
        self.product_filter = QComboBox()
        self.product_filter.addItem("All Products")
        self.load_product_filter()
        self.product_filter.currentIndexChanged.connect(self.apply_filters)
        filters_layout.addWidget(self.product_filter)
        
        # Refresh button
        refresh_btn = QPushButton("🔄 Refresh")
        refresh_btn.clicked.connect(self.refresh)
        filters_layout.addWidget(refresh_btn)
        
        filters_group.setLayout(filters_layout)
        layout.addWidget(filters_group)
        
        # Detections table
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "Timestamp", "SKU", "Product Name", 
            "Confidence", "Bounding Box", "Image"
        ])
        
        # Table settings
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        
        layout.addWidget(self.table)
        
        # Summary label
        self.summary_label = QLabel("No detections loaded")
        layout.addWidget(self.summary_label)
        
        # Export buttons
        export_layout = QHBoxLayout()
        
        export_csv_btn = QPushButton("📄 Export to CSV")
        export_csv_btn.clicked.connect(lambda: self.export_data("csv"))
        export_layout.addWidget(export_csv_btn)
        
        export_excel_btn = QPushButton("📊 Export to Excel")
        export_excel_btn.clicked.connect(lambda: self.export_data("excel"))
        export_layout.addWidget(export_excel_btn)
        
        flush_buffer_btn = QPushButton("💾 Flush Buffer")
        flush_buffer_btn.clicked.connect(self.flush_buffer)
        export_layout.addWidget(flush_buffer_btn)
        
        export_layout.addStretch()
        
        layout.addLayout(export_layout)
        
        self.setLayout(layout)
    
    def load_product_filter(self):
        """Load products into filter dropdown"""
        products = self.product_registry.get_all_products()
        
        for product in products:
            self.product_filter.addItem(product['name'], product['sku'])
    
    def load_today_logs(self):
        """Load today's detection logs"""
        detections = self.data_logger.get_today_detections()
        self.populate_table(detections)
        self.update_statistics()
    
    def populate_table(self, detections: list):
        """Populate table with detections"""
        self.table.setRowCount(len(detections))
        
        for i, detection in enumerate(detections):
            # Timestamp
            timestamp = detection.get('timestamp', 'N/A')
            if timestamp != 'N/A':
                try:
                    dt = datetime.fromisoformat(timestamp)
                    timestamp_str = dt.strftime("%H:%M:%S")
                except:
                    timestamp_str = timestamp
            else:
                timestamp_str = 'N/A'
            self.table.setItem(i, 0, QTableWidgetItem(timestamp_str))
            
            # SKU
            self.table.setItem(i, 1, QTableWidgetItem(detection.get('sku', 'N/A')))
            
            # Product Name
            self.table.setItem(i, 2, QTableWidgetItem(detection.get('product_name', 'N/A')))
            
            # Confidence
            conf = detection.get('confidence', 0.0)
            conf_item = QTableWidgetItem(f"{conf:.2f}")
            
            # Color code by confidence
            if conf >= 0.9:
                conf_item.setForeground(Qt.GlobalColor.darkGreen)
            elif conf >= 0.7:
                conf_item.setForeground(Qt.GlobalColor.darkBlue)
            else:
                conf_item.setForeground(Qt.GlobalColor.darkYellow)
            
            self.table.setItem(i, 3, conf_item)
            
            # Bounding Box
            bbox = detection.get('bounding_box', {})
            bbox_str = f"({bbox.get('x', 0)}, {bbox.get('y', 0)}, {bbox.get('w', 0)}, {bbox.get('h', 0)})"
            self.table.setItem(i, 4, QTableWidgetItem(bbox_str))
            
            # Image Path
            image_path = detection.get('image_path', 'N/A')
            self.table.setItem(i, 5, QTableWidgetItem(image_path))
        
        # Update summary
        self.summary_label.setText(f"Showing {len(detections)} detection(s)")
    
    def update_statistics(self):
        """Update session statistics"""
        stats = self.data_logger.get_session_stats()
        
        self.session_detections_label.setText(
            f"Session Detections: {stats['detections_logged']}"
        )
        self.unique_products_label.setText(
            f"Unique Products: {stats['products_detected']}"
        )
        self.buffer_size_label.setText(
            f"Buffer: {stats['buffer_size']}"
        )
    
    def on_date_filter_changed(self, index):
        """Handle date filter change"""
        if index == 3:  # Custom
            # TODO: Show custom date range picker
            QMessageBox.information(self, "Custom Date",
                                  "Custom date range picker coming soon!")
        else:
            self.apply_filters()
    
    def apply_filters(self):
        """Apply current filters"""
        date_filter = self.date_selector.currentText()
        product_index = self.product_filter.currentIndex()
        
        # Get detections based on date filter
        if date_filter == "Today":
            detections = self.data_logger.get_today_detections()
        elif date_filter == "Yesterday":
            yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
            detections = self.data_logger.get_detections_by_date(yesterday)
        elif date_filter == "Last 7 Days":
            detections = []
            for i in range(7):
                date = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
                detections.extend(self.data_logger.get_detections_by_date(date))
        else:
            detections = self.data_logger.get_today_detections()
        
        # Apply product filter
        if product_index > 0:  # Not "All Products"
            sku = self.product_filter.currentData()
            detections = [d for d in detections if d.get('sku') == sku]
        
        # Update table
        self.populate_table(detections)
    
    def refresh(self):
        """Refresh analytics"""
        print("[ANALYTICS] Refreshing...")
        self.apply_filters()
        self.update_statistics()
    
    def export_data(self, format_type: str):
        """Export detection data"""
        # Get file path
        if format_type == "csv":
            file_path, _ = QFileDialog.getSaveFileName(
                self, "Export to CSV", "", "CSV Files (*.csv)"
            )
        else:  # excel
            file_path, _ = QFileDialog.getSaveFileName(
                self, "Export to Excel", "", "Excel Files (*.xlsx)"
            )
        
        if not file_path:
            return
        
        # Export
        try:
            if format_type == "csv":
                success = self.data_logger.export_to_csv(file_path)
            else:
                success = self.data_logger.export_to_excel(file_path)
            
            if success:
                QMessageBox.information(self, "Success",
                                      f"Data exported successfully to:\n{file_path}")
            else:
                QMessageBox.warning(self, "Failed",
                                  "Export failed. Check console for errors.")
        except Exception as e:
            QMessageBox.critical(self, "Error",
                               f"Export error: {e}")
    
    def flush_buffer(self):
        """Manually flush buffer to disk"""
        if self.data_logger.flush_buffer():
            QMessageBox.information(self, "Success",
                                  "Buffer flushed to disk successfully!")
            self.update_statistics()
        else:
            QMessageBox.warning(self, "Failed",
                              "Failed to flush buffer!")
