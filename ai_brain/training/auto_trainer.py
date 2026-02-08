# training/auto_trainer.py
"""
Automated Training Pipeline
Complete workflow: Capture → SAM2 Segmentation → Labeling → Training
"""

import cv2
import numpy as np
import shutil
import random
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, Callable
import yaml

from ai_brain.utils.config import get_config
from ai_brain.core.product_registry import get_product_registry
from ai_brain.core.camera_manager import CameraManager
from ai_brain.hardware.disk_controller import get_disk_controller
from ai_brain.training.sam2_segmenter import get_sam2_segmenter
from ultralytics import YOLO


class AutoTrainer:
    """Automated product training pipeline"""
    
    def __init__(self):
        """Initialize auto trainer"""
        self.config = get_config()
        self.product_registry = get_product_registry()
        
        # Components (lazy initialization)
        self.camera = None
        self.disk_controller = None
        self.sam2_segmenter = None
        
        # Training parameters
        self.min_images = self.config.get('training.min_images_per_product', 30)
        self.epochs = self.config.get('training.epochs', 100)
        self.batch_size = self.config.get('training.batch_size', 16)
        self.image_size = self.config.get('training.image_size', 640)
        self.train_val_split = self.config.get('training.train_val_split', 0.8)
        
        # Paths
        self.base_model = self.config.get('training.base_model', 'yolov8s.pt')
        self.unified_model_path = Path(self.config.get('detection.model_path', 
                                                       'models/unified_model_v1.pt'))
    
    def initialize_components(self, use_camera: bool = True, 
                            use_disk: bool = True,
                            use_sam2: bool = True) -> bool:
        """
        Initialize required components
        
        Args:
            use_camera: Initialize camera
            use_disk: Initialize rotating disk
            use_sam2: Initialize SAM2 segmenter
        
        Returns:
            True if all requested components initialized successfully
        """
        success = True
        
        if use_camera:
            print("[AUTO TRAINER] Initializing camera...")
            try:
                self.camera = CameraManager()
                print("✓ Camera initialized")
            except Exception as e:
                print(f"❌ Camera initialization failed: {e}")
                success = False
        
        if use_disk:
            print("[AUTO TRAINER] Initializing rotating disk...")
            try:
                self.disk_controller = get_disk_controller()
                if not self.disk_controller.is_connected:
                    print("⚠️  Disk controller not connected (will skip rotation)")
            except Exception as e:
                print(f"⚠️  Disk controller error: {e}")
        
        if use_sam2:
            print("[AUTO TRAINER] Initializing SAM2...")
            try:
                self.sam2_segmenter = get_sam2_segmenter()
                if not self.sam2_segmenter.load_model():
                    print("⚠️  SAM2 not loaded (will need manual labeling)")
                    self.sam2_segmenter = None
            except Exception as e:
                print(f"⚠️  SAM2 error: {e}")
                self.sam2_segmenter = None
        
        return success
    
    def capture_product_images(self, product_name: str, 
                              use_rotation: bool = True,
                              manual_mode: bool = False) -> str:
        """
        Capture images for product
        
        Args:
            product_name: Product name
            use_rotation: Use rotating disk for 360° capture
            manual_mode: Manual capture (press 's' to save)
        
        Returns:
            Path to captured images directory
        """
        # Create directory
        product_dir = Path(f"dataset/{product_name}/images/raw")
        product_dir.mkdir(parents=True, exist_ok=True)
        
        print(f"\n{'='*60}")
        print(f"CAPTURING IMAGES: {product_name}")
        print(f"{'='*60}")
        
        if not self.camera:
            self.camera = CameraManager()
        
        captured_count = 0
        
        if use_rotation and self.disk_controller and self.disk_controller.is_connected:
            # Automated 360° capture
            print(f"[AUTO TRAINER] Using rotating disk for capture")
            print(f"  Steps: {self.disk_controller.rotation_steps}")
            print(f"  Total images: {self.disk_controller.rotation_steps}")
            
            def capture_callback(step: int, angle: float):
                """Capture image at each rotation step"""
                nonlocal captured_count
                
                # Read frame with retry logic
                max_retries = 5
                for retry in range(max_retries):
                    ret, frame = self.camera.read()
                    if ret:
                        break
                    
                    print(f"  ⚠️ Camera read failed at step {step}, retry {retry+1}/{max_retries}")
                    import time
                    time.sleep(0.2)
                
                if not ret:
                    print(f"  ❌ Failed to capture frame at step {step} after {max_retries} retries")
                    return
                
                # Save image
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"{product_name}_angle{int(angle):03d}_{timestamp}.jpg"
                filepath = product_dir / filename
                
                cv2.imwrite(str(filepath), frame)
                captured_count += 1
                print(f"  ✓ Captured: {filename}")
            
            # Perform full rotation
            self.disk_controller.rotate_full_circle(callback=capture_callback)
            
        else:
            # Manual capture mode
            print(f"[AUTO TRAINER] Manual capture mode")
            print(f"  Press 's' to save image")
            print(f"  Press 'q' to finish (minimum {self.min_images} images)")
            print(f"  Rotate product manually for different angles")
            
            # Retry counters for camera issues
            consecutive_failures = 0
            max_consecutive_failures = 10
            force_quit = False  # Allow force quit with double 'q'
            
            # Create window first
            window_name = f"Capture: {product_name}"
            cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
            
            print(f"\n💡 CONTROLS:")
            print(f"   's' = Save current frame")
            print(f"   'q' = Quit (after {self.min_images} images)")
            print(f"   'qq' = Force quit (double tap)")
            
            while True:
                ret, frame = self.camera.read()
                
                if not ret or frame is None:
                    consecutive_failures += 1
                    print(f"  ⚠️ Camera read failed (attempt {consecutive_failures}/{max_consecutive_failures})")
                    
                    # Show black frame with error message
                    error_frame = np.zeros((480, 640, 3), dtype=np.uint8)
                    cv2.putText(error_frame, "CAMERA ERROR - Retrying...", 
                               (50, 240), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
                    cv2.imshow(window_name, error_frame)
                    
                    # Wait a bit before retrying
                    import time
                    time.sleep(0.1)
                    
                    # If too many failures, try to reinitialize camera
                    if consecutive_failures >= max_consecutive_failures:
                        print(f"  ❌ Too many camera failures, attempting to reinitialize...")
                        self.camera.release()
                        time.sleep(0.5)
                        self.camera = CameraManager()
                        consecutive_failures = 0
                    
                    key = cv2.waitKey(1) & 0xFF
                    if key == ord('q'):
                        print("\n⚠️  Quitting due to camera errors...")
                        break
                    
                    continue  # Try again instead of breaking
                
                # Reset failure counter on success
                consecutive_failures = 0
                
                # Create display frame with overlay (DO NOT save this)
                display_frame = frame.copy()
                
                # Add semi-transparent background for text
                overlay = display_frame.copy()
                cv2.rectangle(overlay, (10, 10), (550, 120), (0, 0, 0), -1)
                cv2.addWeighted(overlay, 0.5, display_frame, 0.5, 0, display_frame)
                
                # Status text
                status_text = f"Captured: {captured_count} / {self.min_images} (minimum)"
                cv2.putText(display_frame, status_text, (20, 40),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
                
                cv2.putText(display_frame, "Press 's' to SAVE, 'q' to FINISH", 
                           (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
                
                # Show if minimum reached
                if captured_count >= self.min_images:
                    cv2.putText(display_frame, "Ready to finish! Press 'q'", 
                               (20, 110), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                
                cv2.imshow(window_name, display_frame)
                
                key = cv2.waitKey(1) & 0xFF  # Changed to 1ms for faster key detection
                
                if key == ord('s') or key == ord('S'):
                    # Save ORIGINAL frame (without text overlay)
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
                    filename = f"{product_name}_{timestamp}.jpg"
                    filepath = product_dir / filename
                    
                    # Save the clean frame, not display_frame
                    cv2.imwrite(str(filepath), frame)
                    captured_count += 1
                    print(f"  ✓ Saved: {filename} (Total: {captured_count})")
                    
                    # Flash effect
                    import time
                    flash = np.ones_like(frame) * 255
                    cv2.imshow(window_name, flash)
                    cv2.waitKey(50)
                
                elif key == ord('q') or key == ord('Q'):
                    if captured_count >= self.min_images:
                        print(f"\n✓ Capture complete: {captured_count} images")
                        break
                    else:
                        if not force_quit:
                            print(f"\n⚠️  Need at least {self.min_images} images (current: {captured_count})")
                            print(f"   Press 'q' again within 2 seconds to force quit")
                            force_quit = True
                            
                            # Wait 2 seconds for second 'q'
                            import time
                            start_wait = time.time()
                            while time.time() - start_wait < 2.0:
                                key2 = cv2.waitKey(100) & 0xFF
                                if key2 == ord('q') or key2 == ord('Q'):
                                    print("  Force quit confirmed!")
                                    break
                            else:
                                # Timeout, reset force_quit
                                force_quit = False
                                print("  Continuing capture...")
                                continue
                            
                        # Force quit
                        print(f"\n⚠️  Exiting with only {captured_count} images")
                        break
                
                elif key == 27:  # ESC key
                    print(f"\n⚠️  Cancelled by user (ESC)")
                    break
            
            cv2.destroyAllWindows()
        
        print(f"\n✓ Captured {captured_count} images")
        print(f"  Location: {product_dir}")
        
        return str(product_dir)
    
    def auto_label_images(self, product_name: str, class_id: int) -> bool:
        """
        Automatically label images using SAM2
        
        Args:
            product_name: Product name
            class_id: Product class ID (for registry, not used in labels)
        
        Returns:
            True if successful
        """
        if not self.sam2_segmenter:
            print("❌ SAM2 not available for auto-labeling")
            print("⚠️  Use manual labeling instead")
            return False
        
        print(f"\n{'='*60}")
        print(f"AUTO-LABELING: {product_name}")
        print(f"{'='*60}")
        
        # Paths
        images_dir = Path(f"dataset/{product_name}/images/raw")
        labels_dir = Path(f"dataset/{product_name}/labels/raw")
        labels_dir.mkdir(parents=True, exist_ok=True)
        
        # Process batch
        # NOTE: For single-product training, YOLO expects class_id=0
        # The class_id parameter is for product registry tracking only
        stats = self.sam2_segmenter.process_batch(
            str(images_dir),
            str(labels_dir),
            class_id=0,  # Always use 0 for single-product training
            visualize=False
        )
        
        success_rate = stats['success'] / stats['total'] * 100 if stats['total'] > 0 else 0
        
        print(f"\n✓ Auto-labeling complete")
        print(f"  Success rate: {success_rate:.1f}%")
        
        return success_rate >= 80.0  # At least 80% success
    
    def prepare_dataset(self, product_name: str) -> tuple:
        """
        Prepare dataset for training (train/val split)
        
        Args:
            product_name: Product name
        
        Returns:
            (train_count, val_count) tuple
        """
        print(f"\n{'='*60}")
        print(f"PREPARING DATASET: {product_name}")
        print(f"{'='*60}")
        
        # Paths
        raw_images_dir = Path(f"dataset/{product_name}/images/raw")
        raw_labels_dir = Path(f"dataset/{product_name}/labels/raw")
        
        train_images_dir = Path(f"dataset/{product_name}/images/train")
        train_labels_dir = Path(f"dataset/{product_name}/labels/train")
        val_images_dir = Path(f"dataset/{product_name}/images/val")
        val_labels_dir = Path(f"dataset/{product_name}/labels/val")
        
        # Create directories
        for d in [train_images_dir, train_labels_dir, val_images_dir, val_labels_dir]:
            d.mkdir(parents=True, exist_ok=True)
        
        # Find labeled images
        valid_extensions = {'.jpg', '.jpeg', '.png', '.bmp'}
        image_files = [f for f in raw_images_dir.iterdir()
                      if f.suffix.lower() in valid_extensions]
        
        # Filter images with labels
        paired_data = []
        for img_file in image_files:
            label_file = raw_labels_dir / f"{img_file.stem}.txt"
            if label_file.exists():
                paired_data.append((img_file, label_file))
        
        print(f"Found {len(paired_data)} labeled images")
        
        # Shuffle
        random.shuffle(paired_data)
        
        # Split
        split_idx = int(len(paired_data) * self.train_val_split)
        train_data = paired_data[:split_idx]
        val_data = paired_data[split_idx:]
        
        print(f"  Train: {len(train_data)} images")
        print(f"  Val: {len(val_data)} images")
        
        # Copy files
        for img, label in train_data:
            shutil.copy2(img, train_images_dir / img.name)
            shutil.copy2(label, train_labels_dir / label.name)
        
        for img, label in val_data:
            shutil.copy2(img, val_images_dir / img.name)
            shutil.copy2(label, val_labels_dir / label.name)
        
        print(f"✓ Dataset prepared")
        
        return len(train_data), len(val_data)
    
    def create_data_yaml(self, product_name: str, class_id: int) -> str:
        """
        Create data.yaml for YOLOv8 training
        
        Args:
            product_name: Product name
            class_id: YOLO class ID
        
        Returns:
            Path to data.yaml file
        """
        # Get all products for multi-class training
        products = self.product_registry.get_all_products()
        
        # Build class names dict
        class_names = {}
        for product in products:
            cid = product.get('class_id')
            if cid is not None:
                class_names[cid] = product['name']
        
        # Ensure current product is included
        class_names[class_id] = product_name
        
        # Sort by class ID
        sorted_classes = sorted(class_names.items())
        class_list = [name for _, name in sorted_classes]
        
        # Create data.yaml
        dataset_path = Path(f"dataset/{product_name}")
        yaml_path = dataset_path / "data.yaml"
        
        data_config = {
            'path': str(dataset_path.resolve()),
            'train': 'images/train',
            'val': 'images/val',
            'nc': len(class_list),
            'names': class_list
        }
        
        with open(yaml_path, 'w') as f:
            yaml.dump(data_config, f, default_flow_style=False, sort_keys=False)
        
        print(f"✓ Created data.yaml: {yaml_path}")
        print(f"  Classes: {class_list}")
        
        return str(yaml_path)
    
    def train_model(self, data_yaml: str, product_name: str,
                   incremental: bool = True) -> Optional[str]:
        """
        Train YOLOv8 model
        
        Args:
            data_yaml: Path to data.yaml
            product_name: Product name
            incremental: Incremental training (fine-tune existing model)
        
        Returns:
            Path to trained model or None if failed
        """
        print(f"\n{'='*60}")
        print(f"TRAINING MODEL: {product_name}")
        print(f"{'='*60}")
        
        # Determine base model
        if incremental and self.unified_model_path.exists():
            base_model = str(self.unified_model_path)
            print(f"[TRAINING] Incremental training from: {base_model}")
        else:
            base_model = self.base_model
            print(f"[TRAINING] Training from scratch using: {base_model}")
        
        try:
            # Load model
            model = YOLO(base_model)
            
            # Training parameters
            print(f"\nTraining configuration:")
            print(f"  Epochs: {self.epochs}")
            print(f"  Batch size: {self.batch_size}")
            print(f"  Image size: {self.image_size}")
            print(f"  Device: {self.config.get('detection.device', 'cuda')}")
            print()
            
            # Train
            results = model.train(
                data=data_yaml,
                epochs=self.epochs,
                batch=self.batch_size,
                imgsz=self.image_size,
                name=f"{product_name}_training",
                project="runs/detect",
                patience=self.config.get('training.patience', 15),
                save=True,
                plots=True,
                verbose=True,
                device=self.config.get('detection.device', 'cuda')
            )
            
            # Get best model from results (YOLO may append numbers like training2, training3)
            # results.save_dir contains the actual directory used
            save_dir = Path(results.save_dir)
            best_model_path = save_dir / "weights" / "best.pt"
            
            if best_model_path.exists():
                print(f"\n✓ Training complete!")
                print(f"  Best model: {best_model_path}")
                
                # Copy to unified model location
                models_dir = Path("models")
                models_dir.mkdir(exist_ok=True)
                
                # Backup existing model
                if self.unified_model_path.exists():
                    backup_path = self.unified_model_path.with_suffix('.pt.backup')
                    shutil.copy2(self.unified_model_path, backup_path)
                    print(f"  Backup created: {backup_path}")
                
                # Update unified model
                shutil.copy2(best_model_path, self.unified_model_path)
                print(f"  ✓ Updated unified model: {self.unified_model_path}")
                
                return str(best_model_path)
            else:
                print(f"❌ Best model not found at: {best_model_path}")
                print(f"   Save directory was: {save_dir}")
                
                # Try to find any .pt file in weights folder
                weights_dir = save_dir / "weights"
                if weights_dir.exists():
                    pt_files = list(weights_dir.glob("*.pt"))
                    if pt_files:
                        print(f"   Found models: {[f.name for f in pt_files]}")
                        # Use last.pt as fallback
                        last_model = weights_dir / "last.pt"
                        if last_model.exists():
                            print(f"   Using last.pt as fallback")
                            
                            # Backup existing model
                            if self.unified_model_path.exists():
                                backup_path = self.unified_model_path.with_suffix('.pt.backup')
                                shutil.copy2(self.unified_model_path, backup_path)
                            
                            shutil.copy2(last_model, self.unified_model_path)
                            print(f"  ✓ Updated unified model: {self.unified_model_path}")
                            return str(last_model)
                
                print(f"❌ Training failed: no model found")
                return None
                
        except Exception as e:
            print(f"❌ Training error: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def register_product(self, product_name: str, category: str,
                        training_images: int, class_id: int) -> bool:
        """
        Register trained product in registry
        Updates if exists, creates if new
        
        Args:
            product_name: Product name
            category: Product category
            training_images: Number of training images
            class_id: YOLO class ID
        
        Returns:
            True if successful
        """
        print(f"\n[AUTO TRAINER] Registering product in database...")
        
        # Check if product already exists
        existing = self.product_registry.find_by_name(product_name)
        
        if existing:
            # Update existing product
            print(f"⚠️  Product already exists: {existing['name']} (SKU: {existing['sku']})")
            print(f"   Updating product information...")
            
            success = self.product_registry.update_product(
                existing['sku'],
                category=category,
                training_images=training_images,
                class_id=class_id,
                active=True
            )
            
            if success:
                print(f"✓ Product updated: {existing['sku']}")
                return True
            else:
                print("❌ Failed to update product")
                return False
        else:
            # Create new product
            product = self.product_registry.add_product(
                name=product_name,
                category=category,
                training_images=training_images,
                class_id=class_id
            )
            
            if product:
                print(f"✓ Product registered: {product['sku']}")
                return True
            else:
                print("❌ Failed to register product")
                return False
    
    def train_new_product(self, product_name: str, category: str = "General",
                         use_rotation: bool = True,
                         manual_capture: bool = False) -> bool:
        """
        Complete pipeline: train a new product from scratch
        
        Args:
            product_name: Product name
            category: Product category
            use_rotation: Use rotating disk for capture
            manual_capture: Manual capture mode
        
        Returns:
            True if successful
        """
        print(f"\n{'='*60}")
        print(f"🚀 AUTO TRAINING PIPELINE")
        print(f"{'='*60}")
        print(f"Product: {product_name}")
        print(f"Category: {category}")
        print(f"{'='*60}\n")
        
        # Check if product already exists
        existing = self.product_registry.find_by_name(product_name)
        if existing:
            print(f"⚠️  Product already exists: {existing['sku']}")
            response = input("Retrain? (y/n): ")
            if response.lower() != 'y':
                return False
            class_id = existing['class_id']
        else:
            # Assign new class ID (start from 80 to avoid COCO class conflict)
            # COCO classes: 0-79 (80 classes)
            # Custom products: 80+ (non-conflicting)
            products = self.product_registry.get_all_products()
            if products:
                class_id = max(p.get('class_id', 79) for p in products) + 1
            else:
                class_id = 80  # First custom product after COCO classes
            
            print(f"Assigned class ID: {class_id} (Custom product ID)")
        
        # Step 1: Initialize components
        print(f"\n[STEP 1] Initializing components...")
        if not self.initialize_components(use_camera=True, 
                                         use_disk=use_rotation,
                                         use_sam2=True):
            print("❌ Component initialization failed")
            return False
        
        # Step 2: Capture images
        print(f"\n[STEP 2] Capturing product images...")
        images_dir = self.capture_product_images(product_name, 
                                                use_rotation=use_rotation,
                                                manual_mode=manual_capture)
        
        # Step 3: Auto-label with SAM2
        print(f"\n[STEP 3] Auto-labeling images...")
        if not self.auto_label_images(product_name, class_id):
            print("⚠️  Auto-labeling failed or incomplete")
            print("   Use manual labeling: python ai_brain/training/labeling_ui.py")
            return False
        
        # Step 4: Prepare dataset
        print(f"\n[STEP 4] Preparing dataset...")
        train_count, val_count = self.prepare_dataset(product_name)
        
        if train_count < self.min_images * 0.8:  # At least 80% of minimum for train
            print(f"❌ Insufficient training images: {train_count}")
            return False
        
        # Step 5: Create data.yaml
        print(f"\n[STEP 5] Creating dataset configuration...")
        data_yaml = self.create_data_yaml(product_name, class_id)
        
        # Step 6: Train model
        print(f"\n[STEP 6] Training model...")
        trained_model = self.train_model(data_yaml, product_name, incremental=True)
        
        if not trained_model:
            print("❌ Training failed")
            return False
        
        # Step 7: Register product
        print(f"\n[STEP 7] Registering product...")
        if not self.register_product(product_name, category, 
                                    train_count + val_count, class_id):
            print("❌ Registration failed")
            return False
        
        # Success!
        print(f"\n{'='*60}")
        print(f"🎉 SUCCESS! Product training complete")
        print(f"{'='*60}")
        print(f"Product: {product_name}")
        print(f"Class ID: {class_id}")
        print(f"Training images: {train_count}")
        print(f"Validation images: {val_count}")
        print(f"Model: {self.unified_model_path}")
        print(f"{'='*60}\n")
        
        return True
    
    def train_existing_dataset(self, product_name: str, category: str = "General") -> bool:
        """
        Train model using already captured and labeled dataset
        Skip capture and labeling - directly prepare and train
        
        Args:
            product_name: Product name (must have existing dataset)
            category: Product category
        
        Returns:
            True if successful
        """
        print(f"\n{'='*60}")
        print(f"🔄 TRAIN EXISTING DATASET")
        print(f"{'='*60}")
        print(f"Product: {product_name}")
        print(f"Category: {category}")
        print(f"{'='*60}\n")
        
        # Check if dataset exists
        dataset_dir = Path(f"dataset/{product_name}")
        images_raw = dataset_dir / "images" / "raw"
        labels_raw = dataset_dir / "labels" / "raw"
        
        if not images_raw.exists() or not labels_raw.exists():
            print(f"❌ Dataset not found for product: {product_name}")
            print(f"   Expected locations:")
            print(f"   - {images_raw}")
            print(f"   - {labels_raw}")
            return False
        
        # Count images and labels
        image_files = list(images_raw.glob("*.jpg")) + list(images_raw.glob("*.png"))
        label_files = list(labels_raw.glob("*.txt"))
        
        print(f"Found {len(image_files)} images and {len(label_files)} labels")
        
        if len(image_files) == 0 or len(label_files) == 0:
            print("❌ No images or labels found in dataset")
            return False
        
        if len(label_files) < self.min_images * 0.5:
            print(f"⚠️  Warning: Only {len(label_files)} labeled images")
            print(f"   Recommended: At least {self.min_images} images")
            response = input("Continue anyway? (y/n): ")
            if response.lower() != 'y':
                return False
        
        # Check if product already exists
        existing = self.product_registry.find_by_name(product_name)
        if existing:
            print(f"⚠️  Product already exists: {existing['sku']}")
            print(f"   Class ID: {existing['class_id']}")
            class_id = existing['class_id']
        else:
            # Assign new class ID
            products = self.product_registry.get_all_products()
            if products:
                class_id = max(p.get('class_id', 79) for p in products) + 1
            else:
                class_id = 80
            
            print(f"Assigned class ID: {class_id} (Custom product ID)")
        
        # Fix label class IDs to 0 (for single-product training)
        print(f"\n[STEP 1] Fixing label class IDs...")
        fixed_count = 0
        for label_file in label_files:
            try:
                content = label_file.read_text()
                # Replace any class ID at start with 0
                lines = content.strip().split('\n')
                new_lines = []
                for line in lines:
                    parts = line.split()
                    if len(parts) >= 5:
                        # Change class ID to 0
                        parts[0] = '0'
                        new_lines.append(' '.join(parts))
                
                if new_lines:
                    label_file.write_text('\n'.join(new_lines) + '\n')
                    fixed_count += 1
            except Exception as e:
                print(f"⚠️  Error fixing {label_file.name}: {e}")
        
        print(f"✓ Fixed {fixed_count} label files (class_id → 0)")
        
        # Step 2: Prepare dataset
        print(f"\n[STEP 2] Preparing dataset...")
        train_count, val_count = self.prepare_dataset(product_name)
        
        if train_count < 5:  # Minimum 5 training images
            print(f"❌ Insufficient training images: {train_count}")
            return False
        
        print(f"✓ Dataset prepared: {train_count} train, {val_count} val")
        
        # Step 3: Create data.yaml
        print(f"\n[STEP 3] Creating dataset configuration...")
        data_yaml = self.create_data_yaml(product_name, class_id)
        
        # Step 4: Train model
        print(f"\n[STEP 4] Training model...")
        trained_model = self.train_model(data_yaml, product_name, incremental=True)
        
        if not trained_model:
            print("❌ Training failed")
            return False
        
        # Step 5: Register product
        print(f"\n[STEP 5] Registering product...")
        if not self.register_product(product_name, category, 
                                    train_count + val_count, class_id):
            print("❌ Registration failed")
            return False
        
        # Success!
        print(f"\n{'='*60}")
        print(f"🎉 SUCCESS! Existing dataset trained successfully")
        print(f"{'='*60}")
        print(f"Product: {product_name}")
        print(f"Class ID: {class_id}")
        print(f"Training images: {train_count}")
        print(f"Validation images: {val_count}")
        print(f"Model: {self.unified_model_path}")
        print(f"{'='*60}\n")
        
        return True


# Global instance
_auto_trainer = None


def get_auto_trainer() -> AutoTrainer:
    """Get global auto trainer instance (singleton)"""
    global _auto_trainer
    if _auto_trainer is None:
        _auto_trainer = AutoTrainer()
    return _auto_trainer


# CLI interface
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Automated Product Training Pipeline")
    parser.add_argument('--product', '-p', required=True, help="Product name")
    parser.add_argument('--category', '-c', default="General", help="Product category")
    parser.add_argument('--manual', '-m', action='store_true', help="Manual capture mode")
    parser.add_argument('--no-rotation', action='store_true', help="Disable rotating disk")
    
    args = parser.parse_args()
    
    trainer = get_auto_trainer()
    success = trainer.train_new_product(
        args.product,
        args.category,
        use_rotation=not args.no_rotation,
        manual_capture=args.manual
    )
    
    exit(0 if success else 1)
