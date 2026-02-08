"""
YOLOv8 Product Detection Model Training Script
Dataset को auto-organize करके YOLOv8 model train करें

Usage: python train.py --product <product_name>
"""

import os
import sys
import argparse
import shutil
import random
from pathlib import Path
from typing import List, Tuple
import yaml


def validate_dataset(product_name: str) -> Tuple[bool, str]:
    """
    Dataset validate करें - images और labels exist करते हैं या नहीं
    
    Args:
        product_name: Product का नाम
    
    Returns:
        (is_valid, error_message) की tuple
    """
    images_dir = Path(f"dataset/{product_name}/images/raw")
    labels_dir = Path(f"dataset/{product_name}/labels/raw")
    
    if not images_dir.exists():
        return False, f"Images directory not found: {images_dir}"
    
    if not labels_dir.exists():
        return False, f"Labels directory not found: {labels_dir}"
    
    # Check for images
    valid_extensions = {'.jpg', '.jpeg', '.png', '.bmp'}
    images = [f for f in images_dir.iterdir() 
              if f.is_file() and f.suffix.lower() in valid_extensions]
    
    if len(images) == 0:
        return False, "No images found in images/raw directory"
    
    # Check for labels
    labels = [f for f in labels_dir.iterdir() 
              if f.is_file() and f.suffix == '.txt']
    
    if len(labels) == 0:
        return False, "No label files found in labels/raw directory"
    
    return True, ""


def find_labeled_images(product_name: str) -> List[Tuple[Path, Path]]:
    """
    जिन images के labels exist करते हैं उन्हें find करें
    
    Args:
        product_name: Product का नाम
    
    Returns:
        List of (image_path, label_path) tuples
    """
    images_dir = Path(f"dataset/{product_name}/images/raw")
    labels_dir = Path(f"dataset/{product_name}/labels/raw")
    
    valid_extensions = {'.jpg', '.jpeg', '.png', '.bmp'}
    paired_data = []
    
    for image_file in images_dir.iterdir():
        if not image_file.is_file() or image_file.suffix.lower() not in valid_extensions:
            continue
        
        # Corresponding label file check करें
        label_file = labels_dir / f"{image_file.stem}.txt"
        
        if label_file.exists():
            paired_data.append((image_file, label_file))
    
    return paired_data


def split_dataset(paired_data: List[Tuple[Path, Path]], 
                  train_ratio: float = 0.8) -> Tuple[List, List]:
    """
    Dataset को train और validation sets में split करें
    
    Args:
        paired_data: (image, label) pairs की list
        train_ratio: Training के लिए data का ratio (default 0.8 = 80%)
    
    Returns:
        (train_data, val_data) की tuple
    """
    # Random shuffle करें
    data = paired_data.copy()
    random.shuffle(data)
    
    # Split point calculate करें
    split_idx = int(len(data) * train_ratio)
    
    train_data = data[:split_idx]
    val_data = data[split_idx:]
    
    return train_data, val_data


def organize_dataset(product_name: str, train_data: List[Tuple[Path, Path]], 
                     val_data: List[Tuple[Path, Path]]):
    """
    Dataset को train/val folders में organize करें
    
    Args:
        product_name: Product का नाम
        train_data: Training data की list
        val_data: Validation data की list
    """
    base_path = Path(f"dataset/{product_name}")
    
    # Directories create करें
    train_images_dir = base_path / "images" / "train"
    train_labels_dir = base_path / "labels" / "train"
    val_images_dir = base_path / "images" / "val"
    val_labels_dir = base_path / "labels" / "val"
    
    # Create directories
    for dir_path in [train_images_dir, train_labels_dir, val_images_dir, val_labels_dir]:
        dir_path.mkdir(parents=True, exist_ok=True)
    
    print(f"\n{'='*60}")
    print("ORGANIZING DATASET...")
    print(f"{'='*60}\n")
    
    # Copy training data
    print(f"Copying {len(train_data)} training samples...")
    for img_path, label_path in train_data:
        # Copy image
        shutil.copy2(img_path, train_images_dir / img_path.name)
        # Copy label
        shutil.copy2(label_path, train_labels_dir / label_path.name)
    
    print(f"✓ Training data copied to:")
    print(f"  Images: {train_images_dir}")
    print(f"  Labels: {train_labels_dir}\n")
    
    # Copy validation data
    print(f"Copying {len(val_data)} validation samples...")
    for img_path, label_path in val_data:
        # Copy image
        shutil.copy2(img_path, val_images_dir / img_path.name)
        # Copy label
        shutil.copy2(label_path, val_labels_dir / label_path.name)
    
    print(f"✓ Validation data copied to:")
    print(f"  Images: {val_images_dir}")
    print(f"  Labels: {val_labels_dir}\n")
    
    print(f"{'='*60}")
    print(f"DATASET ORGANIZATION COMPLETED")
    print(f"{'='*60}\n")


def create_data_yaml(product_name: str) -> str:
    """
    YOLOv8 के लिए data.yaml file create करें
    
    Args:
        product_name: Product का नाम (class name के रूप में use होगा)
    
    Returns:
        data.yaml file का path
    """
    base_path = Path(f"dataset/{product_name}")
    yaml_path = base_path / "data.yaml"
    
    # Absolute paths use करें (YOLOv8 के लिए better)
    train_path = (base_path / "images" / "train").resolve()
    val_path = (base_path / "images" / "val").resolve()
    
    # YAML content
    data_config = {
        'train': str(train_path),
        'val': str(val_path),
        'nc': 1,  # Number of classes (single product)
        'names': [product_name]  # Class names
    }
    
    # Write YAML file
    with open(yaml_path, 'w') as f:
        yaml.dump(data_config, f, default_flow_style=False, sort_keys=False)
    
    print(f"✓ Created data.yaml: {yaml_path}\n")
    print("Configuration:")
    print(f"  Train path: {train_path}")
    print(f"  Val path: {val_path}")
    print(f"  Classes: {data_config['names']}")
    print(f"  Number of classes: {data_config['nc']}\n")
    
    return str(yaml_path)


def train_yolo_model(product_name: str, data_yaml_path: str, epochs: int = 50):
    """
    YOLOv8 model train करें
    
    Args:
        product_name: Product का नाम
        data_yaml_path: data.yaml file का path
        epochs: Training epochs की संख्या
    """
    print(f"{'='*60}")
    print("STARTING YOLOV8 TRAINING")
    print(f"{'='*60}\n")
    
    try:
        from ultralytics import YOLO
    except ImportError:
        print("❌ Error: ultralytics package not installed!")
        print("Install using: pip install ultralytics\n")
        return False
    
    # Models directory create करें
    models_dir = Path("models")
    models_dir.mkdir(exist_ok=True)
    
    # Model initialize करें (yolov8s.pt base model)
    print("Loading YOLOv8s base model...")
    try:
        model = YOLO('yolov8s.pt')
        print("✓ Base model loaded successfully\n")
    except Exception as e:
        print(f"❌ Error loading base model: {e}\n")
        return False
    
    # Training parameters
    print("Training Configuration:")
    print(f"  Base model: yolov8s.pt")
    print(f"  Dataset: {data_yaml_path}")
    print(f"  Epochs: {epochs}")
    print(f"  Image size: 640")
    print(f"  Device: auto (GPU if available)")
    print(f"\n{'='*60}\n")
    
    # Train करें
    try:
        results = model.train(
            data=data_yaml_path,
            epochs=epochs,
            imgsz=640,
            batch=16,
            name=f"{product_name}_training",
            project="runs/detect",
            patience=10,
            save=True,
            plots=True,
            verbose=True
        )
        
        print(f"\n{'='*60}")
        print("TRAINING COMPLETED!")
        print(f"{'='*60}\n")
        
        # Best model को models folder में save करें
        best_model_src = Path(f"runs/detect/{product_name}_training/weights/best.pt")
        best_model_dst = models_dir / f"{product_name}_v1.pt"
        
        if best_model_src.exists():
            shutil.copy2(best_model_src, best_model_dst)
            print(f"✓ Best model saved: {best_model_dst}\n")
        else:
            print(f"⚠️  Warning: Best model not found at {best_model_src}\n")
        
        # Training metrics print करें
        print("Training Metrics:")
        try:
            # Metrics file से results read करें
            metrics_file = Path(f"runs/detect/{product_name}_training/results.csv")
            if metrics_file.exists():
                print(f"  Detailed metrics: {metrics_file}")
            
            print(f"\n  Training results saved in: runs/detect/{product_name}_training/")
            print(f"  - weights/best.pt (best model)")
            print(f"  - weights/last.pt (last epoch)")
            print(f"  - results.csv (metrics)")
            print(f"  - confusion_matrix.png")
            print(f"  - results.png\n")
        except:
            pass
        
        return True
        
    except Exception as e:
        print(f"\n❌ Training Error: {e}\n")
        return False


def main():
    """Main function - dataset organize करें और model train करें"""
    parser = argparse.ArgumentParser(
        description="YOLOv8 model train करें with automatic dataset organization"
    )
    parser.add_argument(
        '--product', '-p',
        type=str,
        required=True,
        help="Product का नाम (e.g., apple, banana)"
    )
    parser.add_argument(
        '--epochs', '-e',
        type=int,
        default=50,
        help="Training epochs (default: 50)"
    )
    parser.add_argument(
        '--train-ratio', '-r',
        type=float,
        default=0.8,
        help="Training data ratio (default: 0.8 for 80%%)"
    )
    
    args = parser.parse_args()
    product_name = args.product.strip()
    
    # Product name validate करें
    if not product_name:
        print("❌ Error: Product name empty नहीं हो सकता!")
        return
    
    print(f"\n{'='*60}")
    print(f"🤖 YOLOV8 TRAINING PIPELINE")
    print(f"{'='*60}")
    print(f"Product: {product_name}")
    print(f"Epochs: {args.epochs}")
    print(f"Train/Val Split: {int(args.train_ratio*100)}/{int((1-args.train_ratio)*100)}")
    print(f"{'='*60}\n")
    
    # Step 1: Validate dataset
    print("Step 1: Validating dataset...")
    is_valid, error_msg = validate_dataset(product_name)
    
    if not is_valid:
        print(f"❌ Dataset validation failed: {error_msg}\n")
        print("कृपया ensure करें:")
        print(f"  1. Images exist: dataset/{product_name}/images/")
        print(f"  2. Labels exist: dataset/{product_name}/labels/raw/")
        print(f"  3. Labels are in YOLO format (.txt files)\n")
        return
    
    print("✓ Dataset validation passed\n")
    
    # Step 2: Find labeled images
    print("Step 2: Finding labeled images...")
    paired_data = find_labeled_images(product_name)
    
    if len(paired_data) == 0:
        print("❌ No labeled images found!")
        print("Images और उनके corresponding labels दोनों होने चाहिए\n")
        return
    
    print(f"✓ Found {len(paired_data)} labeled images\n")
    
    # Check minimum samples
    if len(paired_data) < 10:
        print(f"⚠️  Warning: केवल {len(paired_data)} samples हैं।")
        print("Better results के लिए कम से कम 50-100 samples recommend किए जाते हैं।")
        response = input("क्या continue करना चाहते हैं? (y/n): ")
        if response.lower() != 'y':
            print("Training cancelled.")
            return
        print()
    
    # Step 3: Split dataset
    print("Step 3: Splitting dataset...")
    train_data, val_data = split_dataset(paired_data, args.train_ratio)
    
    print(f"✓ Dataset split:")
    print(f"  Training samples: {len(train_data)}")
    print(f"  Validation samples: {len(val_data)}\n")
    
    # Step 4: Organize dataset
    print("Step 4: Organizing dataset into train/val folders...")
    organize_dataset(product_name, train_data, val_data)
    
    # Step 5: Create data.yaml
    print("Step 5: Creating data.yaml configuration...")
    data_yaml_path = create_data_yaml(product_name)
    
    # Step 6: Train model
    print("Step 6: Training YOLOv8 model...")
    print("⚠️  यह process कुछ समय ले सकता है (GPU पर तेज़ होगा)\n")
    
    success = train_yolo_model(product_name, data_yaml_path, args.epochs)
    
    if success:
        print(f"\n{'='*60}")
        print("🎉 TRAINING PIPELINE COMPLETED SUCCESSFULLY!")
        print(f"{'='*60}")
        print(f"\nTrained model: models/{product_name}_v1.pt")
        print(f"\nइस model को अब inference के लिए use किया जा सकता है:")
        print(f"  from ultralytics import YOLO")
        print(f"  model = YOLO('models/{product_name}_v1.pt')")
        print(f"  results = model.predict('test_image.jpg')")
        print(f"\n{'='*60}\n")
    else:
        print(f"\n{'='*60}")
        print("❌ TRAINING FAILED")
        print(f"{'='*60}\n")


if __name__ == "__main__":
    main()

