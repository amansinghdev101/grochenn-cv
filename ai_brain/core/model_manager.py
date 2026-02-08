# core/model_manager.py

from ultralytics import YOLO
import torch
from ai_brain.utils.config import get_config

class ModelManager:
    def __init__(self):
        self.model = None
        self.config = get_config()

    def load_model(self, model_path=None):
        if model_path is None:
            model_path = self.config.get('detection.model_path', 'yolov8m.pt')
        
        print(f"[MODEL] Loading model: {model_path}")
        self.model = YOLO(model_path)

        use_gpu = self.config.get('detection.device', 'cuda') == 'cuda'
        if use_gpu and torch.cuda.is_available():
            self.model.to("cuda")
            print("[MODEL] Using GPU")
        else:
            print("[MODEL] Using CPU")

    def predict(self, frame, conf):
        return self.model(frame, conf=conf, verbose=False)
