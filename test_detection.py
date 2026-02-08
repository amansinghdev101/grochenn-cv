#!/usr/bin/env python3
"""
Quick test script to verify model and product registration
"""

import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

from ai_brain.core.product_registry import get_product_registry
from ultralytics import YOLO

def test_model():
    """Test if model file exists and loads"""
    print("="*60)
    print("🧪 TESTING MODEL")
    print("="*60)
    
    model_path = Path("models/unified_model_v1.pt")
    
    if not model_path.exists():
        print(f"❌ Model not found: {model_path}")
        return False
    
    print(f"✓ Model file exists: {model_path}")
    print(f"  Size: {model_path.stat().st_size / (1024*1024):.1f} MB")
    
    try:
        model = YOLO(str(model_path))
        print(f"✓ Model loaded successfully")
        print(f"  Classes: {model.names}")
        return True
    except Exception as e:
        print(f"❌ Failed to load model: {e}")
        return False

def test_registry():
    """Test product registry"""
    print("\n" + "="*60)
    print("🧪 TESTING PRODUCT REGISTRY")
    print("="*60)
    
    try:
        registry = get_product_registry()
        products = registry.get_all_products()
        
        print(f"✓ Registry loaded")
        print(f"  Total products: {len(products)}")
        
        if products:
            print(f"\n📦 Registered Products:")
            for product in products:
                print(f"  - {product['name']}")
                print(f"    SKU: {product['sku']}")
                print(f"    Class ID: {product['class_id']}")
                print(f"    Category: {product['category']}")
                print(f"    Training Images: {product['training_images']}")
                print(f"    Status: {'✓ Active' if product.get('active') else '✗ Inactive'}")
                print()
        else:
            print("  No products registered yet")
        
        return True
    except Exception as e:
        print(f"❌ Failed to load registry: {e}")
        return False

def main():
    """Run all tests"""
    print("\n🔍 GROCHENN SYSTEM TEST")
    print()
    
    model_ok = test_model()
    registry_ok = test_registry()
    
    print("="*60)
    if model_ok and registry_ok:
        print("✅ ALL TESTS PASSED!")
        print("="*60)
        print("\n🚀 System is ready for detection!")
        print("   Run: python main.py")
        return 0
    else:
        print("❌ SOME TESTS FAILED")
        print("="*60)
        return 1

if __name__ == "__main__":
    sys.exit(main())

