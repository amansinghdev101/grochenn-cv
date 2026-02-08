"""
Manual Labeling Tool Launcher - LabelImg Integration
Images को manually label करने के लिए LabelImg tool को launch करता है

Usage: python manual_label.py --product <product_name>
"""

import os
import sys
import argparse
import subprocess
from pathlib import Path


def check_labelimg_installed() -> bool:
    """
    Check करें कि LabelImg installed है या नहीं
    
    Returns:
        True अगर installed है, False otherwise
    """
    try:
        import labelImg
        return True
    except ImportError:
        return False


def create_directories(product_name: str) -> tuple:
    """
    Images और labels के लिए directories बनाएं
    
    Args:
        product_name: Product का नाम
    
    Returns:
        (images_path, labels_path) की tuple
    """
    images_path = Path(f"dataset/{product_name}/images/raw")
    labels_path = Path(f"dataset/{product_name}/labels/raw")
    
    images_path.mkdir(parents=True, exist_ok=True)
    labels_path.mkdir(parents=True, exist_ok=True)
    
    print(f"✓ Images directory: {images_path}")
    print(f"✓ Labels directory: {labels_path}")
    
    return str(images_path.resolve()), str(labels_path.resolve())


def create_classes_file(product_name: str, labels_path: str):
    """
    Classes.txt file बनाएं (single class के लिए)
    
    Args:
        product_name: Product का नाम (class name के रूप में use होगा)
        labels_path: Labels directory का path
    """
    classes_file = Path(labels_path).parent / "classes.txt"
    
    with open(classes_file, 'w') as f:
        f.write(product_name + '\n')
    
    print(f"✓ Classes file created: {classes_file}")
    return str(classes_file.resolve())


def create_predefined_classes(product_name: str) -> str:
    """
    LabelImg के लिए predefined_classes.txt बनाएं
    
    Args:
        product_name: Product का नाम
    
    Returns:
        Predefined classes file का path
    """
    # Temporary file current directory में बनाएं
    classes_file = Path("predefined_classes.txt")
    
    with open(classes_file, 'w') as f:
        f.write(product_name + '\n')
    
    return str(classes_file.resolve())


def launch_labelimg(images_path: str, labels_path: str, classes_file: str):
    """
    LabelImg tool को launch करें
    
    Args:
        images_path: Images directory का path
        labels_path: Labels save करने के लिए directory
        classes_file: Predefined classes file का path
    """
    print("\n" + "="*60)
    print("🚀 Launching LabelImg...")
    print("="*60)
    print("\nLABELING INSTRUCTIONS:")
    print("  1. LabelImg window में images दिखाई देंगे")
    print("  2. 'w' key press करें bounding box draw करने के लिए")
    print("  3. Mouse से object के around box draw करें")
    print("  4. Class select करें (already set होगा)")
    print("  5. 'Ctrl+S' से save करें")
    print("  6. 'd' key से next image पर जाएं")
    print("  7. 'a' key से previous image पर जाएं")
    print("\n⚠️  Important:")
    print("  - LabelImg window में 'PascalVOC' से 'YOLO' format switch करें")
    print("  - Save directory already set है")
    print("="*60 + "\n")
    
    try:
        # Method 1: Direct labelImg command (works if installed via pip)
        import shutil
        labelimg_path = shutil.which("labelImg")
        
        if labelimg_path:
            print("✓ Found labelImg executable")
            cmd = [labelimg_path, images_path, classes_file, labels_path]
            subprocess.run(cmd)
        else:
            # Method 2: Try as Python script
            try:
                import labelImg.labelImg as labelImg_module
                print("✓ Running labelImg as Python module")
                # Run labelImg directly
                sys.argv = ['labelImg', images_path, classes_file, labels_path]
                labelImg_module.main()
            except ImportError:
                # Method 3: Try labelme-based command
                print("⚠️  Direct launch failed, trying alternative method...")
                cmd = ["labelImg", images_path, classes_file, labels_path]
                subprocess.run(cmd, shell=True)
        
    except Exception as e:
        print(f"\n❌ Error launching LabelImg: {e}")
        print(f"Error type: {type(e).__name__}")
        print("\n" + "="*60)
        print("ALTERNATIVE MANUAL METHOD:")
        print("="*60)
        print("\n1. Terminal में नई window खोलें")
        print("2. Run करें: labelImg")
        print(f"3. Open Dir click करें: {images_path}")
        print(f"4. Change Save Dir click करें: {labels_path}")
        print(f"5. View menu → Auto Save mode ON करें")
        print(f"6. Format: YOLO (bottom right से switch करें)")
        print("\n7. Labeling start करें:")
        print("   • 'w' key → bounding box draw करें")
        print("   • Mouse से charger के around box draw करें")
        print("   • 'Ctrl+S' → save करें")
        print("   • 'd' → next image")
        print("\n" + "="*60)
        input("\nPress Enter to continue...")


def count_images(images_path: str) -> int:
    """
    Images directory में कितनी images हैं count करें
    
    Args:
        images_path: Images directory का path
    
    Returns:
        Images की संख्या
    """
    valid_extensions = {'.jpg', '.jpeg', '.png', '.bmp'}
    images = [f for f in Path(images_path).iterdir() 
              if f.suffix.lower() in valid_extensions]
    return len(images)


def main():
    """Main function - LabelImg setup और launch करें"""
    parser = argparse.ArgumentParser(
        description="LabelImg tool को launch करके manual labeling के लिए"
    )
    parser.add_argument(
        '--product', '-p',
        type=str,
        required=True,
        help="Product का नाम (e.g., apple, banana)"
    )
    
    args = parser.parse_args()
    product_name = args.product.strip()
    
    # Product name validate करें
    if not product_name:
        print("❌ Error: Product name empty नहीं हो सकता!")
        return
    
    print(f"\n{'='*60}")
    print(f"📦 MANUAL LABELING TOOL")
    print(f"{'='*60}")
    print(f"Product: {product_name}")
    print(f"{'='*60}\n")
    
    # LabelImg installed है या नहीं check करें
    if not check_labelimg_installed():
        print("❌ Error: LabelImg installed नहीं है!\n")
        print("कृपया install करें:")
        print("  pip install labelImg\n")
        print("या:")
        print("  pip install pyqt5 lxml")
        print("  pip install labelImg\n")
        return
    
    print("✓ LabelImg installed है\n")
    
    # Directories setup करें
    images_path, labels_path = create_directories(product_name)
    
    # Images count करें
    num_images = count_images(images_path)
    
    if num_images == 0:
        print(f"\n⚠️  Warning: {images_path} में कोई images नहीं हैं!")
        print("पहले capture.py से images capture करें:")
        print(f"  python training/capture.py --product {product_name}\n")
        
        response = input("क्या फिर भी LabelImg खोलना चाहते हैं? (y/n): ")
        if response.lower() != 'y':
            print("Exiting...")
            return
    else:
        print(f"✓ Found {num_images} images to label\n")
    
    # Classes file बनाएं
    classes_file = create_predefined_classes(product_name)
    
    # LabelImg launch करें
    launch_labelimg(images_path, labels_path, classes_file)
    
    # Cleanup - temporary classes file delete करें
    try:
        Path(classes_file).unlink(missing_ok=True)
    except:
        pass
    
    print("\n" + "="*60)
    print("✅ Labeling session completed!")
    print(f"Labels saved in: {labels_path}")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()

