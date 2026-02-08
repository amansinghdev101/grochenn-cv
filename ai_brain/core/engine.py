# core/engine.py

import cv2
import time
from ai_brain.core.camera_manager import CameraManager
from ai_brain.core.model_manager import ModelManager
from ai_brain.utils.config import get_config

class AIEngine:
    def __init__(self):
        self.config = get_config()
        self.camera = CameraManager()
        self.model_manager = ModelManager()
        self.model_manager.load_model()

    def run(self):
        prev_time = 0
        conf_threshold = self.config.get('detection.confidence_threshold', 0.5)

        while True:
            ret, frame = self.camera.read()
            if not ret:
                break

            results = self.model_manager.predict(frame, conf_threshold)

            # Draw detections
            for r in results:
                for box in r.boxes:
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    cls = int(box.cls[0])
                    conf = float(box.conf[0])

                    label = f"{self.model_manager.model.names[cls]} {conf:.2f}"

                    cv2.rectangle(frame, (x1, y1), (x2, y2),
                                  (0, 255, 0), 2)
                    cv2.putText(frame, label, (x1, y1 - 5),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.6,
                                (0, 255, 0), 2)

            # FPS calculation
            curr_time = time.time()
            fps = 1 / (curr_time - prev_time) if prev_time else 0
            prev_time = curr_time

            cv2.putText(frame, f"FPS: {int(fps)}", (20, 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 1,
                        (0, 0, 255), 3)

            cv2.imshow("AI Model Test", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

        self.camera.release()
        cv2.destroyAllWindows()
