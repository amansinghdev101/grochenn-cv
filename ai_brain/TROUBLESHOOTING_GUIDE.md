# 🔧 Troubleshooting Guide - Common Issues & Solutions

## 🎥 Problem 1: Camera Not Opening

### Symptoms:
- Capture window turant band ho jata hai
- Camera window nahi dikhta
- "Camera cannot be opened" error

### Solutions:

#### Step 1: Test Your Camera
```bash
python training/test_camera.py
```
Ye script automatically:
- ✅ Available cameras ko detect karega
- ✅ Camera index find karega
- ✅ Live preview dikhayega
- ✅ Resolution check karega

#### Step 2: Close Other Apps
Camera ko ek time pe sirf ek app use kar sakti hai.

**Close these apps:**
- ❌ Microsoft Teams
- ❌ Zoom
- ❌ Skype
- ❌ Discord (video calls)
- ❌ Windows Camera app
- ❌ OBS Studio
- ❌ Any video recording software

**How to check:**
1. Open **Task Manager** (Ctrl + Shift + Esc)
2. Look for apps using camera
3. End those tasks

#### Step 3: Check Windows Permissions

**Windows 10/11:**
1. Open **Settings** (Win + I)
2. Go to **Privacy & Security**
3. Click **Camera**
4. Enable:
   - ✅ "Camera access" = ON
   - ✅ "Let apps access your camera" = ON
   - ✅ "Let desktop apps access your camera" = ON

#### Step 4: Test with Windows Camera App

1. Open **Camera** app from Start menu
2. If ye bhi kaam nahi kar raha, to camera hardware issue hai

#### Step 5: Check Device Manager

1. Open **Device Manager** (Win + X → Device Manager)
2. Expand **Cameras** or **Imaging devices**
3. Right-click on your camera
4. Select **Enable device** (if disabled)
5. Try **Update driver**

#### Step 6: Restart Your Computer

Simple but effective! Restart karne se camera drivers reset ho jate hain.

---

## 🏷️ Problem 2: "Nothing to Label" / No Images Found

### Symptoms:
- "Label Images" button click karne par error aata hai
- "No images found in folder"
- "Images folder empty"

### Root Cause:
Images abhi capture nahi hui hain ya wrong folder mein save hui hain.

### Solutions:

#### Step 1: Check if Images Were Actually Captured

```bash
# Check folder
dir dataset\<product_name>\images\raw

# Example:
dir dataset\samsung_charger\images\raw
```

Expected output:
```
samsung_charger_20240101_120000.jpg
samsung_charger_20240101_120001.jpg
...
```

#### Step 2: If No Images Found - Capture Again

**Using GUI:**
1. Open **Main UI**: `python training/trainer_ui.py`
2. Enter product name: `samsung_charger`
3. Click **"Start Capture"**
4. Wait for camera window to open
5. Camera window mein:
   - Press **'s'** to START capturing (screen pe "CAPTURING: ON" dikhega)
   - Move product around, different angles
   - Dekho screen pe "Saved: X" count badh raha hai
   - Press **'e'** to END capturing
   - Press **'q'** to QUIT

**Using Command Line:**
```bash
python training/capture.py --product samsung_charger
```

#### Step 3: Verify Images Were Saved

After capture:
```bash
# Check again
dir dataset\samsung_charger\images\raw

# Count images
dir dataset\samsung_charger\images\raw | find /c ".jpg"
```

Should show at least 30-50 images.

#### Step 4: Common Mistakes

**❌ Wrong:** Capturing ke baad immediately 'q' press kiya without pressing 's'
- **Solution:** 's' press karna ZAROORI hai capturing start karne ke liye

**❌ Wrong:** Camera window nahi khuli lekin capture button click kiya
- **Solution:** Pehle camera issue fix karein (see Problem 1)

**❌ Wrong:** Different product name use kiya capture aur labeling mein
- **Solution:** Same exact product name use karein dono jagah

---

## 🎯 Problem 3: Training Fails - "No labeled images found"

### Symptoms:
- "Train Model" button click karne par error
- "No label files found"

### Root Cause:
Images to hain but labels (annotations) nahi hain.

### Solutions:

#### Step 1: Check if Labels Exist

```bash
dir dataset\<product_name>\labels\raw

# Example:
dir dataset\samsung_charger\labels\raw
```

Expected: `.txt` files matching image names

#### Step 2: If No Labels - Do Labeling First

**Option A: Manual Labeling (More Accurate)**
```bash
python training/labeling_ui.py
# Select "Manual Labeling"
# LabelImg will open
```

**Option B: SAM Assisted (Faster)**
```bash
python training/labeling_ui.py
# Select "SAM Assisted Labeling"
# AI will detect objects automatically
```

#### Step 3: Verify Labeling Was Done

```bash
# Check labels
dir dataset\samsung_charger\labels\raw

# Count labels
dir dataset\samsung_charger\labels\raw | find /c ".txt"
```

Labels count should match images count (or be close).

---

## 🐌 Problem 4: Training Very Slow

### Symptoms:
- Training taking 1+ hour
- Very slow epoch progress

### Cause:
Training on CPU instead of GPU.

### Solutions:

#### Check if GPU is Available
```python
python -c "import torch; print('CUDA available:', torch.cuda.is_available())"
```

**If False:**
- Training will use CPU (much slower)
- Consider using Google Colab (free GPU)
- Or wait patiently (30-60 mins on CPU)

**If True:**
- GPU hai but use nahi ho raha
- Reinstall PyTorch with CUDA support

---

## 📦 Problem 5: Import Errors / Module Not Found

### Symptoms:
```
ModuleNotFoundError: No module named 'cv2'
ModuleNotFoundError: No module named 'ultralytics'
```

### Solution:

```bash
# Install all dependencies
pip install -r training/requirements.txt

# Or individually:
pip install opencv-python
pip install ultralytics
pip install labelImg
pip install segment-anything torch torchvision
```

---

## 🖥️ Problem 6: Tkinter Not Working

### Symptoms:
```
ModuleNotFoundError: No module named 'tkinter'
```

### Solution:

**Windows:** Tkinter should be pre-installed
```bash
# Reinstall Python with Tkinter option checked
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get install python3-tk
```

**macOS:**
```bash
brew install python-tk
```

---

## 🔍 Debug Mode - Detailed Output

Agar aapko detailed error messages chahiye:

### Capture with Debug
```bash
python training/capture.py --product test_product 2>&1 | tee capture_log.txt
```

### Training with Debug
```bash
python training/train.py --product test_product 2>&1 | tee train_log.txt
```

---

## 📞 Still Having Issues?

### Collect This Information:

1. **Python Version:**
```bash
python --version
```

2. **OpenCV Version:**
```bash
python -c "import cv2; print(cv2.__version__)"
```

3. **Camera Test Result:**
```bash
python training/test_camera.py > camera_test.txt
```

4. **Folder Structure:**
```bash
tree dataset /F > structure.txt
```

5. **Error Messages:**
- Screenshot ya copy-paste karo exact error message

---

## 💡 Pro Tips

1. **Always test camera first:**
   ```bash
   python training/test_camera.py
   ```

2. **Use meaningful product names:**
   - ✅ `samsung_black_charger`
   - ✅ `iphone_13_case`
   - ❌ `test`, `abc`, `product1`

3. **Check folders after each step:**
   - After capture → check `images/raw/`
   - After labeling → check `labels/raw/`
   - After training → check `models/`

4. **Start small:**
   - First try with 10-20 images
   - If working, then capture 50-100

5. **Keep backups:**
   - Raw images bohot important hain
   - Backup folder banao agar zarurat ho

---

## 🎯 Quick Checklist

Before starting training pipeline, verify:

- [ ] Python installed (3.8+)
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Camera working (`python training/test_camera.py`)
- [ ] Windows camera permissions enabled
- [ ] Other camera apps closed
- [ ] Product name decided (meaningful)
- [ ] At least 30-50 images target

---

**Need more help? Check training/README.md for detailed documentation!**

