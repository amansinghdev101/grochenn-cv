# AI Product Trainer - Training Scripts

यह folder AI product detection model train करने के लिए complete pipeline provide करता है।

## 📁 Files Overview

### 1. `capture.py` - Camera Capture Tool
Camera से product images capture करें।

**Usage:**
```bash
python training/capture.py --product apple
```

**Keyboard Controls:**
- `s` - Capturing शुरू करें (हर 10वें frame को save करता है)
- `e` - Capturing बंद करें
- `q` - Program से exit करें

**Output:** `dataset/<product_name>/images/raw/`

---

### 2. `manual_label.py` - Manual Labeling (LabelImg)
LabelImg tool का उपयोग करके images को manually label करें।

**Usage:**
```bash
python training/manual_label.py --product apple
```

**Requirements:**
```bash
pip install labelImg
```

**Input:** `dataset/<product_name>/images/raw/`  
**Output:** `dataset/<product_name>/labels/raw/`

---

### 3. `sam_label.py` - SAM Assisted Labeling
Meta's Segment Anything Model से automatic labeling।

**Usage:**
```bash
python training/sam_label.py --product apple
```

**Requirements:**
```bash
pip install segment-anything torch torchvision
```

**SAM Model Download:**
```bash
wget https://dl.fbaipublicfiles.com/segment_anything/sam_vit_h_4b8939.pth -P models/
```

**Keyboard Controls:**
- `a` - Accept label (save करें)
- `r` - Reject image (skip करें)
- `n` - Next image
- `p` - Previous image
- `q` - Quit

**Input:** `dataset/<product_name>/images/raw/`  
**Output:** `dataset/<product_name>/labels/raw/`

---

### 4. `labeling_ui.py` - Labeling Mode Selector
Manual या SAM labeling mode select करने के लिए GUI।

**Usage:**
```bash
python training/labeling_ui.py
```

GUI से:
1. Product name enter करें
2. Labeling mode select करें (Manual या SAM)
3. "Start Labeling" button click करें

---

### 5. `train.py` - YOLOv8 Model Training
Dataset को automatically organize करके YOLOv8 model train करें।

**Usage:**
```bash
python training/train.py --product apple
python training/train.py --product apple --epochs 100  # Custom epochs
```

**What it does:**
1. Labeled images को identify करता है
2. 80-20 train/val split करता है
3. `data.yaml` generate करता है
4. YOLOv8 model train करता है
5. Best model को `models/<product_name>_v1.pt` में save करता है

**Requirements:**
```bash
pip install ultralytics
```

---

### 6. `trainer_ui.py` - Main Controller UI
सभी operations को control करने के लिए central GUI।

**Usage:**
```bash
python training/trainer_ui.py
```

**Features:**
- 📷 Start/Stop Capture
- 🏷️ Label Images (labeling_ui.py open करता है)
- 🎯 Train Model
- Real-time status updates

---

## 🚀 Complete Workflow

### Step 1: Capture Images
```bash
python training/capture.py --product apple
```
या GUI से: `trainer_ui.py` → "Start Capture"

### Step 2: Label Images
Option A - Manual:
```bash
python training/manual_label.py --product apple
```

Option B - SAM Assisted:
```bash
python training/sam_label.py --product apple
```

Option C - GUI:
```bash
python training/labeling_ui.py
```
या `trainer_ui.py` → "Label Images"

### Step 3: Train Model
```bash
python training/train.py --product apple
```
या GUI से: `trainer_ui.py` → "Train Model"

---

## 📦 Installation

### Required Dependencies
```bash
# Basic requirements
pip install opencv-python
pip install ultralytics
pip install PyYAML

# For Manual Labeling
pip install labelImg

# For SAM Assisted Labeling
pip install segment-anything
pip install torch torchvision

# Tkinter (usually pre-installed with Python)
# Windows/Mac: Already included
# Linux: sudo apt-get install python3-tk
```

### SAM Model Download
```bash
# Create models directory
mkdir -p models

# Download SAM checkpoint (~2.4GB)
wget https://dl.fbaipublicfiles.com/segment_anything/sam_vit_h_4b8939.pth -P models/

# या manually download करें और models/ folder में रखें
```

---

## 📂 Dataset Structure

```
dataset/
└── <product_name>/
    ├── images/
    │   ├── raw/               # Raw captured images
    │   │   └── *.jpg
    │   ├── train/             # Training images (auto-created by train.py)
    │   └── val/               # Validation images (auto-created by train.py)
    └── labels/
        ├── raw/               # Raw labels from labeling tools
        │   └── *.txt          # YOLO format labels
        ├── train/             # Training labels (auto-created by train.py)
        └── val/               # Validation labels (auto-created by train.py)
```

---

## 🎯 YOLO Label Format

प्रत्येक image के लिए एक `.txt` file होती है:

**Format:**
```
<class_id> <x_center> <y_center> <width> <height>
```

**Example:** (apple.txt)
```
0 0.456789 0.523456 0.234567 0.345678
```

- सभी values normalized हैं [0-1]
- Single product के लिए class_id = 0

---

## 🔧 Troubleshooting

### Camera नहीं खुल रहा
```bash
# Check अगर camera दूसरी application में use हो रहा है
# Windows: Camera app, Teams, Zoom etc बंद करें
# Linux: Check permissions और /dev/video0 access
```

### LabelImg नहीं चल रहा
```bash
pip uninstall labelImg
pip install pyqt5 lxml
pip install labelImg
```

### SAM model error
```bash
# Check करें कि model downloaded है
ls -lh models/sam_vit_h_4b8939.pth

# Re-download अगर corrupted है
rm models/sam_vit_h_4b8939.pth
wget https://dl.fbaipublicfiles.com/segment_anything/sam_vit_h_4b8939.pth -P models/
```

### Training बहुत slow है
```bash
# GPU check करें
python -c "import torch; print(torch.cuda.is_available())"

# अगर False है तो:
# - NVIDIA GPU install करें
# - CUDA toolkit install करें
# - PyTorch with CUDA install करें
```

---

## 📊 Training Tips

1. **Image Count:** कम से कम 50-100 images per product recommend किए जाते हैं
2. **Variety:** अलग-अलग angles, lighting, backgrounds से images लें
3. **Quality:** Clear, focused images बेहतर results देती हैं
4. **Labeling:** Accurate bounding boxes critical हैं
5. **Epochs:** Default 50 epochs usually sufficient हैं, adjust करें based on results

---

## 🎓 Model Usage

Training के बाद model use करें:

```python
from ultralytics import YOLO

# Model load करें
model = YOLO('models/apple_v1.pt')

# Prediction run करें
results = model.predict('test_image.jpg')

# Results display करें
results[0].show()

# Bounding boxes access करें
for box in results[0].boxes:
    print(f"Class: {box.cls}, Confidence: {box.conf}")
```

---

## 📝 Notes

- सभी scripts में Hindi comments हैं
- Scripts independently run हो सकती हैं या GUI से
- Auto-folder creation सभी scripts में built-in है
- Training automatically train/val split करता है
- Best model automatically save होता है

---

## 🤝 Support

अगर कोई issue हो तो:
1. Check करें कि सभी dependencies installed हैं
2. Dataset structure सही है
3. Script paths correct हैं
4. Error messages को carefully read करें

---

**Happy Training! 🚀**

