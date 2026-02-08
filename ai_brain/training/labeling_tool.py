"""
Simple Product Labeling Tool (Non-Class Version)
Manual ya SAM assisted labeling

Usage: python training/labeling_tool.py
"""

import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import sys
from pathlib import Path


def validate_and_start():
    """Validate input aur labeling start karein"""
    product = product_var.get().strip()
    mode = mode_var.get()
    
    # Validate product name
    if not product:
        messagebox.showerror("Error", "कृपया Product Name enter करें!")
        return
    
    # Check if images exist
    images_dir = Path(f"dataset/{product}/images/raw")
    
    if not images_dir.exists():
        messagebox.showerror(
            "Error - No Images Found",
            f"'{product}' के लिए images folder नहीं मिला!\n\n"
            f"Path: {images_dir.absolute()}\n\n"
            f"📸 पहले images capture करें:\n"
            f"  python training/capture.py --product {product}\n\n"
            f"Camera में 's' press करना mat bhoolna!"
        )
        return
    
    # Count images
    valid_extensions = {'.jpg', '.jpeg', '.png', '.bmp'}
    images = [f for f in images_dir.iterdir() 
              if f.is_file() and f.suffix.lower() in valid_extensions]
    
    if len(images) == 0:
        messagebox.showerror(
            "Error - No Images",
            f"Images folder खाली है!\n\n"
            f"कृपया पहले images capture करें।\n"
            f"Minimum 30-50 images recommended।"
        )
        return
    
    # Disable button
    start_btn.config(state=tk.DISABLED)
    status_label.config(text=f"📌 Starting labeling... Found {len(images)} images", foreground="blue")
    root.update()
    
    # Determine script path
    if mode == "manual":
        script_path = "training/manual_label.py"
        mode_name = "Manual Labeling (LabelImg)"
    else:
        script_path = "training/sam_label.py"
        mode_name = "SAM Assisted Labeling"
    
    # Check script exists
    if not Path(script_path).exists():
        messagebox.showerror("Error", f"Script not found: {script_path}")
        start_btn.config(state=tk.NORMAL)
        status_label.config(text="📌 Status: Ready", foreground="green")
        return
    
    # Launch script
    try:
        status_label.config(text=f"📌 {mode_name} running...", foreground="orange")
        root.update()
        
        cmd = [sys.executable, script_path, "--product", product]
        result = subprocess.run(cmd)
        
        if result.returncode == 0:
            status_label.config(text="✅ Labeling completed successfully!", foreground="green")
            messagebox.showinfo(
                "Success",
                f"{mode_name} completed!\n\n"
                f"Labels saved in:\n"
                f"dataset/{product}/labels/raw/\n\n"
                f"Next step: Train the model!\n"
                f"  python training/train.py --product {product}"
            )
        else:
            status_label.config(text="❌ Labeling exited", foreground="red")
    
    except Exception as e:
        messagebox.showerror("Error", f"Failed to launch:\n{str(e)}")
        status_label.config(text=f"❌ Error: {str(e)}", foreground="red")
    
    finally:
        start_btn.config(state=tk.NORMAL)


# Create main window
root = tk.Tk()
root.title("🏷️ Product Labeling Tool")
root.geometry("650x550")

# Variables
product_var = tk.StringVar()
mode_var = tk.StringVar(value="manual")

# Main frame with padding
main_frame = ttk.Frame(root, padding="25")
main_frame.pack(fill=tk.BOTH, expand=True)

# ==================== TITLE ====================
title = ttk.Label(
    main_frame,
    text="🏷️ Product Labeling Tool",
    font=("Arial", 20, "bold")
)
title.pack(pady=(0, 25))

# ==================== PRODUCT NAME ====================
product_frame = ttk.LabelFrame(
    main_frame, 
    text="Product Information", 
    padding="20"
)
product_frame.pack(fill=tk.X, pady=(0, 20))

ttk.Label(
    product_frame,
    text="Product Name:",
    font=("Arial", 11, "bold")
).pack(anchor=tk.W, pady=(0, 5))

product_entry = ttk.Entry(
    product_frame,
    textvariable=product_var,
    font=("Arial", 12),
    width=45
)
product_entry.pack(fill=tk.X)
product_entry.focus()

# ==================== LABELING MODE ====================
mode_frame = ttk.LabelFrame(
    main_frame,
    text="Select Labeling Mode",
    padding="20"
)
mode_frame.pack(fill=tk.X, pady=(0, 25))

# Manual option
ttk.Radiobutton(
    mode_frame,
    text="📝 Manual Labeling (LabelImg)",
    variable=mode_var,
    value="manual"
).pack(anchor=tk.W, pady=(0, 3))

ttk.Label(
    mode_frame,
    text="   Mouse se bounding boxes draw karein (accurate)",
    font=("Arial", 9),
    foreground="gray"
).pack(anchor=tk.W, padx=(25, 0), pady=(0, 10))

# SAM option
ttk.Radiobutton(
    mode_frame,
    text="🤖 SAM Assisted Labeling",
    variable=mode_var,
    value="sam"
).pack(anchor=tk.W, pady=(0, 3))

ttk.Label(
    mode_frame,
    text="   AI automatic segmentation (faster)",
    font=("Arial", 9),
    foreground="gray"
).pack(anchor=tk.W, padx=(25, 0))

# ==================== BUTTONS ====================
button_container = ttk.Frame(main_frame)
button_container.pack(fill=tk.X, pady=(0, 15))

# BIG START BUTTON
start_btn = ttk.Button(
    button_container,
    text="▶️  START LABELING  ▶️",
    command=validate_and_start
)
start_btn.pack(fill=tk.X, ipady=12, pady=(0, 10))

# Exit button
ttk.Button(
    button_container,
    text="❌ Exit",
    command=root.destroy
).pack(fill=tk.X, ipady=8)

# ==================== STATUS ====================
status_label = ttk.Label(
    main_frame,
    text="📌 Status: Ready - Enter product name and click START",
    font=("Arial", 10),
    foreground="green",
    wraplength=500
)
status_label.pack(pady=(10, 0))

# Info label
info_label = ttk.Label(
    main_frame,
    text="💡 Tip: Pehle images capture karein, phir label karein",
    font=("Arial", 9),
    foreground="blue",
    wraplength=500
)
info_label.pack(pady=(10, 0))

print("\n" + "="*60)
print("✅ Labeling Tool Started Successfully!")
print("="*60)
print("\nWindow opened. Please:")
print("  1. Enter product name")
print("  2. Select labeling mode")
print("  3. Click '▶️ START LABELING' button")
print("\n" + "="*60 + "\n")

# Start the GUI
root.mainloop()

