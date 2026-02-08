"""
AI Product Trainer - Main Controller UI
सभी training operations को control करने के लिए central Tkinter UI

Usage: python trainer_ui.py
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import subprocess
import sys
import threading
from pathlib import Path
import queue


class TrainerUI:
    """Main trainer UI class"""
    
    def __init__(self, root):
        """
        UI initialize करें
        
        Args:
            root: Tkinter root window
        """
        self.root = root
        self.root.title("AI Product Trainer")
        self.root.geometry("600x450")
        self.root.resizable(False, False)
        
        # Variables
        self.product_name_var = tk.StringVar()
        self.capture_process = None
        self.train_process = None
        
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
            text="🤖 AI Product Trainer",
            font=("Arial", 18, "bold")
        )
        title_label.pack(pady=(0, 20))
        
        # Product name section
        product_frame = ttk.LabelFrame(main_frame, text="Product Information", padding="15")
        product_frame.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Label(
            product_frame,
            text="Product Name:",
            font=("Arial", 10)
        ).pack(anchor=tk.W)
        
        self.product_entry = ttk.Entry(
            product_frame,
            textvariable=self.product_name_var,
            font=("Arial", 11),
            width=40
        )
        self.product_entry.pack(fill=tk.X, pady=(5, 0))
        
        # Operations section
        ops_frame = ttk.LabelFrame(main_frame, text="Operations", padding="15")
        ops_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Buttons grid
        button_frame = ttk.Frame(ops_frame)
        button_frame.pack(fill=tk.X)
        
        # Row 1: Capture buttons
        capture_frame = ttk.Frame(button_frame)
        capture_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.start_capture_btn = ttk.Button(
            capture_frame,
            text="📷 Start Capture",
            command=self.start_capture,
            width=22
        )
        self.start_capture_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        self.stop_capture_btn = ttk.Button(
            capture_frame,
            text="⏹ Stop Capture",
            command=self.stop_capture,
            state=tk.DISABLED,
            width=22
        )
        self.stop_capture_btn.pack(side=tk.LEFT)
        
        # Row 2: Labeling button
        label_frame = ttk.Frame(button_frame)
        label_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.label_btn = ttk.Button(
            label_frame,
            text="🏷️ Label Images",
            command=self.open_labeling_ui,
            width=46
        )
        self.label_btn.pack()
        
        # Row 3: Training button
        train_frame = ttk.Frame(button_frame)
        train_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.train_btn = ttk.Button(
            train_frame,
            text="🎯 Train Model",
            command=self.train_model,
            width=46
        )
        self.train_btn.pack()
        
        # Row 4: Exit button
        exit_frame = ttk.Frame(button_frame)
        exit_frame.pack(fill=tk.X)
        
        ttk.Button(
            exit_frame,
            text="🚪 Exit",
            command=self.on_closing,
            width=46
        ).pack()
        
        # Status section
        status_frame = ttk.LabelFrame(main_frame, text="Status", padding="10")
        status_frame.pack(fill=tk.BOTH, expand=True)
        
        self.status_text = scrolledtext.ScrolledText(
            status_frame,
            height=8,
            width=60,
            font=("Courier", 9),
            state=tk.DISABLED,
            wrap=tk.WORD
        )
        self.status_text.pack(fill=tk.BOTH, expand=True)
        
        # Initial status message
        self.update_status("Ready. कृपया Product Name enter करें और operation select करें।")
        
        # Focus on product name entry
        self.product_entry.focus()
    
    def update_status(self, message: str, clear: bool = False):
        """
        Status text box में message add करें
        
        Args:
            message: Display करने के लिए message
            clear: पहले की text clear करें या नहीं
        """
        self.status_text.config(state=tk.NORMAL)
        
        if clear:
            self.status_text.delete(1.0, tk.END)
        
        self.status_text.insert(tk.END, message + "\n")
        self.status_text.see(tk.END)
        self.status_text.config(state=tk.DISABLED)
        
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
        
        return True
    
    def start_capture(self):
        """Camera capture शुरू करें"""
        if not self.validate_product_name():
            return
        
        product_name = self.product_name_var.get().strip()
        
        # Check script exists
        script_path = Path("training/capture.py")
        if not script_path.exists():
            messagebox.showerror("Error", f"Script not found: {script_path}")
            return
        
        # Disable buttons
        self.start_capture_btn.config(state=tk.DISABLED)
        self.stop_capture_btn.config(state=tk.NORMAL)
        
        self.update_status(f"\n📷 Starting camera capture for '{product_name}'...")
        self.update_status("Camera window will open in a few seconds...")
        self.update_status("\nInstructions:")
        self.update_status("  - Press 's' to START capturing")
        self.update_status("  - Press 'e' to END capturing")
        self.update_status("  - Press 'q' to QUIT")
        self.update_status("\n⚠️  If camera doesn't open:")
        self.update_status("  1. Close other apps using camera (Teams, Zoom)")
        self.update_status("  2. Check Windows camera permissions")
        self.update_status("  3. Run: python training/test_camera.py")
        
        # Launch capture script in background
        try:
            cmd = [sys.executable, str(script_path), "--product", product_name]
            self.capture_process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1
            )
            
            # Monitor process and capture output
            threading.Thread(
                target=self.monitor_capture_with_output,
                daemon=True
            ).start()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to start capture:\n{str(e)}")
            self.start_capture_btn.config(state=tk.NORMAL)
            self.stop_capture_btn.config(state=tk.DISABLED)
            self.update_status(f"❌ Error: {str(e)}")
    
    def monitor_capture_process(self):
        """Capture process को monitor करें"""
        if self.capture_process:
            self.capture_process.wait()
            
            # UI update करें (thread-safe way)
            self.root.after(0, self.on_capture_ended)
    
    def monitor_capture_with_output(self):
        """Capture process को monitor करें aur output capture करें"""
        if self.capture_process:
            try:
                # Read output line by line
                for line in self.capture_process.stdout:
                    line = line.strip()
                    if line:
                        self.root.after(0, self.update_status, line)
                
                self.capture_process.wait()
            except Exception as e:
                self.root.after(0, self.update_status, f"Error reading output: {e}")
            
            # UI update करें (thread-safe way)
            self.root.after(0, self.on_capture_ended)
    
    def on_capture_ended(self):
        """Capture process end होने पर call होता है"""
        self.update_status("📷 Capture session ended")
        self.start_capture_btn.config(state=tk.NORMAL)
        self.stop_capture_btn.config(state=tk.DISABLED)
        self.capture_process = None
    
    def stop_capture(self):
        """Running capture process को stop करें"""
        if self.capture_process and self.capture_process.poll() is None:
            try:
                self.capture_process.terminate()
                self.update_status("⏹ Stopping capture...")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to stop capture:\n{str(e)}")
        else:
            self.update_status("⚠️  No active capture process to stop")
            self.start_capture_btn.config(state=tk.NORMAL)
            self.stop_capture_btn.config(state=tk.DISABLED)
    
    def open_labeling_ui(self):
        """Labeling mode selector UI open करें"""
        if not self.validate_product_name():
            return
        
        product_name = self.product_name_var.get().strip()
        
        # Check script exists - try new tool first, fallback to old UI
        script_path = Path("training/labeling_tool.py")
        if not script_path.exists():
            script_path = Path("training/labeling_ui.py")
        
        if not script_path.exists():
            messagebox.showerror("Error", f"Script not found: {script_path}")
            return
        
        # Check if images exist
        images_dir = Path(f"dataset/{product_name}/images/raw")
        if not images_dir.exists():
            response = messagebox.askyesno(
                "Warning",
                f"Images folder नहीं मिला:\n{images_dir}\n\n"
                f"पहले capture करें या फिर भी labeling UI खोलें?"
            )
            if not response:
                return
        
        self.update_status(f"\n🏷️ Opening labeling UI...")
        
        # Launch labeling UI
        try:
            cmd = [sys.executable, str(script_path)]
            subprocess.Popen(cmd)
            
            self.update_status("✓ Labeling UI opened")
            self.update_status("Labeling mode select करें (Manual या SAM)")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open labeling UI:\n{str(e)}")
            self.update_status(f"❌ Error: {str(e)}")
    
    def train_model(self):
        """Model training शुरू करें"""
        if not self.validate_product_name():
            return
        
        product_name = self.product_name_var.get().strip()
        
        # Check script exists
        script_path = Path("training/train.py")
        if not script_path.exists():
            messagebox.showerror("Error", f"Script not found: {script_path}")
            return
        
        # Check if labels exist
        labels_dir = Path(f"dataset/{product_name}/labels/raw")
        if not labels_dir.exists() or not list(labels_dir.glob("*.txt")):
            messagebox.showerror(
                "Error",
                f"Labels not found!\n\n"
                f"पहले images को label करें:\n"
                f"Expected: {labels_dir}/*.txt"
            )
            return
        
        # Confirm training
        response = messagebox.askyesno(
            "Confirm Training",
            f"Training शुरू करें?\n\n"
            f"Product: {product_name}\n"
            f"Epochs: 50\n"
            f"Train/Val: 80/20\n\n"
            f"यह process कुछ समय ले सकता है।"
        )
        
        if not response:
            return
        
        # Disable train button
        self.train_btn.config(state=tk.DISABLED)
        
        self.update_status(f"\n🎯 Starting model training for '{product_name}'...")
        self.update_status("यह process कुछ समय ले सकता है...")
        
        # Run training in thread
        threading.Thread(
            target=self.run_training,
            args=(product_name, script_path),
            daemon=True
        ).start()
    
    def run_training(self, product_name: str, script_path: Path):
        """
        Training को separate thread में run करें
        
        Args:
            product_name: Product का नाम
            script_path: train.py का path
        """
        try:
            cmd = [sys.executable, str(script_path), "--product", product_name]
            
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1
            )
            
            # Output को real-time में display करें
            for line in process.stdout:
                line = line.strip()
                if line:
                    self.root.after(0, self.update_status, line)
            
            process.wait()
            
            # Check return code
            if process.returncode == 0:
                self.root.after(0, self.update_status, "\n✅ Training completed successfully!")
                self.root.after(0, self.update_status, f"Model saved: models/{product_name}_v1.pt")
                self.root.after(0, lambda: messagebox.showinfo(
                    "Success",
                    f"Training completed!\n\n"
                    f"Model: models/{product_name}_v1.pt"
                ))
            else:
                self.root.after(0, self.update_status, "\n❌ Training failed!")
                self.root.after(0, lambda: messagebox.showerror(
                    "Error",
                    "Training process failed. Check status messages."
                ))
            
        except Exception as e:
            self.root.after(0, self.update_status, f"\n❌ Error: {str(e)}")
            self.root.after(0, lambda: messagebox.showerror(
                "Error",
                f"Training error:\n{str(e)}"
            ))
        
        finally:
            # Re-enable train button
            self.root.after(0, lambda: self.train_btn.config(state=tk.NORMAL))
    
    def on_closing(self):
        """Window close करते समय cleanup करें"""
        # Check for running processes
        active_processes = []
        
        if self.capture_process and self.capture_process.poll() is None:
            active_processes.append("Camera Capture")
        
        if active_processes:
            response = messagebox.askyesno(
                "Confirm Exit",
                f"निम्नलिखित processes running हैं:\n"
                f"{', '.join(active_processes)}\n\n"
                f"क्या आप exit करना चाहते हैं?"
            )
            if not response:
                return
            
            # Terminate processes
            try:
                if self.capture_process:
                    self.capture_process.terminate()
            except:
                pass
        
        self.root.destroy()


def main():
    """Main function - UI launch करें"""
    root = tk.Tk()
    app = TrainerUI(root)
    
    # Center window on screen
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f'{width}x{height}+{x}+{y}')
    
    root.mainloop()


if __name__ == "__main__":
    main()

