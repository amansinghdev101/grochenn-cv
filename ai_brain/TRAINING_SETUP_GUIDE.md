# 🎯 AI Product Training System - Quick Start Guide

Complete YOLOv8-based product detection training pipeline जो camera capture से लेकर trained model तक का पूरा workflow provide करता है।

---

## 📦 What's Included

### Training Scripts (6 files)

1. **`training/capture.py`** - Camera से images capture करें
2. **`training/manual_label.py`** - LabelImg से manual labeling
3. **`training/sam_label.py`** - SAM AI से assisted labeling
4. **`training/labeling_ui.py`** - Labeling mode selector GUI
5. **`training/train.py`** - YOLOv8 model training with auto-split
6. **`training/trainer_ui.py`** - Main controller UI

### Documentation

- **`training/README.md`** - Detailed documentation
- **`training/requirements.txt`** - All dependencies
- **`TRAINING_SETUP_GUIDE.md`** (यह file) - Quick start guide

---

## 🚀 Quick Start (3 Steps)

### Step 1: Install Dependencies

```bash
# सभी required packages install करें
pip install -r training/requirements.txt

# Linux users के लिए Tkinter:
sudo apt-get install python3-tk
```

### Step 2: SAM Model Download (Optional - केवल SAM labeling के लिए)

```bash
# Models folder बनाएं
mkdir -p models

# SAM checkpoint download करें (~2.4GB)
wget https://dl.fbaipublicfiles.com/segment_anything/sam_vit_h_4b8939.pth -P models/
```

### Step 3: Launch Main UI

```bash
python training/trainer_ui.py
```

---

## 🎨 GUI Usage (Recommended)

### Main Trainer UI

```bash
python training/trainer_ui.py
```

**Workflow:**
1. Product name enter करें (e.g., "apple")
2. "Start Capture" click करें → camera से images capture करें
3. "Label Images" click करें → labeling mode select करें
4. "Train Model" click करें → YOLOv8 training शुरू करें

---

## 💻 Command Line Usage (Advanced)

### 1. Capture Images

```bash
python training/capture.py --product apple
```

**Controls:**
- `s` - Start capturing
- `e` - Stop capturing
- `q` - Quit

### 2. Label Images

**Option A: Manual (LabelImg)**
```bash
python training/manual_label.py --product apple
```

**Option B: SAM Assisted**
```bash
python training/sam_label.py --product apple
```

**Controls (SAM):**
- `a` - Accept label
- `r` - Reject
- `n` - Next
- `p` - Previous
- `q` - Quit

### 3. Train Model

```bash
python training/train.py --product apple

# Custom epochs
python training/train.py --product apple --epochs 100
```

---

## 📁 Expected Folder Structure

```
ai_brain/
├── training/
│   ├── capture.py
│   ├── manual_label.py
│   ├── sam_label.py
│   ├── labeling_ui.py
│   ├── train.py
│   ├── trainer_ui.py
│   ├── README.md
│   └── requirements.txt
├── dataset/
│   └── <product_name>/
│       ├── images/
│       │   ├── raw/               # Captured images go here
│       │   ├── train/             # Auto-created by train.py
│       │   └── val/               # Auto-created by train.py
│       └── labels/
│           ├── raw/               # Your labels go here
│           ├── train/             # Auto-created by train.py
│           └── val/               # Auto-created by train.py
└── models/
    ├── <product_name>_v1.pt       # Trained model
    └── sam_vit_h_4b8939.pth       # SAM checkpoint (optional)
```

---

## 🔄 Complete Workflow Diagram

```
1. CAPTURE
   ↓
   camera → images → dataset/<product>/images/raw/

2. LABEL
   ↓
   images/raw/ → manual/SAM labeling → dataset/<product>/labels/raw/

3. TRAIN
   ↓
   train.py → process raw data → train/val split → organize folders
   ↓
   images/train/, images/val/, labels/train/, labels/val/
   ↓
   YOLOv8 training → models/<product>_v1.pt
```

---

## ✅ Verification Checklist

### Before Labeling:
- [ ] Product के images capture किए
- [ ] Images `dataset/<product>/images/` में हैं

### Before Training:
- [ ] Images labeled किए
- [ ] Labels `dataset/<product>/labels/raw/` में हैं
- [ ] कम से कम 20-30 labeled images हैं (50-100 recommended)

### After Training:
- [ ] Model file `models/<product>_v1.pt` बनी
- [ ] Training metrics में reasonable accuracy है
- [ ] Test images पर model test करें

---

## 🎯 Tips for Best Results

### Image Capture
- ✅ अलग-अलग angles से 50-100 images लें
- ✅ विभिन्न lighting conditions में capture करें
- ✅ Different backgrounds use करें
- ❌ Blurry या out-of-focus images avoid करें

### Labeling
- ✅ Bounding boxes tight रखें (object के बिल्कुल around)
- ✅ Consistent labeling strategy follow करें
- ✅ सभी visible objects को label करें
- ❌ Background को include न करें

### Training
- ✅ Default 50 epochs से शुरू करें
- ✅ Training metrics monitor करें
- ✅ GPU use करें अगर available है
- ✅ Validation accuracy check करें

---

## 🐛 Common Issues & Solutions

### "Camera cannot be opened"
```bash
# Windows: Camera app बंद करें
# Check: Settings → Privacy → Camera permissions

# Linux: Permissions check करें
sudo chmod 666 /dev/video0
```

### "LabelImg not found"
```bash
pip uninstall labelImg
pip install pyqt5 lxml
pip install labelImg
```

### "SAM model not found"
```bash
# Download करें
wget https://dl.fbaipublicfiles.com/segment_anything/sam_vit_h_4b8939.pth -P models/

# या manually download करें:
# URL: https://dl.fbaipublicfiles.com/segment_anything/sam_vit_h_4b8939.pth
# Save to: models/sam_vit_h_4b8939.pth
```

### "No labeled images found"
```bash
# Check करें:
ls dataset/<product_name>/labels/raw/*.txt

# Ensure करें कि:
# - Image filename: apple_001.jpg
# - Label filename: apple_001.txt
# (names match करने चाहिए)
```

### Training बहुत slow
```bash
# GPU check करें
python -c "import torch; print('CUDA available:', torch.cuda.is_available())"

# False है तो CPU पर train हो रहा है (slow)
# GPU के लिए CUDA-enabled PyTorch install करें
```

---

## 📊 Example Usage

```bash
# Complete workflow example for 'apple' product

# 1. Capture images
python training/trainer_ui.py
# → Enter "apple"
# → Click "Start Capture"
# → Press 's', capture ~50-100 images, press 'e', then 'q'

# 2. Label images
# → Click "Label Images"
# → Select "SAM Assisted Labeling"
# → Press 'a' for each detected object

# 3. Train model
# → Click "Train Model"
# → Wait for training to complete (~10-30 minutes)

# 4. Use trained model
python
>>> from ultralytics import YOLO
>>> model = YOLO('models/apple_v1.pt')
>>> results = model.predict('test_apple.jpg')
>>> results[0].show()
```

---

## 🔧 System Requirements

### Minimum:
- Python 3.8+
- 4GB RAM
- Webcam/Camera
- 2GB free disk space

### Recommended:
- Python 3.10+
- 8GB+ RAM
- NVIDIA GPU with CUDA (for faster training)
- 10GB+ free disk space

---

## 📚 Additional Resources

- **Detailed Documentation:** `training/README.md`
- **YOLOv8 Docs:** https://docs.ultralytics.com/
- **SAM Documentation:** https://github.com/facebookresearch/segment-anything
- **LabelImg Guide:** https://github.com/heartexlabs/labelImg

---

## 🎓 Next Steps

1. **Capture first dataset** - एक product चुनें और images capture करें
2. **Try both labeling modes** - Manual और SAM दोनों test करें
3. **Train your first model** - कम से कम 30-50 images से शुरू करें
4. **Test and iterate** - Results check करें और improve करें

---

## 💡 Pro Tips

- Start with एक simple product (single color, clear shape)
- SAM labeling तेज़ है लेकिन manual अधिक accurate
- Training के दौरान metrics monitor करें
- Regular intervals पर test करें
- Multiple versions experiment करें (v1, v2, etc.)

---

**Happy Training! 🚀**

अगर कोई questions हैं तो README.md या code comments देखें।

