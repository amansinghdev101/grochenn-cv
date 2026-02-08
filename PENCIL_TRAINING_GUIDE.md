# 🖊️ Pencil Training Guide - Complete Workflow

## 🎯 Goal
Train the AI model to uniquely identify YOUR specific pencil and differentiate it from other objects.

---

## 📋 Pre-Training Checklist

### ✅ System Requirements
- [ ] Python 3.8+ installed
- [ ] All dependencies installed (`pip install -r requirements.txt`)
- [ ] Camera working and accessible
- [ ] GPU available (optional, but recommended)
- [ ] At least 2GB free disk space

### ✅ Hardware Setup (If using rotating disk)
- [ ] Arduino connected to PC
- [ ] Rotating disk motor working
- [ ] COM port configured in `config.yaml` (default: COM3)
- [ ] Good lighting setup (bright, even lighting)

### ✅ Configuration Check
Run verification script:
```bash
python verify_installation.py
```

---

## 🚀 Step-by-Step Training Process

### **Method 1: GUI Training (Recommended)**

#### Step 1: Launch Application
```bash
cd C:\Users\amant\Desktop\GROCHENN
python main.py
```

#### Step 2: Navigate to "Train New Product" Tab
Look for the training tab in the application window.

#### Step 3: Fill Product Information
```
Product Name:  My Pencil
Category:      Stationery
✓ Use Rotating Disk (if available)
□ Manual Capture (for manual mode)
```

#### Step 4: Start Training
1. Click **"Start Training"** button
2. Place pencil on rotating disk (or in front of camera)
3. System will automatically:
   - 📸 Capture 30-36 images (different angles)
   - 🎨 Segment images using SAM2
   - 📦 Create bounding box labels
   - 🧠 Train YOLOv8 model (incremental learning)
   - 💾 Register product with unique SKU

#### Step 5: Monitor Progress
Watch the progress bar and log messages:
```
[STEP 1] Initializing components... ✓
[STEP 2] Capturing product images... ✓
[STEP 3] Auto-labeling images... ✓
[STEP 4] Preparing dataset... ✓
[STEP 5] Creating dataset configuration... ✓
[STEP 6] Training model... ✓ (this takes 5-15 minutes)
[STEP 7] Registering product... ✓
```

#### Step 6: Test Detection
1. Go to **"Detection"** tab
2. Click **"Start Detection"**
3. Show your pencil to camera
4. Should detect as: **"My Pencil 0.95"** (with confidence score)

---

### **Method 2: Manual Training (Advanced)**

If GUI fails or you need more control:

#### Step 1: Capture Images Manually
```bash
python ai_brain/training/capture.py --product "My Pencil" --count 30
```

#### Step 2: Label Images with SAM2
```bash
python ai_brain/training/sam_label.py --product "My Pencil"
```

#### Step 3: Train Model
```bash
python ai_brain/training/train.py --product "My Pencil" --epochs 100
```

---

## 🔧 Troubleshooting Common Errors

### ❌ Error: "Camera not found"
**Solution:**
```python
# Check camera index in config.yaml
camera:
  source: 0  # Try 0, 1, or 2
```

### ❌ Error: "SAM2 checkpoint not found"
**Solution:**
Download SAM checkpoint:
```bash
# SAM 1.0 (Recommended if SAM2 unavailable)
# Download from: https://dl.fbaipublicfiles.com/segment_anything/sam_vit_h_4b8939.pth
# Place in: C:\Users\amant\Desktop\GROCHENN\models\sam2_checkpoint.pth
```

### ❌ Error: "Insufficient training images"
**Solution:**
- Need at least 24 images (80% of 30 minimum)
- Recapture with: `use_rotation=True` for more images
- Or manually capture more images

### ❌ Error: "CUDA out of memory"
**Solution:**
```yaml
# In config.yaml, reduce batch size:
training:
  batch_size: 8  # Reduce from 16
```

### ❌ Error: "Port COM3 not found"
**Solution:**
```python
# Check Arduino port in Device Manager
# Update config.yaml:
rotating_disk:
  port: "COM3"  # Change to correct port (COM4, COM5, etc.)
```

### ❌ Error: "Class ID conflict"
**Status:** ✅ FIXED in latest code
Custom products now start from class_id=80 (after COCO classes 0-79)

---

## 🎓 What Makes Pencil Detection "Unique"?

### How the System Differentiates Your Pencil:

1. **Visual Features Learned:**
   - Shape and size of YOUR pencil
   - Color pattern (yellow, black stripes, etc.)
   - Brand markings (if visible)
   - Texture and surface details
   - Eraser color/style (if present)

2. **Training Data Quality:**
   - Multiple angles (360° rotation)
   - Different lighting conditions
   - Various backgrounds
   - Different distances

3. **What It Can Distinguish:**
   ✅ Your pencil vs other pencils (different brands/colors)
   ✅ Your pencil vs pen
   ✅ Your pencil vs other stationery
   ✅ Your pencil vs generic "COCO" objects

4. **Limitations:**
   ⚠️ If you have 2 identical pencils → will detect both as same SKU
   ⚠️ If pencil gets significantly damaged → might not recognize
   ⚠️ Extreme lighting changes → might reduce confidence

---

## 📊 Expected Results

### Training Metrics:
```
Training Time: 5-15 minutes (depends on GPU/CPU)
Images Used: 30-36 images
Train Split: 24-29 images (80%)
Val Split: 6-7 images (20%)
Epochs: 100 (with early stopping)
Final mAP50: > 0.85 (good), > 0.95 (excellent)
```

### Detection Performance:
```
Confidence Score: > 0.70 (acceptable)
                  > 0.85 (good)
                  > 0.95 (excellent)
FPS: 20-30 FPS (GPU), 5-10 FPS (CPU)
Detection Range: 0.5m - 3m from camera
```

---

## 🗂️ Product Registry Entry

After training, your pencil will be registered as:

```json
{
  "sku": "PROD_Stationery_MyPencil_001",
  "name": "My Pencil",
  "category": "Stationery",
  "class_id": 80,
  "date_added": "2025-12-18T15:00:00",
  "training_images": 30,
  "model_confidence_avg": 0.92,
  "detection_count": 0,
  "last_detected": null
}
```

---

## 📈 Testing Your Trained Model

### Test Scenarios:

1. **Basic Detection:**
   - Show pencil straight to camera → Should detect ✓
   - Rotate pencil → Should maintain detection ✓

2. **Differentiation Test:**
   - Show pencil → Detects "My Pencil" ✓
   - Show pen → Detects "COCO: pen" or nothing ✓
   - Show different pencil → May detect as "My Pencil" (if similar) or not detect

3. **Distance Test:**
   - Close (30cm) → Should detect ✓
   - Medium (1m) → Should detect ✓
   - Far (2-3m) → May detect (depends on camera resolution)

4. **Lighting Test:**
   - Good lighting → High confidence (>0.90) ✓
   - Low lighting → Lower confidence (0.70-0.85) ⚠️
   - Backlit → Might fail ❌

---

## 🔄 Retraining / Improving Detection

### When to Retrain:

1. **Low confidence (<0.70)** - Need more training data
2. **False positives** - Other objects detected as pencil
3. **Missed detections** - Pencil not detected at all
4. **New variations** - Pencil worn out, different lighting

### How to Retrain:

1. Go to "Train New Product" tab
2. Enter same product name: "My Pencil"
3. System will ask: **"Product already exists. Retrain? (y/n)"**
4. Type 'y' and press Enter
5. System will retrain with **additional data** (incremental learning)

---

## 📝 Data Logging

Every detection is logged to:

```
logs/detections_2025-12-18.json
```

Example log entry:
```json
{
  "timestamp": "2025-12-18T15:30:45.123456",
  "sku": "PROD_Stationery_MyPencil_001",
  "product_name": "My Pencil",
  "confidence": 0.94,
  "bounding_box": {
    "x": 245,
    "y": 180,
    "w": 320,
    "h": 85
  }
}
```

You can export this data as:
- JSON (raw data)
- CSV (Excel-compatible)
- Excel (.xlsx with formatting)

---

## 🎉 Success Criteria

Your training is successful when:

✅ Training completes without errors
✅ Model detects pencil with confidence > 0.80
✅ Detection is consistent across different angles
✅ Pencil is differentiated from other objects
✅ Detection logs are being created
✅ FPS is acceptable (>10 FPS)

---

## 🆘 Need Help?

### Check Logs:
```bash
# Terminal output for errors
# Log files in: logs/

# Detection logs
cat logs/detections_2025-12-18.json

# Debug logs (if enabled)
cat .cursor/debug.log
```

### Common Issues Document:
See `TESTING_GUIDE.md` for comprehensive troubleshooting.

### Re-verify Installation:
```bash
python verify_installation.py
```

---

## 🚀 Next Steps After Pencil Training

1. **Train More Products:**
   - Eraser
   - Notebook
   - Scissors
   - Different pencil brands

2. **Build Product Database:**
   - Each product gets unique SKU
   - Track detection statistics
   - Monitor inventory

3. **Export & Analyze Data:**
   - Use Analytics tab
   - Export detection logs
   - Generate reports

---

**Happy Training! 🎉**


