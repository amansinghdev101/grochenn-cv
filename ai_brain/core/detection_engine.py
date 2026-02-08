# core/detection_engine.py
"""
Detection Engine
YOLOv8 unified model se real-time product detection
SKU mapping, confidence filtering, debouncing
"""

import cv2
import time
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
from pathlib import Path
from ultralytics import YOLO
import torch

from ai_brain.utils.config import get_config
from ai_brain.core.product_registry import get_product_registry
from ai_brain.core.data_logger import get_data_logger


class DetectionEngine:
    """YOLOv8-based product detection engine"""
    
    def __init__(self, model_path: Optional[str] = None):
        """
        Initialize detection engine
        
        Args:
            model_path: Path to YOLO model (uses config if None)
        """
        self.config = get_config()
        self.product_registry = get_product_registry()
        self.data_logger = get_data_logger()
        
        # Model configuration
        if model_path is None:
            model_path = self.config.get('detection.model_path', 'models/unified_model_v1.pt')
        
        self.model_path = Path(model_path)
        self.model = None
        self.device = self.config.get('detection.device', 'cuda')
        
        # Detection parameters
        self.confidence_threshold = self.config.get('detection.confidence_threshold', 0.7)
        self.nms_threshold = self.config.get('detection.nms_threshold', 0.45)
        self.max_detections = self.config.get('detection.max_detections', 10)
        
        # Debouncing (prevent duplicate logging)
        self.debounce_time = self.config.get('detection.debounce_time', 2.0)
        self.last_detection_times: Dict[str, float] = {}  # {sku: timestamp}
        
        # Class mapping
        self.class_to_sku = {}  # {class_id: sku}
        self.class_to_name = {}  # {class_id: product_name}
        
        # Statistics
        self.stats = {
            "total_detections": 0,
            "total_frames_processed": 0,
            "avg_inference_time": 0.0,
            "fps": 0.0
        }
        
        # Load model
        self.load_model()
    
    def load_model(self, model_path: Optional[str] = None) -> bool:
        """
        Load YOLO model
        
        Args:
            model_path: Path to model file (uses instance path if None)
        
        Returns:
            True if loaded successfully
        """
        if model_path:
            self.model_path = Path(model_path)
        
        print(f"[DETECTION ENGINE] Loading model: {self.model_path}")
        
        # Check if model exists
        if not self.model_path.exists():
            print(f"❌ Model file not found: {self.model_path}")
            print(f"⚠️  Using default YOLOv8 pretrained model")
            
            # Try to use pretrained model
            try:
                self.model = YOLO('yolov8s.pt')
            except Exception as e:
                print(f"❌ Error loading default model: {e}")
                return False
        else:
            try:
                self.model = YOLO(str(self.model_path))
            except Exception as e:
                print(f"❌ Error loading model: {e}")
                return False
        
        # Set device
        if self.device == 'cuda' and torch.cuda.is_available():
            self.model.to('cuda')
            print("[DETECTION ENGINE] Using GPU (CUDA)")
        else:
            self.model.to('cpu')
            print("[DETECTION ENGINE] Using CPU")
        
        # Update class mappings from product registry
        self.update_class_mappings()
        
        print(f"✓ Model loaded successfully")
        print(f"  Classes: {len(self.model.names)}")
        print(f"  Registered products: {len(self.class_to_sku)}")
        
        return True
    
    def update_class_mappings(self):
        """Update class ID to SKU/name mappings from product registry"""
        self.class_to_sku = self.product_registry.get_class_mapping()
        self.class_to_name = self.product_registry.get_class_names()
        
        print(f"[DETECTION ENGINE] Updated class mappings: {len(self.class_to_sku)} products")
    
    def detect(self, frame: np.ndarray, 
              log_detections: bool = True) -> List[Dict[str, Any]]:
        """
        Detect products in frame
        
        Args:
            frame: Input image (numpy array, BGR format)
            log_detections: Whether to log detections to data logger
        
        Returns:
            List of detection dictionaries containing:
                - class_id: YOLO class ID
                - sku: Product SKU
                - product_name: Product name
                - confidence: Detection confidence
                - bbox: Bounding box dict {x, y, w, h}
                - bbox_xyxy: Bounding box tuple (x1, y1, x2, y2)
        """
        if self.model is None:
            print("❌ Model not loaded")
            return []
        
        # Run inference
        start_time = time.time()
        
        try:
            results = self.model(frame, 
                               conf=self.confidence_threshold,
                               iou=self.nms_threshold,
                               max_det=self.max_detections,
                               verbose=False)
        except Exception as e:
            print(f"❌ Inference error: {e}")
            return []
        
        inference_time = time.time() - start_time
        
        # Update statistics
        self.stats["total_frames_processed"] += 1
        self.stats["avg_inference_time"] = (
            (self.stats["avg_inference_time"] * (self.stats["total_frames_processed"] - 1) 
             + inference_time) / self.stats["total_frames_processed"]
        )
        self.stats["fps"] = 1.0 / inference_time if inference_time > 0 else 0.0
        
        # Parse results
        detections = []
        current_time = time.time()
        
        for r in results:
            for box in r.boxes:
                # Extract box data
                x1, y1, x2, y2 = map(int, box.xyxy[0].cpu().numpy())
                class_id = int(box.cls[0].cpu().numpy())
                confidence = float(box.conf[0].cpu().numpy())
                
                # Get SKU and product name with COCO fallback
                # Priority: 1) Custom trained products, 2) COCO classes, 3) Unknown
                if class_id in self.class_to_sku:
                    # Custom trained product
                    sku = self.class_to_sku[class_id]
                    product_name = self.class_to_name[class_id]
                elif class_id in self.model.names:
                    # COCO pre-trained class
                    product_name = self.model.names[class_id]
                    sku = f"COCO_{product_name.upper().replace(' ', '_')}"
                else:
                    # Truly unknown class
                    sku = f"UNKNOWN_CLASS_{class_id}"
                    product_name = f"Unknown_{class_id}"
                
                # Bounding box in different formats
                bbox_xyxy = (x1, y1, x2, y2)
                bbox_xywh = {
                    "x": x1,
                    "y": y1,
                    "w": x2 - x1,
                    "h": y2 - y1
                }
                
                detection = {
                    "class_id": class_id,
                    "sku": sku,
                    "product_name": product_name,
                    "confidence": confidence,
                    "bbox": bbox_xywh,
                    "bbox_xyxy": bbox_xyxy,
                    "timestamp": current_time
                }
                
                detections.append(detection)
                
                # Log detection (with debouncing)
                if log_detections and sku != f"UNKNOWN_CLASS_{class_id}":
                    last_time = self.last_detection_times.get(sku, 0)
                    
                    if current_time - last_time >= self.debounce_time:
                        # Log to data logger
                        self.data_logger.log_detection(
                            sku=sku,
                            product_name=product_name,
                            confidence=confidence,
                            bounding_box=bbox_xywh
                        )
                        
                        # Update product registry detection count
                        self.product_registry.increment_detection_count(sku, confidence)
                        
                        # Update last detection time
                        self.last_detection_times[sku] = current_time
                        
                        # Update stats
                        self.stats["total_detections"] += 1
        
        return detections
    
    def draw_detections(self, frame: np.ndarray, 
                       detections: List[Dict[str, Any]],
                       show_confidence: bool = True,
                       bbox_color: Optional[Tuple[int, int, int]] = None,
                       bbox_thickness: Optional[int] = None) -> np.ndarray:
        """
        Draw detection boxes and labels on frame
        
        Args:
            frame: Input image
            detections: List of detections from detect()
            show_confidence: Show confidence score in label
            bbox_color: RGB color tuple (uses config if None)
            bbox_thickness: Line thickness (uses config if None)
        
        Returns:
            Frame with drawn detections
        """
        if bbox_color is None:
            bbox_color = tuple(self.config.get('ui.bbox_color', [0, 255, 0]))
        
        if bbox_thickness is None:
            bbox_thickness = self.config.get('ui.bbox_thickness', 2)
        
        annotated_frame = frame.copy()
        
        for detection in detections:
            x1, y1, x2, y2 = detection["bbox_xyxy"]
            product_name = detection["product_name"]
            confidence = detection["confidence"]
            
            # Draw bounding box
            cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), 
                         bbox_color, bbox_thickness)
            
            # Create label
            if show_confidence:
                label = f"{product_name} {confidence:.2f}"
            else:
                label = product_name
            
            # Calculate text size for background
            font_scale = self.config.get('ui.label_font_size', 0.6)
            font_thickness = 2
            (text_width, text_height), baseline = cv2.getTextSize(
                label, cv2.FONT_HERSHEY_SIMPLEX, font_scale, font_thickness
            )
            
            # Draw label background
            cv2.rectangle(annotated_frame, 
                         (x1, y1 - text_height - 10),
                         (x1 + text_width + 10, y1),
                         bbox_color, -1)
            
            # Draw label text
            cv2.putText(annotated_frame, label, 
                       (x1 + 5, y1 - 5),
                       cv2.FONT_HERSHEY_SIMPLEX, 
                       font_scale, (255, 255, 255), font_thickness)
        
        return annotated_frame
    
    def draw_fps(self, frame: np.ndarray, 
                 fps: Optional[float] = None) -> np.ndarray:
        """
        Draw FPS counter on frame
        
        Args:
            frame: Input image
            fps: FPS value (uses engine stats if None)
        
        Returns:
            Frame with FPS overlay
        """
        if fps is None:
            fps = self.stats["fps"]
        
        fps_text = f"FPS: {int(fps)}"
        
        cv2.putText(frame, fps_text, (20, 40),
                   cv2.FONT_HERSHEY_SIMPLEX, 1,
                   (0, 0, 255), 3)
        
        return frame
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get detection engine statistics
        
        Returns:
            Statistics dictionary
        """
        return self.stats.copy()
    
    def reset_statistics(self):
        """Reset all statistics"""
        self.stats = {
            "total_detections": 0,
            "total_frames_processed": 0,
            "avg_inference_time": 0.0,
            "fps": 0.0
        }
        self.last_detection_times.clear()
    
    def set_confidence_threshold(self, threshold: float):
        """
        Set confidence threshold
        
        Args:
            threshold: Confidence threshold (0.0 to 1.0)
        """
        self.confidence_threshold = max(0.0, min(1.0, threshold))
        print(f"[DETECTION ENGINE] Confidence threshold set to: {self.confidence_threshold}")
    
    def set_debounce_time(self, seconds: float):
        """
        Set debounce time for logging
        
        Args:
            seconds: Debounce time in seconds
        """
        self.debounce_time = max(0.0, seconds)
        print(f"[DETECTION ENGINE] Debounce time set to: {self.debounce_time}s")


# Global instance
_detection_engine = None


def get_detection_engine() -> DetectionEngine:
    """Get global detection engine instance (singleton)"""
    global _detection_engine
    if _detection_engine is None:
        _detection_engine = DetectionEngine()
    return _detection_engine
