# 🚀 GROCHENN Quick Start Guide

Get up and running with the AI Product Detection System in 5 minutes!

## ⚡ Express Setup

### 1. Install Dependencies (2 minutes)

```bash
cd C:\Users\amant\Desktop\GROCHENN

# Install all required packages
pip install -r requirements.txt
```

### 2. Launch Application (30 seconds)

```bash
python main.py
```

The application will open with the main window.

## 🎯 First-Time Setup

### Option A: Test with Pre-trained Model (COCO Dataset)

The system comes with YOLOv8 pre-trained on COCO dataset. You can test detection immediately!

1. **Live Detection Tab**
   - Click "▶ Start Detection"
   - Show common objects to camera (person, cup, bottle, etc.)
   - System will detect COCO objects

2. **Train Your First Product**
   - Go to "Train New Product" tab
   - Enter product name: "Chings Noodles"
   - Category: "Snacks"
   - Click "▶ Start Training"

### Option B: Quick CLI Training

```bash
# Train without rotating disk (manual capture)
python ai_brain/training/auto_trainer.py --product "Chings Noodles" --category "Snacks" --manual --no-rotation
```

**Steps during training:**
1. Camera window opens
2. Rotate product manually in your hand
3. Press 's' to save image (capture 30-50 images from different angles)
4. Press 'q' when done
5. Wait for auto-labeling (if SAM2 installed) or use manual labeling
6. Training starts automatically
7. Product registered and ready!

## 📝 Common Tasks

### Check Camera

```python
python -c "from ai_brain.core.camera_manager import CameraManager; import cv2; cam = CameraManager(); ret, frame = cam.read(); print('Camera OK' if ret else 'Camera Error'); cam.release()"
```

### View Registered Products

Go to "Product Manager" tab in the application, or:

```python
python -c "from ai_brain.core.product_registry import get_product_registry; registry = get_product_registry(); products = registry.get_all_products(); print(f'Total products: {len(products)}'); [print(f\"{p['name']} - {p['sku']}\") for p in products]"
```

### Export Detection Logs

1. Go to "Analytics & Logs" tab
2. Click "📄 Export to CSV" or "📊 Export to Excel"
3. Save file to desired location

## 🔧 Configuration Tips

### Adjust Detection Confidence

In `config.yaml`:
```yaml
detection:
  confidence_threshold: 0.7  # Lower = more detections (but more false positives)
```

Or use the slider in the UI (Live Detection tab).

### Change Camera Source

In `config.yaml`:
```yaml
camera:
  source: 0  # 0 = default webcam
  # For IP camera: "rtsp://username:password@192.168.1.10:554/stream"
```

### GPU vs CPU

In `config.yaml`:
```yaml
detection:
  device: "cuda"  # or "cpu" if no GPU
```

## 🎓 Training Best Practices

### For Best Accuracy:

1. **Capture 50-100 images** (more is better)
2. **Multiple angles**: Use rotating disk or rotate manually
3. **Good lighting**: Bright, consistent lighting
4. **Plain background**: Avoid cluttered backgrounds
5. **Focus**: Ensure product is in focus

### Quick Training (15 minutes):
- 30-50 images
- 50 epochs
- Batch size 16

### High-Quality Training (30 minutes):
- 100+ images
- 100 epochs
- Batch size 16
- Data augmentation enabled

## 🐛 Troubleshooting

### Camera Not Working?

```bash
# Test camera indices
python -c "import cv2; [print(f'Camera {i}: {\"OK\" if cv2.VideoCapture(i).isOpened() else \"Not found\"}') for i in range(5)]"
```

Change `camera.source` in config.yaml to working index.

### GPU Not Detected?

```bash
# Check CUDA
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}'); print(f'GPU: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else \"None\"}')"
```

If CUDA not available, set `device: "cpu"` in config.yaml.

### Training Too Slow?

- Reduce `epochs` to 50
- Reduce `batch_size` to 8
- Use smaller model: `yolov8n.pt` instead of `yolov8s.pt`
- Close other GPU applications

## 📱 Testing Your System

### Quick Test Flow:

1. **Launch**: `python main.py`
2. **Train Product**: Chings Noodles (15 min)
3. **Detect Product**: Show to camera
4. **View Logs**: Check Analytics tab
5. **Export Data**: Download CSV

### Success Indicators:

✅ Camera feed visible  
✅ Training completes without errors  
✅ Product appears in Product Manager  
✅ Detection shows correct product name  
✅ Confidence score > 0.70  
✅ Logs show detections  

## 🎉 You're Ready!

Your system is now set up and ready to detect products!

### Next Steps:

1. Train 2-3 more products
2. Test multi-product detection
3. Customize configuration
4. Set up rotating disk (optional)
5. Download SAM2 for auto-labeling (optional)

### Need Help?

- 📖 Full documentation: `README.md`
- 🧪 Testing guide: `TESTING_GUIDE.md`
- 🔧 Arduino setup: `arduino/rotating_disk_controller.ino`

---

**Happy Detecting! 🎯**
