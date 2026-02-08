# core/camera_manager.py

import cv2
from ai_brain.utils.config import get_config

class CameraManager:
    def __init__(self):
        config = get_config()
        camera_source = config.get('camera.source', 0)
        
        # Try DirectShow backend first (more reliable on Windows)
        self.cap = cv2.VideoCapture(camera_source, cv2.CAP_DSHOW)

        if not self.cap.isOpened():
            # Fallback to default backend
            self.cap = cv2.VideoCapture(camera_source)
        
        if not self.cap.isOpened():
            raise RuntimeError("❌ Camera not accessible")
        
        # Set camera properties for more reliable reading
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # Minimize buffer to get latest frame
        self.cap.set(cv2.CAP_PROP_FPS, 30)  # Set to 30 FPS
        
        # Warm up camera - read and discard first few frames
        # (First frames are often corrupted or old)
        for _ in range(5):
            self.cap.grab()

    def read(self):
        """
        Read frame from camera with buffer clearing
        """
        # Clear old frames from buffer by grabbing multiple times
        # This ensures we get the latest frame, not buffered old frames
        for _ in range(2):
            self.cap.grab()
        
        # Now retrieve the actual latest frame
        ret, frame = self.cap.retrieve()
        
        return ret, frame

    def release(self):
        """Release camera resource"""
        if self.cap:
            self.cap.release()
