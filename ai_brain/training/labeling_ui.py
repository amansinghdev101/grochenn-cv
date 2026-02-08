"""
Product Labeling Tool - Mode Selector UI
Manual या SAM assisted labeling mode select करने के लिए Tkinter UI

Usage: python labeling_ui.py
"""

import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import sys
from pathlib import Path


class LabelingUI:
    """Labeling mode selector UI class"""
    
    def __init__(self, root):
        """
        UI initialize करें
        
        Args:
            root: Tkinter root window
        """
        self.root = root
        self.root.title("Product Labeling Tool")
        self.root.geometry("500x400")
        self.root.resizable(True, True)
        
        # Variables
        self.product_name_var = tk.StringVar()
        self.labeling_mode_var = tk.StringVar(value="manual")
        self.process = None
        
        # UI create करें
        self.create_widgets()
        
        # Window close event handle करें
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def create_widgets(self):
        """UI widgets create करें"""
        # Main frame
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        title_label = ttk.Label(
            main_frame,
            text="🏷️ Product Labeling Tool",
            font=("Arial", 18, "bold")
        )
        title_label.pack(pady=(0, 20))
        
        # Product name section
        product_frame = ttk.LabelFrame(main_frame, text="Product Information", padding="15")
        product_frame.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Label(
            product_frame, 
            text="Product Name:",
            font=("Arial", 10, "bold")
        ).pack(anchor=tk.W)
        
        self.product_entry = ttk.Entry(
            product_frame,
            textvariable=self.product_name_var,
            font=("Arial", 11),
            width=40
        )
        self.product_entry.pack(fill=tk.X, pady=(5, 0))
        
        # Labeling mode section
        mode_frame = ttk.LabelFrame(main_frame, text="Select Labeling Mode", padding="15")
        mode_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Radio buttons
        ttk.Radiobutton(
            mode_frame,
            text="📝 Manual Labeling (LabelImg)",
            variable=self.labeling_mode_var,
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
            variable=self.labeling_mode_var,
            value="sam"
        ).pack(anchor=tk.W, pady=(10, 5))
        
        ttk.Label(
            mode_frame,
            text="   AI से automatic segmentation और labeling",
            font=("Arial", 9),
            foreground="gray"
        ).pack(anchor=tk.W, padx=(20, 0))
        
        # Buttons frame - BIGGER and MORE VISIBLE
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(10, 10))
        
        # Start Labeling button - GREEN and PROMINENT
        self.start_button = ttk.Button(
            button_frame,
            text="▶️ START LABELING",
            command=self.start_labeling
        )
        self.start_button.pack(fill=tk.X, pady=(0, 10), ipady=10)
        
        # Exit button
        ttk.Button(
            button_frame,
            text="❌ Exit",
            command=self.on_closing
        ).pack(fill=tk.X, ipady=5)
        
        # Status label
        self.status_label = ttk.Label(
            main_frame,
            text="📌 Status: Ready - Enter product name and select mode",
            font=("Arial", 10),
            foreground="green",
            wraplength=450
        )
        self.status_label.pack(pady=(15, 0))
        
        # Focus on product name entry
        self.product_entry.focus()
    
    def update_status(self, message: str, color: str = "black"):
        """
        Status message update करें
        
        Args:
            message: Display करने के लिए message
            color: Text का color
        """
        self.status_label.config(text=f"Status: {message}", foreground=color)
        self.root.update()
    
    def validate_product_name(self) -> bool:
        """
        Product name validate करें
        
        Returns:
            True अगर valid है
        """
        product_name = self.product_name_var.get().strip()
        
        if not product_name:
            messagebox.showerror(
                "Error",
                "कृपया Product Name enter करें!"
            )
            return False
        
        # Check करें कि images exist करती हैं
        images_dir = Path(f"dataset/{product_name}/images/raw")
        
        if not images_dir.exists():
            messagebox.showerror(
                "Error - No Images Found",
                f"'{product_name}' के लिए images folder नहीं मिला!\n\n"
                f"Expected Path:\n{images_dir.absolute()}\n\n"
                f"📸 पहले images capture करें:\n"
                f"1. Main UI में 'Start Capture' button click करें\n"
                f"2. Camera में product दिखाएं\n"
                f"3. 's' key press करें capturing start करने के लिए\n"
                f"4. 50-100 images capture करें\n"
                f"5. 'e' press करें stop करने के लिए\n"
                f"6. 'q' press करें quit करने के लिए\n\n"
                f"फिर वापस आकर labeling करें।"
            )
            return False
        else:
            # Count images
            valid_extensions = {'.jpg', '.jpeg', '.png', '.bmp'}
            images = [f for f in images_dir.iterdir() 
                     if f.is_file() and f.suffix.lower() in valid_extensions]
            
            if len(images) == 0:
                messagebox.showerror(
                    "Error - No Images in Folder",
                    f"Images folder खाली है!\n\n"
                    f"Folder: {images_dir.absolute()}\n\n"
                    f"📸 कृपया पहले images capture करें:\n\n"
                    f"Option 1 - Main UI use करें:\n"
                    f"  • Product name enter करें\n"
                    f"  • 'Start Capture' click करें\n"
                    f"  • Camera window में 's' press करें\n"
                    f"  • Images capture करें\n\n"
                    f"Option 2 - Command line:\n"
                    f"  python training/capture.py --product {product_name}\n\n"
                    f"Minimum 30-50 images recommended हैं।"
                )
                return False
        
        return True
    
    def start_labeling(self):
        """Selected labeling mode के अनुसार appropriate script launch करें"""
        # Validate input
        if not self.validate_product_name():
            return
        
        product_name = self.product_name_var.get().strip()
        mode = self.labeling_mode_var.get()
        
        # Button disable करें
        self.start_button.config(state=tk.DISABLED)
        
        # Script path determine करें
        if mode == "manual":
            script_path = "training/manual_label.py"
            mode_name = "Manual Labeling"
        else:  # sam
            script_path = "training/sam_label.py"
            mode_name = "SAM Assisted Labeling"
        
        # Check करें कि script exist करती है
        if not Path(script_path).exists():
            messagebox.showerror(
                "Error",
                f"Script not found: {script_path}"
            )
            self.start_button.config(state=tk.NORMAL)
            return
        
        self.update_status(f"Starting {mode_name}...", "blue")
        
        # Script launch करें
        try:
            cmd = [sys.executable, script_path, "--product", product_name]
            
            # Process को foreground में run करें (blocking)
            # क्योंकि labeling interactive process है
            self.update_status(f"{mode_name} running...", "orange")
            
            # Process run करें और wait करें
            result = subprocess.run(cmd)
            
            # Check return code
            if result.returncode == 0:
                self.update_status("Labeling completed successfully!", "green")
                messagebox.showinfo(
                    "Success",
                    f"{mode_name} completed!\n\n"
                    f"Labels saved in:\n"
                    f"dataset/{product_name}/labels/raw/"
                )
            else:
                self.update_status("Labeling exited with error", "red")
                
        except FileNotFoundError:
            messagebox.showerror(
                "Error",
                f"Python script not found: {script_path}"
            )
            self.update_status("Error: Script not found", "red")
            
        except Exception as e:
            messagebox.showerror(
                "Error",
                f"Error launching labeling tool:\n{str(e)}"
            )
            self.update_status(f"Error: {str(e)}", "red")
        
        finally:
            # Button enable करें
            self.start_button.config(state=tk.NORMAL)
    
    def on_closing(self):
        """Window close करते समय cleanup करें"""
        # अगर कोई process running है तो warning दें
        if self.process and self.process.poll() is None:
            response = messagebox.askyesno(
                "Confirm Exit",
                "Labeling process अभी भी running है।\n"
                "क्या आप exit करना चाहते हैं?"
            )
            if not response:
                return
            
            # Process terminate करें
            try:
                self.process.terminate()
            except:
                pass
        
        self.root.destroy()


def main():
    """Main function - UI launch करें"""
    root = tk.Tk()
    app = LabelingUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()

