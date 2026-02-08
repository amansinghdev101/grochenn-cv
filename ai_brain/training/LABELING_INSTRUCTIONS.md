# 🏷️ Manual Labeling Instructions

## Problem: LabelImg Launch Nahi Ho Raha?

Agar `manual_label.py` se LabelImg open nahi ho raha, toh **manually** labeling karein:

---

## ✅ Manual Labeling Steps (Easy Method)

### Step 1: LabelImg Manually Open Karein

```bash
# Terminal mein run karein
labelImg
```

**Agar error aaye:** `labelImg: command not found`

**Solution:**
```bash
# Reinstall karein properly
pip uninstall labelImg
pip install labelImg

# Test karein
labelImg
```

---

### Step 2: LabelImg Setup

LabelImg window khulegi. Ab settings karein:

#### A. Images Folder Select Karein
1. Click: **"Open Dir"** button (left side)
2. Navigate to: `C:\Users\amant\Desktop\GROCHENN\ai_brain\dataset\samsung_charger\images\raw\`
3. Select folder

#### B. Labels Save Folder Select Karein
1. Click: **"Change Save Dir"** button
2. Navigate to: `C:\Users\amant\Desktop\GROCHENN\ai_brain\dataset\samsung_charger\labels\raw\`
3. Select folder

#### C. YOLO Format Enable Karein
1. Bottom-right corner mein **"PascalVOC"** button dikhai dega
2. Click करें → Switch to **"YOLO"**
3. Confirm YOLO selected hai

#### D. Auto Save Enable Karein (Optional but Helpful)
1. Menu → **View** → **Auto Save mode** ✓

#### E. Class File Create Karein
1. File explorer mein jaao: `dataset\samsung_charger\`
2. Right-click → New Text Document
3. Naam: `classes.txt`
4. Open karein aur type karein: `samsung_charger`
5. Save and close
6. LabelImg mein: Menu → **Use Default Label** → Load `classes.txt`

---

### Step 3: Start Labeling (Important!)

Ab images labeling shuru karein:

#### Keyboard Shortcuts:

| Key | Action |
|-----|--------|
| **`w`** | **Bounding box draw karne ke liye** (MOST IMPORTANT!) |
| **`d`** | Next image |
| **`a`** | Previous image |
| **`Ctrl+S`** | Save label |
| **`Del`** | Selected box delete karein |

#### Labeling Process:

1. **`w` key press karein** 
   - Cursor **+ (cross)** shape mein change hoga

2. **Samsung charger ke upar click-and-drag karein**
   - Top-left corner se start karein
   - Mouse hold karo aur drag karo
   - Bottom-right corner tak le jaao
   - Release mouse

3. **Box dikhai dega!**
   - Agar class select karne ko bole → `samsung_charger` select karein
   - Box size adjust kar sakte ho (corners drag karke)

4. **Save karein**
   - `Ctrl+S` press karein
   - Ya Auto Save ON hai toh automatic save hoga

5. **Next image pe jaao**
   - `d` key press karein
   - Repeat steps 1-4

6. **50-83 images label karein**
   - Minimum 30 chahiye
   - Aapke paas 83 hain, sab label karo (best results ke liye)

---

## 🎯 Labeling Best Practices

### ✅ DO:
- **Tight bounding boxes** - charger ke bilkul around
- **Include entire object** - charger ka koi part cut na ho
- **Include cable** - agar cable visible hai
- **Consistent** - har image mein same style se label karein

### ❌ DON'T:
- **Extra background** - box mein extra space mat rakho
- **Partial objects** - agar charger half dikhai de, skip kar do
- **Blurry images** - agar image blur hai, skip kar do

---

## 📊 Progress Check

Labeling ke dauran check karein:

```bash
# Labels count karein
dir dataset\samsung_charger\labels\raw\*.txt | find /c ".txt"
```

**Expected:** Images aur labels count almost same hona chahiye

---

## 🐛 Common Issues

### Issue 1: `w` key kaam nahi kar rahi

**Solution:**
- LabelImg window **active** rakho (click karke focus mein lao)
- Cursor image ke upar ho
- Retry `w` key

### Issue 2: Box draw nahi ho raha

**Solution:**
- Restart LabelImg
- Image ko zoom karein (`+` key)
- Mouse properly click-and-drag karein

### Issue 3: Class select karne ko bol raha hai

**Solution:**
- Class list mein `samsung_charger` select karein
- Or first time manually type karein
- Next time se automatically select rahega

### Issue 4: Labels save nahi ho rahe

**Solution:**
- Check save directory correct set hai
- Manually `Ctrl+S` press karein
- Check folder permissions (read-only na ho)

---

## ✅ Verification

Labeling complete hone ke baad verify karein:

```bash
# Check images
dir dataset\samsung_charger\images\raw

# Check labels (should match images count)
dir dataset\samsung_charger\labels\raw

# Example label file content (open in Notepad)
notepad dataset\samsung_charger\labels\raw\samsung_charger_20240101_120000.txt
```

**Expected format:**
```
0 0.456789 0.523456 0.234567 0.345678
```
(Numbers will be different - ye YOLO format hai)

---

## 🚀 Next Step: Training

Jab labeling complete ho jaye:

```bash
python training/train.py --product samsung_charger
```

Training:
- 80% images → training
- 20% images → validation
- ~30-60 minutes lagenge
- Model save hoga: `models/samsung_charger_v1.pt`

---

## 💡 Quick Reference Card

```
┌─────────────────────────────────────────┐
│     LABELIMG QUICK REFERENCE            │
├─────────────────────────────────────────┤
│                                         │
│  MUST DO FIRST:                         │
│  1. Open Dir → images/raw folder        │
│  2. Change Save Dir → labels/raw folder │
│  3. Switch to YOLO format (bottom)      │
│                                         │
│  LABELING:                              │
│  • Press 'w' → draw box                 │
│  • Click-drag on charger                │
│  • Ctrl+S → save                        │
│  • Press 'd' → next image               │
│                                         │
│  TIPS:                                  │
│  • Box should be TIGHT around object    │
│  • Label ALL 83 images for best results │
│  • Takes ~10-15 minutes for 83 images   │
│                                         │
└─────────────────────────────────────────┘
```

---

**Good luck with labeling! 🎯**

Agar koi problem ho toh:
1. Take screenshot
2. Note error message
3. Ask for help!

