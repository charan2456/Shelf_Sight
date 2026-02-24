import numpy as np
import cv2
from typing import List, Dict, Any, Optional
from ultralytics import YOLO
import logging
from app.core.config import settings

logger = logging.getLogger(__name__)

class ShelfDetector:
    """
    YOLOv8 implementation for retail object detection.
    Features: 
    - Instance Segmentation support for precise footprints.
    - Class-aware Tiled Inference pattern.
    - Batch-optimized merging logic.
    """
    def __init__(self, model_path: str = settings.DEFAULT_MODEL):
        logger.info(f"Loading Elite YOLO model: {model_path}")
        self.model = YOLO(model_path)
        self.conf = settings.CONFIDENCE_THRESHOLD
        self.tile_size = settings.TILE_SIZE
        self.tile_overlap = settings.TILE_OVERLAP

    def run_elite_inference(self, image: np.ndarray) -> List[Dict[str, Any]]:
        """
        Main entry point for elite inference. Automatically decides between 
        standard and tiled inference based on resolution.
        """
        h, w = image.shape[:2]
        if max(h, w) > 2000:
            logger.info("High-resolution image detected. Using tiled inference.")
            return self._detect_tiled(image)
        
        results = self.model(image, conf=self.conf, verbose=False)
        return self._parse_results(results[0])

    def _detect_tiled(self, image: np.ndarray) -> List[Dict[str, Any]]:
        h, w = image.shape[:2]
        stride = int(self.tile_size * (1 - self.tile_overlap))
        
        cumulative_detections = []
        
        for y in range(0, h, stride):
            for x in range(0, w, stride):
                y_end, x_end = min(y + self.tile_size, h), min(x + self.tile_size, w)
                y_start, x_start = max(0, y_end - self.tile_size), max(0, x_end - self.tile_size)
                
                tile = image[y_start:y_end, x_start:x_end]
                results = self.model(tile, conf=self.conf, verbose=False)
                
                # Offset detections back to global space
                tile_dets = self._parse_results(results[0], offset=(x_start, y_start))
                cumulative_detections.extend(tile_dets)
                
        return self._perform_global_nms(cumulative_detections)

    def _parse_results(self, result, offset=(0, 0)) -> List[Dict[str, Any]]:
        detections = []
        ox, oy = offset
        
        for i in range(len(result.boxes)):
            box = result.boxes[i]
            x1, y1, x2, y2 = box.xyxy[0].tolist()
            
            det = {
                "class_id": int(box.cls[0]),
                "class_name": self.model.names[int(box.cls[0])],
                "confidence": float(box.conf[0]),
                "bbox": [x1 + ox, y1 + oy, x2 + ox, y2 + oy]
            }
            
            # Handle segmentation masks if available (Elite feature)
            if result.masks is not None:
                # We store a simplified contour for the database/UI
                mask = result.masks.xy[i] # Current tile mask coordinates
                global_mask = mask + np.array([ox, oy])
                det["mask"] = global_mask.tolist()
                
            detections.append(det)
        return detections

    def _perform_global_nms(self, detections: List[Dict[str, Any]], iou_threshold: float = 0.45) -> List[Dict[str, Any]]:
        if not detections: return []
        
        boxes = [d["bbox"] for d in detections]
        scores = [d["confidence"] for d in detections]
        
        indices = cv2.dnn.NMSBoxes(boxes, scores, self.conf, iou_threshold)
        
        return [detections[i] for i in (indices.flatten() if len(indices) > 0 else [])]
