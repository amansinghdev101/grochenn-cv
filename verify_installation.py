#!/usr/bin/env python3
"""
GROCHENN Installation Verification Script
Checks all dependencies and system components
"""

import sys
import os
from pathlib import Path

def print_header(text):
    """Print section header"""
    print(f"\n{'='*60}")
    print(f"  {text}")
    print(f"{'='*60}\n")

def check_python_version():
    """Check Python version"""
    print("Checking Python version...")
    version = sys.version_info
    
    if version.major >= 3 and version.minor >= 8:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} (OK)")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor}.{version.micro} (Need 3.8+)")
        return False

def check_dependencies():
    """Check required Python packages"""
    print("\nChecking dependencies...")
    
    required = {
        'cv2': 'opencv-python',
        'PyQt6': 'PyQt6',
        'ultralytics': 'ultralytics',
        'torch': 'torch',
        'yaml': 'PyYAML',
        'serial': 'pyserial',
        'pandas': 'pandas',
        'numpy': 'numpy',
        'PIL': 'Pillow'
    }
    
    missing = []
    
    for module, package in required.items():
        try:
            __import__(module)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} (NOT INSTALLED)")
            missing.append(package)
    
    return len(missing) == 0, missing

def check_project_structure():
    """Check project directories and files"""
    print("\nChecking project structure...")
    
    required_paths = [
        'config.yaml',
        'requirements.txt',
        'main.py',
        'ai_brain/core',
        'ai_brain/training',
        'ai_brain/ui',
        'ai_brain/hardware',
        'ai_brain/utils',
        'data',
        'logs',
        'models'
    ]
    
    all_ok = True
    
    for path in required_paths:
        path_obj = Path(path)
        if path_obj.exists():
            print(f"✅ {path}")
        else:
            print(f"❌ {path} (MISSING)")
            all_ok = False
    
    return all_ok

def check_gpu():
    """Check GPU availability"""
    print("\nChecking GPU...")
    
    try:
        import torch
        
        if torch.cuda.is_available():
            gpu_name = torch.cuda.get_device_name(0)
            print(f"✅ GPU Available: {gpu_name}")
            print(f"   CUDA Version: {torch.version.cuda}")
            return True
        else:
            print("⚠️  No GPU detected (CPU mode will be used)")
            return False
    except Exception as e:
        print(f"❌ Error checking GPU: {e}")
        return False

def check_camera():
    """Check camera access"""
    print("\nChecking camera...")
    
    try:
        import cv2
        
        for i in range(3):
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                print(f"✅ Camera found at index {i}")
                cap.release()
                return True
            cap.release()
        
        print("⚠️  No camera detected")
        print("   If you have a camera, check:")
        print("   1. Camera permissions")
        print("   2. Other apps using camera")
        print("   3. Camera drivers")
        return False
        
    except Exception as e:
        print(f"❌ Error checking camera: {e}")
        return False

def check_configuration():
    """Check configuration file"""
    print("\nChecking configuration...")
    
    try:
        import yaml
        
        with open('config.yaml', 'r') as f:
            config = yaml.safe_load(f)
        
        print("✅ config.yaml loaded successfully")
        print(f"   App: {config.get('app', {}).get('name', 'N/A')}")
        print(f"   Camera source: {config.get('camera', {}).get('source', 'N/A')}")
        print(f"   Detection device: {config.get('detection', {}).get('device', 'N/A')}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error loading config: {e}")
        return False

def main():
    """Main verification function"""
    print_header("GROCHENN Installation Verification")
    
    results = {
        'Python Version': check_python_version(),
        'Dependencies': check_dependencies()[0],
        'Project Structure': check_project_structure(),
        'GPU': check_gpu(),
        'Camera': check_camera(),
        'Configuration': check_configuration()
    }
    
    # Summary
    print_header("Verification Summary")
    
    for check, passed in results.items():
        status = "✅ PASS" if passed else "⚠️  FAIL/WARNING"
        print(f"{check:20s}: {status}")
    
    # Overall status
    critical_checks = ['Python Version', 'Dependencies', 'Project Structure', 'Configuration']
    critical_passed = all(results[check] for check in critical_checks)
    
    print(f"\n{'='*60}")
    
    if critical_passed:
        print("✅ System is ready to use!")
        print("\nNext steps:")
        print("  1. Run: python main.py")
        print("  2. Go to 'Train New Product' tab")
        print("  3. Train your first product (e.g., Chings Noodles)")
        print("  4. Start detecting!")
        print(f"\n📖 See QUICK_START.md for detailed instructions")
    else:
        print("❌ Critical components missing!")
        print("\nRequired fixes:")
        
        if not results['Dependencies']:
            _, missing = check_dependencies()
            print(f"  Install missing packages:")
            print(f"    pip install {' '.join(missing)}")
        
        if not results['Project Structure']:
            print(f"  Check project directory structure")
        
        if not results['Configuration']:
            print(f"  Fix or recreate config.yaml")
    
    print(f"{'='*60}\n")
    
    return critical_passed

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nVerification interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
