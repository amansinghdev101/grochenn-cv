#!/usr/bin/env python3
"""
GROCHENN - Model Setup Script
Automatically downloads required AI models after installation
"""

import os
import sys
from pathlib import Path
import urllib.request
from tqdm import tqdm

# Model download URLs
MODELS = {
    'yolov8s.pt': {
        'url': 'https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8s.pt',
        'size': '22 MB',
        'required': True,
        'description': 'YOLOv8 Small - Recommended for training'
    },
    'yolov8n.pt': {
        'url': 'https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8n.pt',
        'size': '6 MB',
        'required': False,
        'description': 'YOLOv8 Nano - Fastest, lower accuracy'
    },
    'sam_vit_h_4b8939.pth': {
        'url': 'https://dl.fbaipublicfiles.com/segment_anything/sam_vit_h_4b8939.pth',
        'size': '2.4 GB',
        'required': False,
        'description': 'SAM2 ViT-H - Auto-labeling (optional, large file)'
    }
}


class DownloadProgressBar(tqdm):
    """Progress bar for downloads"""
    def update_to(self, b=1, bsize=1, tsize=None):
        if tsize is not None:
            self.total = tsize
        self.update(b * bsize - self.n)


def download_file(url, output_path):
    """Download file with progress bar"""
    with DownloadProgressBar(unit='B', unit_scale=True, miniters=1, desc=output_path.name) as t:
        urllib.request.urlretrieve(url, filename=output_path, reporthook=t.update_to)


def download_models(skip_optional=True):
    """Download required AI models"""
    
    # Create models directory
    models_dir = Path(__file__).parent / 'models'
    models_dir.mkdir(exist_ok=True)
    
    print("=" * 60)
    print("🚀 GROCHENN - Model Setup")
    print("=" * 60)
    print()
    
    # Check which models to download
    to_download = []
    for model_name, info in MODELS.items():
        model_path = models_dir / model_name
        
        if model_path.exists():
            print(f"✓ {model_name} already exists ({info['size']})")
        else:
            if info['required'] or not skip_optional:
                to_download.append((model_name, info))
                print(f"⬇ {model_name} - {info['description']} ({info['size']})")
            else:
                print(f"⊘ {model_name} - Skipped (optional, {info['size']})")
    
    if not to_download:
        print("\n✅ All required models are already downloaded!")
        return True
    
    print(f"\n📦 Will download {len(to_download)} model(s)")
    
    # Ask for confirmation if SAM2 is included
    sam_included = any(name == 'sam_vit_h_4b8939.pth' for name, _ in to_download)
    if sam_included:
        print("\n⚠️  WARNING: SAM2 model is 2.4GB and will take time to download.")
        response = input("Continue? (y/n): ").lower()
        if response != 'y':
            print("Skipping SAM2 download. You can download it later if needed.")
            to_download = [(n, i) for n, i in to_download if n != 'sam_vit_h_4b8939.pth']
    
    # Download models
    print()
    for model_name, info in to_download:
        model_path = models_dir / model_name
        print(f"\n📥 Downloading {model_name}...")
        
        try:
            download_file(info['url'], model_path)
            print(f"✓ Downloaded {model_name}")
        except Exception as e:
            print(f"❌ Failed to download {model_name}: {e}")
            print(f"   You can manually download from: {info['url']}")
            return False
    
    print("\n" + "=" * 60)
    print("✅ Model setup complete!")
    print("=" * 60)
    return True


def download_using_ultralytics():
    """Alternative: Download YOLO models using Ultralytics library"""
    try:
        from ultralytics import YOLO
        
        print("=" * 60)
        print("🚀 Downloading YOLO models using Ultralytics...")
        print("=" * 60)
        print()
        
        models_dir = Path(__file__).parent / 'models'
        models_dir.mkdir(exist_ok=True)
        
        # Download YOLOv8s (recommended)
        print("📥 Downloading YOLOv8s (recommended)...")
        model = YOLO('yolov8s.pt')
        
        # Move to models directory
        import shutil
        cache_path = Path.home() / '.cache' / 'ultralytics' / 'yolov8s.pt'
        if cache_path.exists():
            shutil.copy(cache_path, models_dir / 'yolov8s.pt')
            print(f"✓ Copied to {models_dir / 'yolov8s.pt'}")
        
        print("\n✅ YOLO model downloaded successfully!")
        return True
        
    except ImportError:
        print("❌ Ultralytics not installed. Using direct download instead.")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def main():
    """Main setup function"""
    print("\n" + "=" * 60)
    print("GROCHENN - Automatic Model Setup")
    print("=" * 60)
    print()
    print("This script will download the required AI models.")
    print()
    print("Options:")
    print("1. Download required models only (YOLOv8s - 22MB)")
    print("2. Download all models including SAM2 (2.4GB)")
    print("3. Use Ultralytics auto-download (YOLO only)")
    print("4. Skip (download manually later)")
    print()
    
    choice = input("Choose option (1-4): ").strip()
    
    if choice == '1':
        download_models(skip_optional=True)
    elif choice == '2':
        download_models(skip_optional=False)
    elif choice == '3':
        if not download_using_ultralytics():
            print("\nFalling back to direct download...")
            download_models(skip_optional=True)
    elif choice == '4':
        print("\n⊘ Skipped. You can run this script later:")
        print("   python setup_models.py")
    else:
        print("Invalid choice. Exiting.")
        return
    
    print("\n💡 Next steps:")
    print("   1. Run: python main.py")
    print("   2. Start training products!")
    print()


if __name__ == '__main__':
    main()
