# GROCHENN Testing Guide

Complete testing guide for validating the AI Product Detection System.

## 📋 Pre-Testing Checklist

### ✅ Installation Verification

1. **Python Environment**
   ```bash
   python --version  # Should be 3.8+
   pip list | grep -E "(opencv|ultralytics|PyQt6|torch)"
   ```

2. **Directory Structure**
   - [ ] `config.yaml` exists
   - [ ] `data/products.json` exists
   - [ ] `logs/` directory exists
   - [ ] `models/` directory exists

3. **Configuration**
   - [ ] `config.yaml` has correct camera source
   - [ ] GPU/CPU device is set correctly
   - [ ] Rotating disk port is configured (if using)

## 🧪 Component Testing

### 1. Configuration Manager

```bash
python -c "from ai_brain.utils.config import get_config; config = get_config(); print(config.get('app.name'))"
```

**Expected Output:**
```
✓ Configuration loaded from: config.yaml
GROCHENN Product Identifier
```

### 2. SKU Generator

```bash
python -c "from ai_brain.core.sku_generator import get_sku_generator; gen = get_sku_generator(); print(gen.generate('Chings Noodles', 1, 'Food'))"
```

**Expected Output:**
```
PROD_Food_ChingsNoodles_001
```

### 3. Product Registry

```python
# Test file: test_product_registry.py
from ai_brain.core.product_registry import get_product_registry

registry = get_product_registry()

# Add test product
product = registry.add_product(
    name="Test Product",
    category="Test",
    training_images=50,
    class_id=0
)

print(f"✓ Product added: {product['sku']}")

# Find product
found = registry.find_by_name("Test Product")
print(f"✓ Product found: {found['sku']}")

# Delete product
registry.delete_product(product['sku'])
print("✓ Product deleted")
```

### 4. Data Logger

```python
# Test file: test_data_logger.py
from ai_brain.core.data_logger import get_data_logger

logger = get_data_logger()

# Log detection
logger.log_detection(
    sku="PROD_Test_001",
    product_name="Test Product",
    confidence=0.95,
    bounding_box={"x": 100, "y": 100, "w": 200, "h": 200}
)

print("✓ Detection logged")

# Get recent detections
recent = logger.get_recent_detections(count=5)
print(f"✓ Recent detections: {len(recent)}")

# Flush buffer
logger.flush_buffer()
print("✓ Buffer flushed")
```

### 5. Camera Manager

```python
# Test file: test_camera.py
from ai_brain.core.camera_manager import CameraManager
import cv2

camera = CameraManager()
print("✓ Camera initialized")

# Capture test frame
ret, frame = camera.read()
if ret:
    print(f"✓ Frame captured: {frame.shape}")
    cv2.imshow("Test Frame", frame)
    cv2.waitKey(2000)
    cv2.destroyAllWindows()
else:
    print("❌ Failed to capture frame")

camera.release()
print("✓ Camera released")
```

### 6. Detection Engine (Without Trained Model)

```python
# Test file: test_detection_engine.py
from ai_brain.core.detection_engine import get_detection_engine
import cv2
import numpy as np

engine = get_detection_engine()
print("✓ Detection engine initialized")

# Test with dummy frame
test_frame = np.zeros((480, 640, 3), dtype=np.uint8)

detections = engine.detect(test_frame, log_detections=False)
print(f"✓ Detection ran: {len(detections)} objects detected")

stats = engine.get_statistics()
print(f"✓ Statistics: {stats}")
```

### 7. SAM2 Segmenter (If Checkpoint Available)

```python
# Test file: test_sam2.py
from ai_brain.training.sam2_segmenter import get_sam2_segmenter
import cv2

segmenter = get_sam2_segmenter()

if segmenter.load_model():
    print("✓ SAM2 model loaded")
    
    # Test with sample image
    test_image = cv2.imread("test_images/sample.jpg")
    if test_image is not None:
        masks = segmenter.segment_image(test_image)
        print(f"✓ Generated {len(masks)} masks")
    else:
        print("⚠️  No test image available")
else:
    print("❌ SAM2 model not available")
```

### 8. Rotating Disk Controller

```python
# Test file: test_disk_controller.py
from ai_brain.hardware.disk_controller import get_disk_controller

disk = get_disk_controller()

if disk.is_connected:
    print("✓ Disk controller connected")
    
    # Test rotation
    print("Testing rotation...")
    disk.rotate(45)  # Rotate 45 degrees
    print("✓ Rotation test complete")
    
    # Return to home
    disk.go_to_home()
    print("✓ Returned to home")
else:
    print("⚠️  Disk controller not connected (optional)")
```

## 🎯 End-to-End Testing

### Test 1: Train a Sample Product

**Product:** Sample Test Product

```bash
# Method 1: Using CLI (Manual Capture)
python ai_brain/training/auto_trainer.py --product "TestProduct01" --category "Test" --manual --no-rotation
```

**Steps:**
1. Script opens camera window
2. Rotate product manually
3. Press 's' to save images (minimum 30)
4. Press 'q' when done
5. Wait for auto-labeling (SAM2)
6. Wait for training (~10-20 minutes)
7. Verify product registered

**Success Criteria:**
- ✅ 30+ images captured
- ✅ 80%+ auto-labeling success
- ✅ Training completes without errors
- ✅ Model saved to `models/unified_model_v1.pt`
- ✅ Product appears in `data/products.json`

### Test 2: Real-time Detection

```bash
# Launch application
python main.py
```

**Steps:**
1. Go to "Live Detection" tab
2. Click "▶ Start Detection"
3. Show trained product to camera
4. Verify detection appears with bounding box
5. Check confidence score (should be >0.7)
6. Verify product name displayed correctly

**Success Criteria:**
- ✅ Camera feed displays
- ✅ FPS > 5 (CPU) or > 15 (GPU)
- ✅ Product detected with correct name
- ✅ Bounding box accurate
- ✅ Confidence score reasonable (>0.7)

### Test 3: Data Logging

**Steps:**
1. With detection running, verify detections are logged
2. Go to "Analytics & Logs" tab
3. Click "🔄 Refresh"
4. Verify detection entries appear in table
5. Export to CSV
6. Open CSV and verify data format

**Success Criteria:**
- ✅ Detections appear in logs table
- ✅ Timestamp, SKU, product name correct
- ✅ Bounding box coordinates present
- ✅ CSV export successful
- ✅ CSV contains all required fields

### Test 4: Product Management

**Steps:**
1. Go to "Product Manager" tab
2. Verify trained product appears in table
3. Select product and click "View Details"
4. Verify all information correct (SKU, class ID, training images)

**Success Criteria:**
- ✅ Product listed in table
- ✅ SKU format correct (PROD_Category_Name_###)
- ✅ Class ID assigned
- ✅ Training image count correct
- ✅ Details dialog shows all info

## 🏭 Production Testing with Real Products

### Recommended Test Products

1. **Chings Noodles** (as per user example)
   - Easy to detect (distinct packaging)
   - Good color contrast
   - Standard size

2. **Maggi Noodles**
   - Similar to Chings (tests differentiation)
   - Different color scheme

3. **Kurkure Pack**
   - Different shape (vertical packet)
   - Shiny packaging (tests lighting)

4. **Biscuit Pack** (e.g., Parle-G)
   - Rectangular shape
   - Different texture

### Testing Protocol

For each product:

1. **Training Phase**
   - Use rotating disk (if available) for 36 images
   - Verify good lighting
   - Check focus quality
   - Monitor auto-labeling success rate

2. **Detection Phase**
   - Test from multiple angles
   - Test at different distances (30cm - 100cm)
   - Test with different backgrounds
   - Test with partial occlusion

3. **Multi-Product Test**
   - Place 2-3 products together
   - Verify all detected correctly
   - Check for false positives
   - Verify correct SKUs logged

### Performance Benchmarks

| Metric | Target | Acceptable |
|--------|--------|------------|
| Detection FPS (GPU) | >20 | >15 |
| Detection FPS (CPU) | >8 | >5 |
| Detection Accuracy | >95% | >90% |
| False Positive Rate | <3% | <5% |
| Training Time (GPU) | <15 min | <30 min |
| Auto-label Success | >90% | >80% |

## 🐛 Known Issues & Workarounds

### Issue: Camera Permission Denied (Windows)
**Solution:** 
```
Settings → Privacy → Camera → Allow apps to access camera
```

### Issue: CUDA Out of Memory
**Solution:**
- Reduce batch_size in `config.yaml`
- Use smaller model (yolov8n.pt instead of yolov8s.pt)
- Close other GPU applications

### Issue: SAM2 Checkpoint Not Found
**Solution:**
```bash
# Download manually
wget https://dl.fbaipublicfiles.com/segment_anything/sam_vit_h_4b8939.pth
# Move to models/sam2_checkpoint.pth
```

### Issue: Rotating Disk Not Responding
**Solution:**
- Check COM port in Device Manager
- Re-upload Arduino code
- Verify power supply to stepper motor
- Run calibration

## 📊 Test Report Template

```markdown
# Test Report - GROCHENN Product Detection System

**Date:** YYYY-MM-DD
**Tester:** [Your Name]
**Environment:** [Windows 10 / Linux / macOS]
**GPU:** [NVIDIA GTX 1660 / CPU only]

## Component Tests
- [ ] Configuration Manager: PASS/FAIL
- [ ] SKU Generator: PASS/FAIL
- [ ] Product Registry: PASS/FAIL
- [ ] Data Logger: PASS/FAIL
- [ ] Camera Manager: PASS/FAIL
- [ ] Detection Engine: PASS/FAIL
- [ ] SAM2 Segmenter: PASS/FAIL
- [ ] Rotating Disk: PASS/FAIL

## End-to-End Tests
- [ ] Train Sample Product: PASS/FAIL
- [ ] Real-time Detection: PASS/FAIL
- [ ] Data Logging: PASS/FAIL
- [ ] Product Management: PASS/FAIL

## Production Testing
Products tested: [List products]
- [ ] Chings Noodles: PASS/FAIL
- [ ] [Other products]: PASS/FAIL

## Performance
- Detection FPS: [X] FPS
- Training Time: [X] minutes
- Detection Accuracy: [X]%

## Issues Found
1. [Issue description]
2. [Issue description]

## Conclusion
Overall Status: PASS / FAIL / PARTIAL

Notes:
[Additional notes]
```

## ✅ Final Checklist

Before deploying to production:

- [ ] All component tests pass
- [ ] At least 3 products trained successfully
- [ ] Detection accuracy >90%
- [ ] No critical bugs
- [ ] Data logging working correctly
- [ ] Export functionality tested
- [ ] User documentation reviewed
- [ ] Backup of trained models created

---

Happy Testing! 🧪
