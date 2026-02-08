#!/usr/bin/env python3
"""
Train existing dataset without capturing new images
Useful when you already have labeled data
"""

import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

from ai_brain.training.auto_trainer import get_auto_trainer


def main():
    """Train existing dataset"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Train model using existing dataset (skip capture/labeling)"
    )
    parser.add_argument(
        '--product', '-p',
        type=str,
        required=True,
        help="Product name (must have existing dataset)"
    )
    parser.add_argument(
        '--category', '-c',
        type=str,
        default="General",
        help="Product category (default: General)"
    )
    
    args = parser.parse_args()
    
    print("="*60)
    print("🔄 TRAIN EXISTING DATASET")
    print("="*60)
    print()
    
    # Check if dataset exists
    dataset_dir = Path(f"dataset/{args.product}")
    images_dir = dataset_dir / "images" / "raw"
    labels_dir = dataset_dir / "labels" / "raw"
    
    if not images_dir.exists() or not labels_dir.exists():
        print(f"❌ Dataset not found for: {args.product}")
        print()
        print("Expected directory structure:")
        print(f"  dataset/{args.product}/")
        print(f"    ├── images/raw/   (your .jpg/.png images)")
        print(f"    └── labels/raw/   (your .txt label files)")
        print()
        return 1
    
    # Count files
    image_files = list(images_dir.glob("*.jpg")) + list(images_dir.glob("*.png"))
    label_files = list(labels_dir.glob("*.txt"))
    
    print(f"Found dataset:")
    print(f"  Images: {len(image_files)}")
    print(f"  Labels: {len(label_files)}")
    print()
    
    if len(image_files) == 0 or len(label_files) == 0:
        print("❌ No images or labels found!")
        return 1
    
    # Confirm
    print(f"Starting training for: {args.product}")
    print(f"Category: {args.category}")
    print()
    response = input("Continue? (y/n): ")
    
    if response.lower() != 'y':
        print("Cancelled.")
        return 0
    
    # Train
    trainer = get_auto_trainer()
    success = trainer.train_existing_dataset(args.product, args.category)
    
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())

