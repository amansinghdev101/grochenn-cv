"""
Simple test for Labeling UI
Agar main UI mein problem hai to ye test version use karein
"""

import tkinter as tk
from tkinter import ttk, messagebox


def start_labeling():
    """Test function"""
    product = product_var.get().strip()
    mode = mode_var.get()
    
    if not product:
        messagebox.showerror("Error", "Product name enter karein!")
        return
    
    messagebox.showinfo(
        "Success", 
        f"Product: {product}\nMode: {mode}\n\nActual labeling start hogi!"
    )


# Main window
root = tk.Tk()
root.title("🏷️ Labeling Tool - Test Version")
root.geometry("500x450")

# Variables
product_var = tk.StringVar()
mode_var = tk.StringVar(value="manual")

# Main frame
frame = ttk.Frame(root, padding="20")
frame.pack(fill=tk.BOTH, expand=True)

# Title
ttk.Label(
    frame, 
    text="🏷️ Product Labeling Tool",
    font=("Arial", 18, "bold")
).pack(pady=(0, 20))

# Product Name
product_frame = ttk.LabelFrame(frame, text="Product Information", padding="15")
product_frame.pack(fill=tk.X, pady=(0, 15))

ttk.Label(product_frame, text="Product Name:", font=("Arial", 10, "bold")).pack(anchor=tk.W)
product_entry = ttk.Entry(product_frame, textvariable=product_var, font=("Arial", 11))
product_entry.pack(fill=tk.X, pady=(5, 0))

# Mode Selection
mode_frame = ttk.LabelFrame(frame, text="Select Labeling Mode", padding="15")
mode_frame.pack(fill=tk.X, pady=(0, 20))

ttk.Radiobutton(
    mode_frame,
    text="📝 Manual Labeling (LabelImg)",
    variable=mode_var,
    value="manual"
).pack(anchor=tk.W, pady=5)

ttk.Label(
    mode_frame,
    text="   Mouse से bounding boxes manually draw करें",
    font=("Arial", 9),
    foreground="gray"
).pack(anchor=tk.W, padx=(20, 0))

ttk.Radiobutton(
    mode_frame,
    text="🤖 SAM Assisted Labeling",
    variable=mode_var,
    value="sam"
).pack(anchor=tk.W, pady=(10, 5))

ttk.Label(
    mode_frame,
    text="   AI से automatic segmentation",
    font=("Arial", 9),
    foreground="gray"
).pack(anchor=tk.W, padx=(20, 0))

# Buttons
button_frame = ttk.Frame(frame)
button_frame.pack(fill=tk.X, pady=(10, 10))

# BIG START BUTTON
start_btn = ttk.Button(
    button_frame,
    text="▶️ START LABELING",
    command=start_labeling
)
start_btn.pack(fill=tk.X, pady=(0, 10), ipady=10)

# Exit button
ttk.Button(
    button_frame,
    text="❌ Exit",
    command=root.destroy
).pack(fill=tk.X, ipady=5)

# Status
ttk.Label(
    frame,
    text="📌 Status: Ready - Enter product name above",
    font=("Arial", 10),
    foreground="green"
).pack(pady=(15, 0))

print("✅ Test UI started!")
print("Agar ye window dikhai de raha hai aur button visible hai,")
print("to main labeling_ui.py bhi kaam karega!")

root.mainloop()

