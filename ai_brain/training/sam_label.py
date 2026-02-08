"""
SAM Assisted Labeling Tool
Meta's Segment Anything Model का उपयोग करके automatic labeling

Usage: python sam_label.py --product <product_name>
"""

import os
import sys
import argparse
import cv2
import numpy as np
from pathlib import Path
from typing import List, Tuple, Optional


def check_dependencies() -> Tuple[bool, str]:
    """
    Required dependencies check करें
    
    Returns:
        (success, error_message) की tuple
    """
    try:
        import torch
        import torchvision
    except ImportError:
        return False, "PyTorch not installed. Install: pip install torch torchvision"
    
    try:
        from segment_anything import sam_model_registry, SamAutomaticMaskGenerator
    except ImportError:
        return False, "Segment Anything not installed. Install: pip install segment-anything"
    
    return True, ""


def download_sam_model(model_path: str) -> bool:
    """
    SAM model checkpoint download करें अगर मौजूद नहीं है
    
    Args:
        model_path: Model save करने का path
    
    Returns:
        True अगर model available है
    """
    if Path(model_path).exists():
        print(f"✓ SAM model found: {model_path}")
        return True
    
    print(f"\n⚠️  SAM model checkpoint नहीं मिला!")
    print(f"Expected location: {model_path}")
    print(f"\nकृपया model download करें:")
    print(f"  URL: https://dl.fbaipublicfiles.com/segment_anything/sam_vit_h_4b8939.pth")
    print(f"  Size: ~2.4GB")
    print(f"  Save to: models/sam_vit_h_4b8939.pth")
    print(f"\nDownload command:")
    print(f"  wget https://dl.fbaipublicfiles.com/segment_anything/sam_vit_h_4b8939.pth -P models/")
    print(f"\nया manually browser से download करें और models/ folder में रखें\n")
    
    return False


def load_sam_model(model_path: str):
    """
    SAM model load करें
    
    Args:
        model_path: Model checkpoint का path
    
    Returns:
        SAM mask generator
    """
    print("Loading SAM model... (यह कुछ समय ले सकता है)")
    
    import torch
    from segment_anything import sam_model_registry, SamAutomaticMaskGenerator
    
    # Device select करें (CUDA अगर available है)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Using device: {device}")
    
    # Model load करें
    sam = sam_model_registry["vit_h"](checkpoint=model_path)
    sam.to(device=device)
    
    # Mask generator create करें
    mask_generator = SamAutomaticMaskGenerator(
        model=sam,
        points_per_side=32,
        pred_iou_thresh=0.86,
        stability_score_thresh=0.92,
        crop_n_layers=1,
        crop_n_points_downscale_factor=2,
        min_mask_region_area=100,
    )
    
    print("✓ SAM model loaded successfully!\n")
    
    return mask_generator


def get_largest_mask(masks: List[dict]) -> Optional[dict]:
    """
    सबसे बड़ा mask select करें (main object के लिए)
    
    Args:
        masks: SAM से generated masks की list
    
    Returns:
        सबसे बड़ा mask या None
    """
    if not masks:
        return None
    
    # Area के basis पर sort करें (descending)
    sorted_masks = sorted(masks, key=lambda x: x['area'], reverse=True)
    
    return sorted_masks[0]


def mask_to_bbox(mask: np.ndarray) -> Tuple[int, int, int, int]:
    """
    Binary mask को bounding box में convert करें
    
    Args:
        mask: Binary mask (numpy array)
    
    Returns:
        (x_min, y_min, x_max, y_max) coordinates
    """
    # Mask में non-zero pixels के coordinates find करें
    rows = np.any(mask, axis=1)
    cols = np.any(mask, axis=0)
    
    if not rows.any() or not cols.any():
        return 0, 0, 0, 0
    
    y_min, y_max = np.where(rows)[0][[0, -1]]
    x_min, x_max = np.where(cols)[0][[0, -1]]
    
    return int(x_min), int(y_min), int(x_max), int(y_max)


def bbox_to_yolo_format(bbox: Tuple[int, int, int, int], 
                        img_width: int, img_height: int) -> Tuple[float, float, float, float]:
    """
    Bounding box को YOLO format में convert करें
    
    Args:
        bbox: (x_min, y_min, x_max, y_max)
        img_width: Image की width
        img_height: Image की height
    
    Returns:
        (x_center, y_center, width, height) normalized [0-1]
    """
    x_min, y_min, x_max, y_max = bbox
    
    # Center coordinates calculate करें
    x_center = (x_min + x_max) / 2.0
    y_center = (y_min + y_max) / 2.0
    
    # Width और height calculate करें
    width = x_max - x_min
    height = y_max - y_min
    
    # Normalize करें [0-1]
    x_center_norm = x_center / img_width
    y_center_norm = y_center / img_height
    width_norm = width / img_width
    height_norm = height / img_height
    
    return x_center_norm, y_center_norm, width_norm, height_norm


def save_yolo_label(label_path: str, class_id: int, bbox: Tuple[float, float, float, float]):
    """
    YOLO format में label save करें
    
    Args:
        label_path: Label file का path
        class_id: Class ID (0 for single class)
        bbox: (x_center, y_center, width, height) normalized
    """
    with open(label_path, 'w') as f:
        x_center, y_center, width, height = bbox
        f.write(f"{class_id} {x_center:.6f} {y_center:.6f} {width:.6f} {height:.6f}\n")


def draw_bbox_on_image(image: np.ndarray, bbox: Tuple[int, int, int, int], 
                       color: Tuple[int, int, int] = (0, 255, 0), 
                       thickness: int = 2) -> np.ndarray:
    """
    Image पर bounding box draw करें
    
    Args:
        image: Input image
        bbox: (x_min, y_min, x_max, y_max)
        color: Box का color (BGR)
        thickness: Line की thickness
    
    Returns:
        Image with bounding box
    """
    img_copy = image.copy()
    x_min, y_min, x_max, y_max = bbox
    
    # Rectangle draw करें
    cv2.rectangle(img_copy, (x_min, y_min), (x_max, y_max), color, thickness)
    
    return img_copy


def process_images_with_sam(product_name: str, mask_generator):
    """
    Images को SAM से process करें और labeling के लिए interactive UI दिखाएं
    
    Args:
        product_name: Product का नाम
        mask_generator: SAM mask generator
    """
    # Paths setup करें
    images_dir = Path(f"dataset/{product_name}/images/raw")
    labels_dir = Path(f"dataset/{product_name}/labels/raw")
    labels_dir.mkdir(parents=True, exist_ok=True)
    
    # Images load करें
    valid_extensions = {'.jpg', '.jpeg', '.png', '.bmp'}
    image_files = sorted([f for f in images_dir.iterdir() 
                         if f.suffix.lower() in valid_extensions])
    
    if not image_files:
        print(f"❌ Error: {images_dir} में कोई images नहीं मिली!")
        return
    
    print(f"✓ Found {len(image_files)} images to process\n")
    print("="*60)
    print("KEYBOARD CONTROLS:")
    print("  'a' - Accept label (label save करें)")
    print("  'r' - Reject image (skip करें)")
    print("  'n' - Next image")
    print("  'p' - Previous image")
    print("  'q' - Quit")
    print("="*60 + "\n")
    
    current_idx = 0
    accepted_count = 0
    rejected_count = 0
    
    while current_idx < len(image_files):
        image_file = image_files[current_idx]
        
        print(f"\n[{current_idx + 1}/{len(image_files)}] Processing: {image_file.name}")
        
        # Image load करें
        image = cv2.imread(str(image_file))
        if image is None:
            print(f"  ❌ Error loading image, skipping...")
            current_idx += 1
            continue
        
        img_height, img_width = image.shape[:2]
        
        # SAM से masks generate करें
        print("  Generating segmentation masks...")
        try:
            masks = mask_generator.generate(image)
        except Exception as e:
            print(f"  ❌ SAM Error: {e}")
            print(f"  Skipping this image...")
            current_idx += 1
            continue
        
        if not masks:
            print("  ⚠️  No masks generated, skipping...")
            current_idx += 1
            continue
        
        # सबसे बड़ा mask select करें
        main_mask = get_largest_mask(masks)
        
        # Mask को bounding box में convert करें
        bbox = mask_to_bbox(main_mask['segmentation'])
        x_min, y_min, x_max, y_max = bbox
        
        # Check करें कि bbox valid है
        if x_max <= x_min or y_max <= y_min:
            print("  ⚠️  Invalid bounding box, skipping...")
            current_idx += 1
            continue
        
        print(f"  ✓ Detected object: bbox=({x_min}, {y_min}, {x_max}, {y_max})")
        
        # Image पर bbox draw करें
        display_image = draw_bbox_on_image(image, bbox, color=(0, 255, 0), thickness=3)
        
        # Instructions overlay करें
        info_text = [
            f"Image: {current_idx + 1}/{len(image_files)}",
            f"Accepted: {accepted_count} | Rejected: {rejected_count}",
            "a=Accept | r=Reject | n=Next | p=Prev | q=Quit"
        ]
        
        y_offset = 30
        for text in info_text:
            cv2.putText(display_image, text, (10, y_offset),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            cv2.putText(display_image, text, (10, y_offset),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1)
            y_offset += 30
        
        # Image display करें
        cv2.imshow(f"SAM Assisted Labeling - {product_name}", display_image)
        
        # User input wait करें
        while True:
            key = cv2.waitKey(0) & 0xFF
            
            if key == ord('a'):  # Accept
                # YOLO format में convert करें
                yolo_bbox = bbox_to_yolo_format(bbox, img_width, img_height)
                
                # Label save करें
                label_file = labels_dir / f"{image_file.stem}.txt"
                save_yolo_label(str(label_file), 0, yolo_bbox)
                
                print(f"  ✅ Accepted and saved: {label_file.name}")
                accepted_count += 1
                current_idx += 1
                break
            
            elif key == ord('r'):  # Reject
                print(f"  ❌ Rejected")
                rejected_count += 1
                current_idx += 1
                break
            
            elif key == ord('n'):  # Next
                print(f"  ⏭️  Skipped (next)")
                current_idx += 1
                break
            
            elif key == ord('p'):  # Previous
                if current_idx > 0:
                    current_idx -= 1
                    print(f"  ⏮️  Going back to previous image")
                else:
                    print(f"  ⚠️  Already at first image")
                break
            
            elif key == ord('q'):  # Quit
                print(f"\n👋 Quitting...")
                cv2.destroyAllWindows()
                return
    
    cv2.destroyAllWindows()
    
    # Summary print करें
    print("\n" + "="*60)
    print("📊 LABELING SUMMARY:")
    print(f"  Total images: {len(image_files)}")
    print(f"  Accepted: {accepted_count}")
    print(f"  Rejected: {rejected_count}")
    print(f"  Labels saved in: {labels_dir}")
    print("="*60 + "\n")


def main():
    """Main function - SAM assisted labeling शुरू करें"""
    parser = argparse.ArgumentParser(
        description="SAM का उपयोग करके automatic labeling"
    )
    parser.add_argument(
        '--product', '-p',
        type=str,
        required=True,
        help="Product का नाम (e.g., apple, banana)"
    )
    parser.add_argument(
        '--model-path', '-m',
        type=str,
        default="models/sam_vit_h_4b8939.pth",
        help="SAM model checkpoint का path"
    )
    
    args = parser.parse_args()
    product_name = args.product.strip()
    
    # Product name validate करें
    if not product_name:
        print("❌ Error: Product name empty नहीं हो सकता!")
        return
    
    print(f"\n{'='*60}")
    print(f"🤖 SAM ASSISTED LABELING TOOL")
    print(f"{'='*60}")
    print(f"Product: {product_name}")
    print(f"{'='*60}\n")
    
    # Dependencies check करें
    deps_ok, error_msg = check_dependencies()
    if not deps_ok:
        print(f"❌ Error: {error_msg}\n")
        return
    
    print("✓ Dependencies installed\n")
    
    # SAM model check और download करें
    if not download_sam_model(args.model_path):
        return
    
    # SAM model load करें
    try:
        mask_generator = load_sam_model(args.model_path)
    except Exception as e:
        print(f"❌ Error loading SAM model: {e}\n")
        return
    
    # Images process करें
    try:
        process_images_with_sam(product_name, mask_generator)
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
    
    print("\n✅ SAM labeling session completed!\n")


if __name__ == "__main__":
    main()

