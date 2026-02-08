# training/sam2_segmenter.py
"""
SAM2 (Segment Anything Model 2) Integration
Automatic segmentation and bounding box generation for training
"""

import cv2
import numpy as np
from pathlib import Path
from typing import List, Dict, Tuple, Optional, Any
import torch

from ai_brain.utils.config import get_config


class SAM2Segmenter:
    """SAM2-based automatic segmentation for product labeling"""
    
    def __init__(self, checkpoint_path: Optional[str] = None):
        """
        Initialize SAM2 segmenter
        
        Args:
            checkpoint_path: Path to SAM2 checkpoint (uses config if None)
        """
        self.config = get_config()
        
        if checkpoint_path is None:
            checkpoint_path = self.config.get('training.sam2_checkpoint', 
                                             'models/sam2_checkpoint.pth')
        
        self.checkpoint_path = Path(checkpoint_path)
        self.model = None
        self.mask_generator = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        
        # Segmentation parameters
        self.points_per_side = 32
        self.pred_iou_thresh = 0.86
        self.stability_score_thresh = 0.92
        self.min_mask_region_area = 100
        
        print(f"[SAM2] Using device: {self.device}")
    
    def load_model(self) -> bool:
        """
        Load SAM2 model
        
        Returns:
            True if loaded successfully
        """
        print(f"[SAM2] Loading model from: {self.checkpoint_path}")
        
        # Check if checkpoint exists
        if not self.checkpoint_path.exists():
            print(f"❌ SAM2 checkpoint not found: {self.checkpoint_path}")
            print(f"\n📥 Download SAM2 checkpoint:")
            print(f"   Option 1: Segment Anything 1.0")
            print(f"   URL: https://dl.fbaipublicfiles.com/segment_anything/sam_vit_h_4b8939.pth")
            print(f"   Size: ~2.4 GB")
            print(f"\n   Option 2: SAM2 (Latest)")
            print(f"   pip install git+https://github.com/facebookresearch/segment-anything-2.git")
            print(f"   Then download checkpoint from SAM2 repo")
            print(f"\n   Save to: {self.checkpoint_path}")
            return False
        
        try:
            # Try SAM2 first (if installed)
            try:
                from sam2.build_sam import build_sam2
                from sam2.automatic_mask_generator import SAM2AutomaticMaskGenerator
                
                print("[SAM2] Using SAM2 (latest)")
                
                # Build SAM2 model
                self.model = build_sam2(
                    config_file="sam2_hiera_l.yaml",  # Large model
                    ckpt_path=str(self.checkpoint_path),
                    device=self.device
                )
                
                # Create mask generator
                self.mask_generator = SAM2AutomaticMaskGenerator(
                    model=self.model,
                    points_per_side=self.points_per_side,
                    pred_iou_thresh=self.pred_iou_thresh,
                    stability_score_thresh=self.stability_score_thresh,
                    crop_n_layers=1,
                    crop_n_points_downscale_factor=2,
                    min_mask_region_area=self.min_mask_region_area
                )
                
                print("✓ SAM2 model loaded successfully")
                return True
                
            except ImportError:
                # Fallback to SAM 1.0
                print("[SAM2] SAM2 not installed, trying SAM 1.0...")
                
                from segment_anything import sam_model_registry, SamAutomaticMaskGenerator
                
                # Load SAM 1.0 model
                sam = sam_model_registry["vit_h"](checkpoint=str(self.checkpoint_path))
                sam.to(device=self.device)
                
                # Create mask generator
                self.mask_generator = SamAutomaticMaskGenerator(
                    model=sam,
                    points_per_side=self.points_per_side,
                    pred_iou_thresh=self.pred_iou_thresh,
                    stability_score_thresh=self.stability_score_thresh,
                    crop_n_layers=1,
                    crop_n_points_downscale_factor=2,
                    min_mask_region_area=self.min_mask_region_area
                )
                
                print("✓ SAM 1.0 model loaded successfully")
                return True
                
        except Exception as e:
            print(f"❌ Error loading SAM model: {e}")
            print(f"\n⚠️  Install segment-anything:")
            print(f"   pip install segment-anything")
            print(f"   pip install git+https://github.com/facebookresearch/segment-anything-2.git")
            return False
    
    def segment_image(self, image: np.ndarray) -> List[Dict[str, Any]]:
        """
        Generate segmentation masks for image
        
        Args:
            image: Input image (BGR format)
        
        Returns:
            List of mask dictionaries with keys:
                - segmentation: Binary mask (H x W)
                - area: Mask area in pixels
                - bbox: Bounding box [x, y, w, h]
                - predicted_iou: Predicted IoU
                - stability_score: Mask stability score
        """
        if self.mask_generator is None:
            print("❌ Model not loaded. Call load_model() first.")
            return []
        
        # Convert BGR to RGB (SAM expects RGB)
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        print("[SAM2] Generating masks...")
        
        try:
            masks = self.mask_generator.generate(image_rgb)
            print(f"✓ Generated {len(masks)} masks")
            return masks
            
        except Exception as e:
            print(f"❌ Segmentation error: {e}")
            return []
    
    def get_largest_mask(self, masks: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """
        Get the largest mask (main product)
        
        Args:
            masks: List of mask dictionaries
        
        Returns:
            Largest mask dictionary or None
        """
        if not masks:
            return None
        
        # Sort by area (descending)
        sorted_masks = sorted(masks, key=lambda x: x['area'], reverse=True)
        
        return sorted_masks[0]
    
    def mask_to_bbox(self, mask: np.ndarray) -> Tuple[int, int, int, int]:
        """
        Convert binary mask to bounding box
        
        Args:
            mask: Binary mask (H x W)
        
        Returns:
            Bounding box (x, y, w, h)
        """
        # Find non-zero pixels
        rows = np.any(mask, axis=1)
        cols = np.any(mask, axis=0)
        
        if not rows.any() or not cols.any():
            return (0, 0, 0, 0)
        
        y_min, y_max = np.where(rows)[0][[0, -1]]
        x_min, x_max = np.where(cols)[0][[0, -1]]
        
        width = x_max - x_min + 1
        height = y_max - y_min + 1
        
        return (int(x_min), int(y_min), int(width), int(height))
    
    def bbox_to_yolo_format(self, bbox: Tuple[int, int, int, int],
                           img_width: int, img_height: int) -> Tuple[float, float, float, float]:
        """
        Convert bounding box to YOLO format
        
        Args:
            bbox: Bounding box (x, y, w, h)
            img_width: Image width
            img_height: Image height
        
        Returns:
            YOLO format (x_center, y_center, width, height) normalized [0-1]
        """
        x, y, w, h = bbox
        
        # Calculate center
        x_center = x + w / 2.0
        y_center = y + h / 2.0
        
        # Normalize [0-1]
        x_center_norm = x_center / img_width
        y_center_norm = y_center / img_height
        width_norm = w / img_width
        height_norm = h / img_height
        
        return (x_center_norm, y_center_norm, width_norm, height_norm)
    
    def save_yolo_label(self, label_path: str, class_id: int,
                       bbox: Tuple[float, float, float, float]):
        """
        Save YOLO format label file
        
        Args:
            label_path: Output label file path
            class_id: Class ID (0 for single class)
            bbox: YOLO format bbox (x_center, y_center, width, height)
        """
        with open(label_path, 'w') as f:
            x_center, y_center, width, height = bbox
            f.write(f"{class_id} {x_center:.6f} {y_center:.6f} {width:.6f} {height:.6f}\n")
    
    def process_image(self, image_path: str, output_label_path: str,
                     class_id: int = 0, visualize: bool = False) -> bool:
        """
        Process single image: segment → extract bbox → save YOLO label
        
        Args:
            image_path: Input image path
            output_label_path: Output label file path
            class_id: YOLO class ID
            visualize: Show visualization window
        
        Returns:
            True if successful
        """
        # Read image
        image = cv2.imread(str(image_path))
        if image is None:
            print(f"❌ Failed to read image: {image_path}")
            return False
        
        img_height, img_width = image.shape[:2]
        
        # Generate masks
        masks = self.segment_image(image)
        
        if not masks:
            print(f"⚠️  No masks generated for: {image_path}")
            return False
        
        # Get largest mask (main product)
        main_mask = self.get_largest_mask(masks)
        
        # Extract bounding box from mask
        bbox_xywh = self.mask_to_bbox(main_mask['segmentation'])
        
        # Validate bbox
        if bbox_xywh[2] == 0 or bbox_xywh[3] == 0:
            print(f"⚠️  Invalid bounding box: {image_path}")
            return False
        
        # Convert to YOLO format
        yolo_bbox = self.bbox_to_yolo_format(bbox_xywh, img_width, img_height)
        
        # Save label
        self.save_yolo_label(output_label_path, class_id, yolo_bbox)
        
        # Visualize if requested
        if visualize:
            self.visualize_detection(image, bbox_xywh, Path(image_path).name)
        
        return True
    
    def visualize_detection(self, image: np.ndarray, bbox: Tuple[int, int, int, int],
                          window_name: str = "SAM2 Detection"):
        """
        Visualize bounding box on image
        
        Args:
            image: Input image
            bbox: Bounding box (x, y, w, h)
            window_name: Window name
        """
        x, y, w, h = bbox
        
        # Draw bounding box
        vis_image = image.copy()
        cv2.rectangle(vis_image, (x, y), (x + w, y + h), (0, 255, 0), 3)
        
        # Add text
        cv2.putText(vis_image, "Detected Product", (x, y - 10),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        # Show
        cv2.imshow(window_name, vis_image)
        cv2.waitKey(500)  # Show for 500ms
    
    def process_batch(self, image_dir: str, output_label_dir: str,
                     class_id: int = 0, visualize: bool = False) -> Dict[str, int]:
        """
        Process batch of images
        
        Args:
            image_dir: Directory containing images
            output_label_dir: Output directory for labels
            class_id: YOLO class ID
            visualize: Show visualizations
        
        Returns:
            Statistics dictionary {success, failed, total}
        """
        image_dir = Path(image_dir)
        output_label_dir = Path(output_label_dir)
        output_label_dir.mkdir(parents=True, exist_ok=True)
        
        # Find images
        valid_extensions = {'.jpg', '.jpeg', '.png', '.bmp'}
        image_files = [f for f in image_dir.iterdir()
                      if f.suffix.lower() in valid_extensions]
        
        if not image_files:
            print(f"❌ No images found in: {image_dir}")
            return {"success": 0, "failed": 0, "total": 0}
        
        print(f"[SAM2] Processing {len(image_files)} images...")
        
        success_count = 0
        failed_count = 0
        
        for i, image_file in enumerate(image_files, 1):
            print(f"  [{i}/{len(image_files)}] Processing: {image_file.name}")
            
            # Output label path
            label_file = output_label_dir / f"{image_file.stem}.txt"
            
            # Process image
            if self.process_image(str(image_file), str(label_file), 
                                 class_id, visualize):
                success_count += 1
            else:
                failed_count += 1
        
        if visualize:
            cv2.destroyAllWindows()
        
        stats = {
            "success": success_count,
            "failed": failed_count,
            "total": len(image_files)
        }
        
        print(f"\n✓ Batch processing complete:")
        print(f"  Success: {success_count}")
        print(f"  Failed: {failed_count}")
        print(f"  Total: {len(image_files)}")
        
        return stats


# Global instance
_sam2_segmenter = None


def get_sam2_segmenter() -> SAM2Segmenter:
    """Get global SAM2 segmenter instance (singleton)"""
    global _sam2_segmenter
    if _sam2_segmenter is None:
        _sam2_segmenter = SAM2Segmenter()
    return _sam2_segmenter


# CLI utility for standalone usage
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="SAM2 Auto-Labeling Tool")
    parser.add_argument('--images', '-i', required=True, help="Input images directory")
    parser.add_argument('--labels', '-l', required=True, help="Output labels directory")
    parser.add_argument('--class-id', '-c', type=int, default=0, help="YOLO class ID")
    parser.add_argument('--checkpoint', '-m', default=None, help="SAM2 checkpoint path")
    parser.add_argument('--visualize', '-v', action='store_true', help="Show visualizations")
    
    args = parser.parse_args()
    
    # Initialize segmenter
    segmenter = SAM2Segmenter(args.checkpoint)
    
    # Load model
    if not segmenter.load_model():
        print("❌ Failed to load SAM2 model")
        exit(1)
    
    # Process batch
    stats = segmenter.process_batch(
        args.images,
        args.labels,
        args.class_id,
        args.visualize
    )
    
    print(f"\n{'='*60}")
    print(f"Processing complete!")
    print(f"  Success rate: {stats['success']/stats['total']*100:.1f}%")
    print(f"{'='*60}")
