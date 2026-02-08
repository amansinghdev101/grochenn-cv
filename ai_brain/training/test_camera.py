"""
Camera Test Script
Quickly check if camera is working

Usage: python training/test_camera.py
"""

import cv2
import sys


def test_camera():
    """Test camera availability and functionality"""
    print("\n" + "="*60)
    print("🎥 CAMERA TEST UTILITY")
    print("="*60 + "\n")
    
    print("Testing camera indices (0, 1, 2)...\n")
    
    working_cameras = []
    
    for idx in range(3):
        print(f"Testing camera index {idx}...", end=" ")
        
        # Try with DirectShow (Windows)
        cap = cv2.VideoCapture(idx, cv2.CAP_DSHOW)
        
        if cap.isOpened():
            # Try to read a frame
            ret, frame = cap.read()
            if ret and frame is not None:
                height, width = frame.shape[:2]
                print(f"✅ Working! Resolution: {width}x{height}")
                working_cameras.append(idx)
            else:
                print(f"⚠️  Opened but cannot read frames")
            cap.release()
        else:
            print(f"❌ Failed to open")
    
    print("\n" + "="*60)
    
    if working_cameras:
        print(f"✅ Found {len(working_cameras)} working camera(s): {working_cameras}")
        print("\n🎉 Camera is ready to use!")
        
        # Test live preview
        print("\nOpening live preview with first working camera...")
        print("Press 'q' to close preview")
        
        cap = cv2.VideoCapture(working_cameras[0], cv2.CAP_DSHOW)
        
        while True:
            ret, frame = cap.read()
            if not ret:
                print("Failed to read frame")
                break
            
            # Add text overlay
            cv2.putText(frame, "Camera Test - Press 'q' to quit", 
                       (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 
                       0.7, (0, 255, 0), 2)
            
            cv2.imshow("Camera Test Preview", frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        cap.release()
        cv2.destroyAllWindows()
        
        print("\n✅ Camera test completed successfully!")
        print("\nAap ab safely capture.py use kar sakte hain:")
        print("  python training/capture.py --product <product_name>")
        
    else:
        print(f"❌ No working cameras found!")
        print("\n🔧 Troubleshooting Steps:")
        print("  1. Check if camera is physically connected")
        print("  2. Check Windows Settings:")
        print("     • Settings → Privacy → Camera")
        print("     • Allow apps to access camera: ON")
        print("     • Allow desktop apps to access camera: ON")
        print("  3. Close other apps using camera:")
        print("     • Teams, Zoom, Skype, etc.")
        print("     • Windows Camera app")
        print("  4. Try Windows Camera app first to verify camera works")
        print("  5. Restart your computer")
        print("  6. Update camera drivers:")
        print("     • Device Manager → Cameras → Update driver")
        
        print("\n💡 Alternative: Use phone camera + USB connection")
        print("   • DroidCam, IP Webcam, or similar apps")
    
    print("\n" + "="*60 + "\n")


if __name__ == "__main__":
    try:
        test_camera()
    except KeyboardInterrupt:
        print("\n\n⚠️  Test interrupted by user")
        cv2.destroyAllWindows()
    except Exception as e:
        print(f"\n❌ Error during test: {e}")
        print(f"Error type: {type(e).__name__}")
        import traceback
        traceback.print_exc()

