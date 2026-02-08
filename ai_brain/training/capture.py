"""
Camera Capture Script for Product Dataset Collection
Product के images को capture करने के लिए OpenCV based script

Usage: python capture.py --product <product_name>
"""

import cv2
import os
import argparse
from datetime import datetime
from pathlib import Path


def create_directories(product_name: str) -> str:
    """
    Dataset के लिए आवश्यक directories बनाएं
    
    Args:
        product_name: Product का नाम
    
    Returns:
        Images save करने के लिए directory path
    """
    base_path = Path(f"dataset/{product_name}/images/raw")
    base_path.mkdir(parents=True, exist_ok=True)
    print(f"✓ Directory created: {base_path}")
    return str(base_path)


def capture_images(product_name: str):
    """
    Camera से images capture करें और save करें
    
    Args:
        product_name: Product का नाम
    """
    # Directory setup करें
    save_dir = create_directories(product_name)
    
    print("\n🔍 Trying to open camera...")
    print("Testing camera indices: 0, 1, 2...")
    
    # Camera initialize करें - multiple indices try करें
    cap = None
    for camera_idx in [0, 1, 2]:
        print(f"Trying camera index {camera_idx}...")
        cap = cv2.VideoCapture(camera_idx, cv2.CAP_DSHOW)  # DirectShow for Windows
        if cap.isOpened():
            print(f"✓ Camera opened successfully at index {camera_idx}")
            break
        cap.release()
        cap = None
    
    if cap is None or not cap.isOpened():
        print("\n❌ Error: Camera open नहीं हो सका!")
        print("\nकृपया check करें:")
        print("  1. Camera physically connected है")
        print("  2. Camera permission दी गई है (Windows Settings → Privacy → Camera)")
        print("  3. कोई दूसरा application camera use नहीं कर रहा (Teams, Zoom, etc)")
        print("  4. Camera drivers properly installed हैं")
        print("\n💡 Test करने के लिए:")
        print("  - Windows Camera app खोलें और देखें camera काम कर रहा है")
        print("  - Task Manager में camera using apps check करें")
        input("\nPress Enter to exit...")
        return
    
    print(f"\n📷 Camera initialized successfully!")
    print(f"🎯 Product: {product_name}")
    print("\n" + "="*50)
    print("KEYBOARD CONTROLS:")
    print("  's' - Start capturing (हर 10वें frame को save करेगा)")
    print("  'e' - End capturing (capturing बंद करें)")
    print("  'q' - Quit (program से exit करें)")
    print("="*50 + "\n")
    
    # Capture state variables
    capturing = False
    frame_count = 0
    saved_count = 0
    
    while True:
        ret, frame = cap.read()
        
        if not ret:
            print("❌ Error: Frame read नहीं हो सका!")
            break
        
        # Display frame को copy करें (overlay के लिए)
        display_frame = frame.copy()
        
        # Status overlay add करें
        status_text = "CAPTURING: ON" if capturing else "CAPTURING: OFF"
        status_color = (0, 255, 0) if capturing else (0, 0, 255)  # Green/Red
        
        # Status text background
        cv2.rectangle(display_frame, (10, 10), (300, 60), (0, 0, 0), -1)
        cv2.putText(display_frame, status_text, (20, 45), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, status_color, 2)
        
        # Saved images count display करें
        count_text = f"Saved: {saved_count}"
        cv2.putText(display_frame, count_text, (20, 90),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Frame को show करें
        cv2.imshow(f"Product Capture - {product_name}", display_frame)
        
        # अगर capturing ON है तो frames save करें
        if capturing:
            frame_count += 1
            
            # हर 10वें frame को save करें
            if frame_count % 10 == 0:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
                filename = f"{product_name}_{timestamp}.jpg"
                filepath = os.path.join(save_dir, filename)
                
                cv2.imwrite(filepath, frame)
                saved_count += 1
                print(f"✓ Saved: {filename} (Total: {saved_count})")
        
        # Keyboard input check करें
        key = cv2.waitKey(1) & 0xFF
        
        if key == ord('s'):
            if not capturing:
                capturing = True
                frame_count = 0
                print("\n🟢 Capturing STARTED - हर 10वें frame को save किया जा रहा है...")
        
        elif key == ord('e'):
            if capturing:
                capturing = False
                print(f"\n🔴 Capturing STOPPED - Total {saved_count} images saved")
        
        elif key == ord('q'):
            print(f"\n👋 Exiting... Total {saved_count} images captured")
            break
    
    # Cleanup करें
    cap.release()
    cv2.destroyAllWindows()
    
    print(f"\n{'='*50}")
    print(f"📊 SUMMARY:")
    print(f"  Product: {product_name}")
    print(f"  Images saved: {saved_count}")
    print(f"  Location: {save_dir}")
    print(f"{'='*50}")
    
    if saved_count > 0:
        print(f"\n✅ Next Step: Label these images!")
        print(f"   Run: python training/labeling_ui.py")
        print(f"   Or use Main UI → 'Label Images' button\n")
    else:
        print(f"\n⚠️  No images captured!")
        print(f"   Press 's' to start capturing next time\n")


def main():
    """Main function - command line arguments parse करें और capture शुरू करें"""
    parser = argparse.ArgumentParser(
        description="Product images capture करने के लिए camera tool"
    )
    parser.add_argument(
        '--product', '-p',
        type=str,
        required=True,
        help="Product का नाम (e.g., apple, banana, bottle)"
    )
    
    args = parser.parse_args()
    
    # Product name validate करें
    if not args.product.strip():
        print("❌ Error: Product name empty नहीं हो सकता!")
        return
    
    # Capturing शुरू करें
    capture_images(args.product.strip())


if __name__ == "__main__":
    main()

