#!/usr/bin/env python3
"""
Continue Training After Manual Image Capture
Skips capture and SAM2, proceeds directly to training
"""

import sys
from pathlib import Path

# Add project to path
sys.path.insert(0, str(Path(__file__).parent))

from ai_brain.training.auto_trainer import get_auto_trainer

def continue_training(product_name: str, category: str = "General"):
    """Continue training from dataset preparation onwards"""
    
    print(f"\n{'='*60}")
    print(f"🚀 CONTINUING TRAINING: {product_name}")
    print(f"{'='*60}\n")
    
    trainer = get_auto_trainer()
    
    # Get class ID (should be 80 for first product)
    products = trainer.product_registry.get_all_products()
    if products:
        class_id = max(p.get('class_id', 79) for p in products) + 1
    else:
        class_id = 80
    
    print(f"Product: {product_name}")
    print(f"Category: {category}")
    print(f"Class ID: {class_id}")
    print(f"\n{'='*60}\n")
    
    # Step 4: Prepare dataset
    print(f"[STEP 4] Preparing dataset...")
    train_count, val_count = trainer.prepare_dataset(product_name)
    
    if train_count < 20:  # Need at least 20 for training
        print(f"❌ Insufficient training images: {train_count}")
        return False
    
    print(f"  ✓ Train images: {train_count}")
    print(f"  ✓ Val images: {val_count}")
    
    # Step 5: Create data.yaml
    print(f"\n[STEP 5] Creating dataset configuration...")
    data_yaml = trainer.create_data_yaml(product_name, class_id)
    print(f"  ✓ Created: {data_yaml}")
    
    # Step 6: Train model
    print(f"\n[STEP 6] Training model...")
    print(f"  This will take 5-15 minutes...")
    print(f"  Using GPU: CUDA available")
    print(f"  Epochs: {trainer.epochs}")
    print(f"  Batch size: {trainer.batch_size}")
    
    trained_model = trainer.train_model(data_yaml, product_name, incremental=True)
    
    if not trained_model:
        print("❌ Training failed")
        return False
    
    print(f"\n  ✓ Model trained: {trained_model}")
    
    # Step 7: Register product
    print(f"\n[STEP 7] Registering product...")
    success = trainer.register_product(
        product_name=product_name,
        category=category,
        class_id=class_id,
        training_images=train_count + val_count
    )
    
    if success:
        print(f"\n{'='*60}")
        print(f"✅ TRAINING COMPLETE!")
        print(f"{'='*60}")
        print(f"\nProduct: {product_name}")
        print(f"SKU: {trainer.product_registry.find_by_name(product_name)['sku']}")
        print(f"Class ID: {class_id}")
        print(f"Training images: {train_count + val_count}")
        print(f"Model: {trainer.unified_model_path}")
        print(f"\n🎉 Ready for detection!")
        print(f"\nNext steps:")
        print(f"  1. Run: python main.py")
        print(f"  2. Go to 'Detection' tab")
        print(f"  3. Start detection")
        print(f"  4. Show your {product_name} to camera!")
        return True
    else:
        print("❌ Product registration failed")
        return False


if __name__ == "__main__":
    product_name = "cell"
    category = "General"
    
    if len(sys.argv) > 1:
        product_name = sys.argv[1]
    if len(sys.argv) > 2:
        category = sys.argv[2]
    
    success = continue_training(product_name, category)
    sys.exit(0 if success else 1)


