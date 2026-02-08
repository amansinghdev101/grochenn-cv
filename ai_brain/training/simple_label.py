"""
Simple OpenCV-based Labeling Tool (No Dependencies Issues!)
Pure OpenCV - works with any Python version

Usage: python training/simple_label.py --product <product_name>
"""

import cv2
import argparse
from pathlib import Path
import json


class SimpleLabelTool:
    def __init__(self, product_name):
        self.product_name = product_name
        self.images_dir = Path(f"dataset/{product_name}/images/raw")
        self.labels_dir = Path(f"dataset/{product_name}/labels/raw")
        self.labels_dir.mkdir(parents=True, exist_ok=True)
        
        # Get image files
        valid_ext = {'.jpg', '.jpeg', '.png', '.bmp'}
        self.image_files = sorted([
            f for f in self.images_dir.iterdir() 
            if f.suffix.lower() in valid_ext
        ])
        
        self.current_idx = 0
        self.drawing = False
        self.start_point = None
        self.end_point = None
        self.current_box = None
        
    def mouse_callback(self, event, x, y, flags, param):
        """Mouse events handle करें"""
        if event == cv2.EVENT_LBUTTONDOWN:
            self.drawing = True
            self.start_point = (x, y)
            self.end_point = None
            
        elif event == cv2.EVENT_MOUSEMOVE:
            if self.drawing:
                self.end_point = (x, y)
                
        elif event == cv2.EVENT_LBUTTONUP:
            self.drawing = False
            self.end_point = (x, y)
            if self.start_point and self.end_point:
                self.current_box = (self.start_point, self.end_point)
    
    def save_label(self, image_file, box):
        """YOLO format में label save करें"""
        if not box:
            return False
            
        # Load image to get dimensions
        img = cv2.imread(str(image_file))
        h, w = img.shape[:2]
        
        # Get box coordinates
        (x1, y1), (x2, y2) = box
        
        # Ensure correct order
        x_min = min(x1, x2)
        x_max = max(x1, x2)
        y_min = min(y1, y2)
        y_max = max(y1, y2)
        
        # Convert to YOLO format (normalized center x, center y, width, height)
        x_center = ((x_min + x_max) / 2) / w
        y_center = ((y_min + y_max) / 2) / h
        box_width = (x_max - x_min) / w
        box_height = (y_max - y_min) / h
        
        # Save label file
        label_file = self.labels_dir / f"{image_file.stem}.txt"
        with open(label_file, 'w') as f:
            f.write(f"0 {x_center:.6f} {y_center:.6f} {box_width:.6f} {box_height:.6f}\n")
        
        return True
    
    def label_exists(self, image_file):
        """Check if label already exists"""
        label_file = self.labels_dir / f"{image_file.stem}.txt"
        return label_file.exists()
    
    def load_existing_label(self, image_file):
        """Load existing label if present"""
        label_file = self.labels_dir / f"{image_file.stem}.txt"
        if not label_file.exists():
            return None
            
        with open(label_file, 'r') as f:
            line = f.readline().strip()
            if not line:
                return None
                
            parts = line.split()
            if len(parts) != 5:
                return None
                
            # Parse YOLO format
            _, x_center, y_center, width, height = map(float, parts)
            
            # Will convert back to pixel coords when displaying
            return (x_center, y_center, width, height)
    
    def yolo_to_pixels(self, yolo_box, img_width, img_height):
        """Convert YOLO format to pixel coordinates"""
        x_center, y_center, width, height = yolo_box
        
        x_min = int((x_center - width/2) * img_width)
        y_min = int((y_center - height/2) * img_height)
        x_max = int((x_center + width/2) * img_width)
        y_max = int((y_center + height/2) * img_height)
        
        return ((x_min, y_min), (x_max, y_max))
    
    def run(self):
        """Main labeling loop"""
        if not self.image_files:
            print("❌ No images found!")
            return
        
        print("\n" + "="*60)
        print("🏷️  SIMPLE LABELING TOOL")
        print("="*60)
        print(f"Product: {self.product_name}")
        print(f"Images: {len(self.image_files)}")
        print("="*60)
        print("\n📝 INSTRUCTIONS:")
        print("  • Click and drag to draw bounding box")
        print("  • Press 's' to SAVE label")
        print("  • Press 'n' for NEXT image (skip)")
        print("  • Press 'p' for PREVIOUS image")
        print("  • Press 'd' to DELETE current label")
        print("  • Press 'q' to QUIT")
        print("="*60 + "\n")
        
        window_name = f"Simple Labeling - {self.product_name}"
        cv2.namedWindow(window_name)
        cv2.setMouseCallback(window_name, self.mouse_callback)
        
        labeled_count = sum(1 for f in self.image_files if self.label_exists(f))
        
        while self.current_idx < len(self.image_files):
            image_file = self.image_files[self.current_idx]
            
            # Load image
            img = cv2.imread(str(image_file))
            if img is None:
                print(f"⚠️  Cannot load: {image_file.name}")
                self.current_idx += 1
                continue
            
            h, w = img.shape[:2]
            
            # Load existing label if present
            existing_label = self.load_existing_label(image_file)
            saved_box = None
            if existing_label:
                saved_box = self.yolo_to_pixels(existing_label, w, h)
            
            # Reset current box
            self.current_box = None
            
            while True:
                # Create display image
                display = img.copy()
                
                # Draw saved box (green)
                if saved_box:
                    cv2.rectangle(display, saved_box[0], saved_box[1], 
                                (0, 255, 0), 2)
                    cv2.putText(display, "Saved", 
                              (saved_box[0][0], saved_box[0][1] - 10),
                              cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                
                # Draw current box (yellow/red)
                if self.current_box:
                    color = (0, 255, 255) if not self.drawing else (0, 165, 255)
                    cv2.rectangle(display, self.current_box[0], 
                                self.current_box[1], color, 2)
                elif self.drawing and self.start_point and self.end_point:
                    cv2.rectangle(display, self.start_point, 
                                self.end_point, (0, 165, 255), 2)
                
                # Add info overlay
                info_y = 30
                cv2.rectangle(display, (0, 0), (w, 120), (0, 0, 0), -1)
                
                cv2.putText(display, f"Image: {self.current_idx + 1}/{len(self.image_files)}", 
                          (10, info_y), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                info_y += 30
                
                cv2.putText(display, f"Labeled: {labeled_count}/{len(self.image_files)}", 
                          (10, info_y), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                info_y += 30
                
                status = "Drawing..." if self.drawing else "Click & Drag to draw box"
                cv2.putText(display, status, (10, info_y), 
                          cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
                
                # Show image
                cv2.imshow(window_name, display)
                
                # Handle keyboard
                key = cv2.waitKey(1) & 0xFF
                
                if key == ord('s'):  # Save
                    if self.current_box:
                        if self.save_label(image_file, self.current_box):
                            print(f"✅ Saved: {image_file.name}")
                            saved_box = self.current_box
                            self.current_box = None
                            labeled_count += 1
                            # Auto next
                            self.current_idx += 1
                            break
                    elif saved_box:
                        print("⚠️  Already saved, press 'n' for next")
                    else:
                        print("⚠️  Draw a box first!")
                
                elif key == ord('n'):  # Next
                    self.current_idx += 1
                    break
                
                elif key == ord('p'):  # Previous
                    if self.current_idx > 0:
                        self.current_idx -= 1
                        break
                    else:
                        print("⚠️  Already at first image")
                
                elif key == ord('d'):  # Delete
                    label_file = self.labels_dir / f"{image_file.stem}.txt"
                    if label_file.exists():
                        label_file.unlink()
                        print(f"🗑️  Deleted label: {image_file.name}")
                        saved_box = None
                        labeled_count -= 1
                    else:
                        print("⚠️  No label to delete")
                
                elif key == ord('q'):  # Quit
                    print("\n👋 Quitting...")
                    cv2.destroyAllWindows()
                    print("\n" + "="*60)
                    print("📊 SUMMARY:")
                    print(f"  Total images: {len(self.image_files)}")
                    print(f"  Labeled: {labeled_count}")
                    print(f"  Labels saved in: {self.labels_dir}")
                    print("="*60 + "\n")
                    return
        
        cv2.destroyAllWindows()
        print("\n" + "="*60)
        print("🎉 ALL IMAGES LABELED!")
        print("="*60)
        print(f"  Total: {len(self.image_files)}")
        print(f"  Labeled: {labeled_count}")
        print(f"  Location: {self.labels_dir}")
        print("\n✅ Next step: Train the model!")
        print(f"  python training/train.py --product {self.product_name}")
        print("="*60 + "\n")


def main():
    parser = argparse.ArgumentParser(description="Simple OpenCV Labeling Tool")
    parser.add_argument('--product', '-p', required=True, help="Product name")
    args = parser.parse_args()
    
    tool = SimpleLabelTool(args.product)
    tool.run()


if __name__ == "__main__":
    main()

