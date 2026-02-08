# GROCHENN - Quick Installation Guide

## 🚀 Automatic Installation (Recommended)

This will install all dependencies AND automatically download the required YOLO model.

### Step 1: Clone the Repository
```bash
git clone https://github.com/amansinghdev101/grochenn-cv.git
cd grochenn-cv
```

### Step 2: Install with Auto-Setup
```bash
pip install -r requirements.txt
python setup_models.py
```

The `setup_models.py` script will:
- ✅ Automatically download YOLOv8s model (22MB)
- ✅ Show download progress
- ✅ Optionally download SAM2 for auto-labeling (2.4GB)
- ✅ Set up the models directory

### Step 3: Run the Application
```bash
python main.py
```

---

## 📦 What Gets Downloaded Automatically

### Required (Auto-downloaded)
- **YOLOv8s** (22MB) - Recommended for training
  - Downloaded automatically by `setup_models.py`
  - Can also be auto-downloaded by Ultralytics library

### Optional (User choice)
- **SAM2 ViT-H** (2.4GB) - For automatic labeling
  - You'll be asked if you want to download this
  - Can skip and use manual labeling instead

---

## 🎯 Installation Options

### Option 1: Automatic (Recommended)
```bash
# Install dependencies
pip install -r requirements.txt

# Run model setup (interactive)
python setup_models.py
```

**Interactive Menu:**
```
1. Download required models only (YOLOv8s - 22MB)
2. Download all models including SAM2 (2.4GB)
3. Use Ultralytics auto-download (YOLO only)
4. Skip (download manually later)
```

### Option 2: Using Ultralytics Auto-Download
```bash
# Install dependencies
pip install -r requirements.txt

# YOLO will auto-download when first used
python main.py
```

The Ultralytics library automatically downloads YOLO models to cache when needed.

### Option 3: Manual Download
```bash
# Download YOLOv8s manually
wget https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8s.pt -P models/

# Or using curl
curl -L https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8s.pt -o models/yolov8s.pt
```

---

## 🔧 For Developers

### Using setup.py (Alternative)
```bash
# Install in development mode with auto-setup
pip install -e .
```

This will:
1. Install all dependencies
2. Run `setup_models.py` automatically
3. Set up the package in development mode

---

## 📋 Complete Setup Example

```bash
# 1. Clone repository
git clone https://github.com/amansinghdev101/grochenn-cv.git
cd grochenn-cv

# 2. Create virtual environment (optional but recommended)
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Download models automatically
python setup_models.py
# Choose option 1 for quick setup (downloads YOLOv8s only)

# 5. Run the application
python main.py
```

---

## ✅ Verification

After installation, verify everything is set up:

```bash
# Check if models are downloaded
ls models/
# Should show: yolov8s.pt (and optionally sam_vit_h_4b8939.pth)

# Verify installation
python verify_installation.py
```

---

## 🎉 That's It!

The YOLO model will be automatically available when you:
- Run `python setup_models.py` (recommended)
- Or let Ultralytics auto-download on first use
- Or download manually using the URLs in `models/README.md`

No need to manually download models unless you want to!

---

## 💡 Tips

1. **First-time users**: Use `python setup_models.py` and choose option 1
2. **Want auto-labeling**: Choose option 2 to download SAM2 (2.4GB)
3. **Limited bandwidth**: Skip SAM2, use manual labeling tools
4. **Already have models**: Script will detect and skip existing models

---

## 🐛 Troubleshooting

### Download fails?
```bash
# Try using Ultralytics auto-download instead
python -c "from ultralytics import YOLO; YOLO('yolov8s.pt')"
```

### Can't run setup_models.py?
```bash
# Install tqdm first
pip install tqdm

# Then run setup
python setup_models.py
```

### Want to re-download?
```bash
# Delete existing model and re-run
rm models/yolov8s.pt
python setup_models.py
```
