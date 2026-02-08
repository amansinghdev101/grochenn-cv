# core/data_logger.py
"""
Data Logger System
Detection events ko JSON format mein log karta hai
Daily log files, in-memory buffering, export capabilities
"""

import json
import csv
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Any
from collections import deque
from ai_brain.utils.config import get_config


class DataLogger:
    """Detection data logger with JSON backend"""
    
    def __init__(self, log_dir: str = "logs"):
        """
        Initialize data logger
        
        Args:
            log_dir: Directory for log files
        """
        self.config = get_config()
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
        # Configuration
        self.buffer_size = self.config.get('logging.buffer_size', 100)
        self.save_images = self.config.get('logging.save_images', False)
        self.archive_days = self.config.get('logging.archive_days', 30)
        
        # In-memory buffer (circular buffer)
        self.buffer: deque = deque(maxlen=self.buffer_size)
        
        # Current log file
        self.current_log_file = self._get_today_log_file()
        
        # Session statistics
        self.session_stats = {
            "start_time": datetime.now().isoformat(),
            "detections_logged": 0,
            "products_detected": set(),
            "buffer_flushes": 0
        }
        
        # Image directory if saving images
        if self.save_images:
            self.image_dir = self.log_dir / "images"
            self.image_dir.mkdir(exist_ok=True)
        
        print(f"✓ Data Logger initialized: {self.log_dir}")
    
    def _get_today_log_file(self) -> Path:
        """Get today's log file path"""
        today = datetime.now().strftime("%Y-%m-%d")
        return self.log_dir / f"detections_{today}.json"
    
    def _ensure_log_file(self):
        """Ensure log file exists with proper structure"""
        if not self.current_log_file.exists():
            initial_data = {
                "date": datetime.now().strftime("%Y-%m-%d"),
                "detections": [],
                "metadata": {
                    "version": "1.0",
                    "created": datetime.now().isoformat()
                }
            }
            
            with open(self.current_log_file, 'w', encoding='utf-8') as f:
                json.dump(initial_data, f, indent=2, ensure_ascii=False)
    
    def log_detection(self, sku: str, product_name: str, 
                     confidence: float, bounding_box: Dict[str, int],
                     image_path: Optional[str] = None,
                     additional_data: Optional[Dict[str, Any]] = None) -> bool:
        """
        Log a detection event
        
        Args:
            sku: Product SKU
            product_name: Product name
            confidence: Detection confidence (0.0 to 1.0)
            bounding_box: Bounding box coordinates {"x": int, "y": int, "w": int, "h": int}
            image_path: Optional path to saved image
            additional_data: Additional metadata
        
        Returns:
            True if logged successfully
        """
        # Create detection entry
        detection = {
            "timestamp": datetime.now().isoformat(),
            "sku": sku,
            "product_name": product_name,
            "confidence": round(confidence, 4),
            "bounding_box": bounding_box
        }
        
        # Add image path if available
        if image_path:
            detection["image_path"] = str(image_path)
        
        # Add additional data
        if additional_data:
            detection.update(additional_data)
        
        # Add to buffer
        self.buffer.append(detection)
        
        # Update session stats
        self.session_stats["detections_logged"] += 1
        self.session_stats["products_detected"].add(sku)
        
        # Check if buffer is full
        if len(self.buffer) >= self.buffer_size:
            return self.flush_buffer()
        
        return True
    
    def flush_buffer(self) -> bool:
        """
        Flush in-memory buffer to disk
        
        Returns:
            True if successful
        """
        if not self.buffer:
            return True  # Nothing to flush
        
        # Check if we need a new log file (date changed)
        today_log = self._get_today_log_file()
        if today_log != self.current_log_file:
            self.current_log_file = today_log
        
        # Ensure log file exists
        self._ensure_log_file()
        
        try:
            # Load existing data
            with open(self.current_log_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Append buffer to detections
            data["detections"].extend(list(self.buffer))
            
            # Update metadata
            data["metadata"]["last_updated"] = datetime.now().isoformat()
            data["metadata"]["total_detections"] = len(data["detections"])
            
            # Save back to file
            with open(self.current_log_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            # Clear buffer
            buffer_len = len(self.buffer)
            self.buffer.clear()
            
            # Update stats
            self.session_stats["buffer_flushes"] += 1
            
            print(f"✓ Flushed {buffer_len} detections to: {self.current_log_file.name}")
            return True
            
        except Exception as e:
            print(f"❌ Error flushing buffer: {e}")
            return False
    
    def get_recent_detections(self, count: int = 10) -> List[Dict[str, Any]]:
        """
        Get recent detections from buffer
        
        Args:
            count: Number of recent detections to retrieve
        
        Returns:
            List of recent detection dictionaries
        """
        return list(self.buffer)[-count:]
    
    def get_today_detections(self) -> List[Dict[str, Any]]:
        """
        Get all detections from today's log file
        
        Returns:
            List of detection dictionaries
        """
        log_file = self._get_today_log_file()
        
        if not log_file.exists():
            return []
        
        try:
            with open(log_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get("detections", [])
        except Exception as e:
            print(f"❌ Error reading log file: {e}")
            return []
    
    def get_detections_by_date(self, date: str) -> List[Dict[str, Any]]:
        """
        Get detections for specific date
        
        Args:
            date: Date in YYYY-MM-DD format
        
        Returns:
            List of detection dictionaries
        """
        log_file = self.log_dir / f"detections_{date}.json"
        
        if not log_file.exists():
            return []
        
        try:
            with open(log_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get("detections", [])
        except Exception as e:
            print(f"❌ Error reading log file: {e}")
            return []
    
    def get_detections_by_sku(self, sku: str, 
                             days_back: int = 7) -> List[Dict[str, Any]]:
        """
        Get all detections for a specific product SKU
        
        Args:
            sku: Product SKU
            days_back: Number of days to search back
        
        Returns:
            List of detection dictionaries
        """
        detections = []
        
        # Search through recent log files
        for i in range(days_back):
            date = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
            day_detections = self.get_detections_by_date(date)
            
            # Filter by SKU
            sku_detections = [d for d in day_detections if d.get('sku') == sku]
            detections.extend(sku_detections)
        
        return detections
    
    def export_to_csv(self, output_file: str, 
                     date_range: Optional[tuple] = None) -> bool:
        """
        Export detections to CSV file
        
        Args:
            output_file: Output CSV file path
            date_range: Optional (start_date, end_date) tuple in YYYY-MM-DD format
        
        Returns:
            True if successful
        """
        try:
            # Collect detections
            if date_range:
                start_date, end_date = date_range
                start = datetime.strptime(start_date, "%Y-%m-%d")
                end = datetime.strptime(end_date, "%Y-%m-%d")
                days = (end - start).days + 1
                
                detections = []
                for i in range(days):
                    date = (start + timedelta(days=i)).strftime("%Y-%m-%d")
                    detections.extend(self.get_detections_by_date(date))
            else:
                # Export today's detections
                detections = self.get_today_detections()
            
            if not detections:
                print("⚠️  No detections to export")
                return False
            
            # Write to CSV
            with open(output_file, 'w', newline='', encoding='utf-8') as f:
                # Get all possible fields
                fieldnames = set()
                for d in detections:
                    fieldnames.update(d.keys())
                
                # Standard fields first
                standard_fields = ['timestamp', 'sku', 'product_name', 'confidence', 
                                 'bounding_box']
                other_fields = sorted(fieldnames - set(standard_fields))
                fieldnames = standard_fields + other_fields
                
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                
                # Write detections
                for detection in detections:
                    # Flatten bounding box
                    row = detection.copy()
                    if 'bounding_box' in row:
                        bbox = row.pop('bounding_box')
                        row['bbox_x'] = bbox.get('x', '')
                        row['bbox_y'] = bbox.get('y', '')
                        row['bbox_w'] = bbox.get('w', '')
                        row['bbox_h'] = bbox.get('h', '')
                    
                    writer.writerow(row)
            
            print(f"✓ Exported {len(detections)} detections to: {output_file}")
            return True
            
        except Exception as e:
            print(f"❌ Error exporting to CSV: {e}")
            return False
    
    def export_to_excel(self, output_file: str, 
                       date_range: Optional[tuple] = None) -> bool:
        """
        Export detections to Excel file
        
        Args:
            output_file: Output Excel file path
            date_range: Optional (start_date, end_date) tuple
        
        Returns:
            True if successful
        """
        try:
            import pandas as pd
            
            # Collect detections (same logic as CSV export)
            if date_range:
                start_date, end_date = date_range
                start = datetime.strptime(start_date, "%Y-%m-%d")
                end = datetime.strptime(end_date, "%Y-%m-%d")
                days = (end - start).days + 1
                
                detections = []
                for i in range(days):
                    date = (start + timedelta(days=i)).strftime("%Y-%m-%d")
                    detections.extend(self.get_detections_by_date(date))
            else:
                detections = self.get_today_detections()
            
            if not detections:
                print("⚠️  No detections to export")
                return False
            
            # Flatten bounding boxes
            for d in detections:
                if 'bounding_box' in d:
                    bbox = d.pop('bounding_box')
                    d['bbox_x'] = bbox.get('x', 0)
                    d['bbox_y'] = bbox.get('y', 0)
                    d['bbox_w'] = bbox.get('w', 0)
                    d['bbox_h'] = bbox.get('h', 0)
            
            # Create DataFrame
            df = pd.DataFrame(detections)
            
            # Write to Excel
            df.to_excel(output_file, index=False, engine='openpyxl')
            
            print(f"✓ Exported {len(detections)} detections to: {output_file}")
            return True
            
        except ImportError:
            print("❌ pandas or openpyxl not installed")
            print("Install: pip install pandas openpyxl")
            return False
        except Exception as e:
            print(f"❌ Error exporting to Excel: {e}")
            return False
    
    def archive_old_logs(self, days: Optional[int] = None):
        """
        Archive log files older than specified days
        
        Args:
            days: Days threshold (uses config if None)
        """
        if days is None:
            days = self.archive_days
        
        cutoff_date = datetime.now() - timedelta(days=days)
        archive_dir = self.log_dir / "archive"
        archive_dir.mkdir(exist_ok=True)
        
        archived_count = 0
        
        # Find old log files
        for log_file in self.log_dir.glob("detections_*.json"):
            try:
                # Extract date from filename
                date_str = log_file.stem.replace("detections_", "")
                file_date = datetime.strptime(date_str, "%Y-%m-%d")
                
                # Check if older than cutoff
                if file_date < cutoff_date:
                    # Move to archive
                    archive_file = archive_dir / log_file.name
                    log_file.rename(archive_file)
                    archived_count += 1
                    
            except ValueError:
                # Invalid filename format, skip
                continue
        
        if archived_count > 0:
            print(f"✓ Archived {archived_count} log files older than {days} days")
    
    def get_session_stats(self) -> Dict[str, Any]:
        """
        Get current session statistics
        
        Returns:
            Session statistics dictionary
        """
        stats = self.session_stats.copy()
        stats["products_detected"] = len(stats["products_detected"])
        stats["buffer_size"] = len(self.buffer)
        stats["current_log_file"] = str(self.current_log_file)
        
        return stats
    
    def close(self):
        """Close logger and flush remaining buffer"""
        if self.buffer:
            print("Flushing remaining buffer before close...")
            self.flush_buffer()
        
        print(f"✓ Data Logger closed")
        print(f"  Session detections: {self.session_stats['detections_logged']}")
        print(f"  Unique products: {len(self.session_stats['products_detected'])}")


# Global instance
_data_logger = None


def get_data_logger() -> DataLogger:
    """Get global data logger instance (singleton)"""
    global _data_logger
    if _data_logger is None:
        _data_logger = DataLogger()
    return _data_logger
