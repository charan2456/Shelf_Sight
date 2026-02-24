import cv2
import numpy as np
import io
from PIL import Image

def bytes_to_numpy(image_bytes: bytes) -> np.ndarray:
    """
    Converts raw image bytes to a numpy array for OpenCV processing.
    Ensures RGB format.
    """
    image = Image.open(io.BytesIO(image_bytes))
    if image.mode != "RGB":
        image = image.convert("RGB")
    return cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)

def draw_detections(image: np.ndarray, detections: list) -> np.ndarray:
    """
    Utility to draw bounding boxes and labels for debugging/visual verification.
    """
    annotated = image.copy()
    for det in detections:
        x1, y1, x2, y2 = map(int, det["bbox"])
        conf = det["confidence"]
        label = f"{det['class_name']} {conf:.2f}"
        
        cv2.rectangle(annotated, (x1, y1), (x2, y2), (0, 255, 0), 2)
        cv2.putText(annotated, label, (x1, y1 - 10), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
    return annotated
