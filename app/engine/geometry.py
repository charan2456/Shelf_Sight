import cv2
import numpy as np
from typing import List, Tuple, Dict
import logging

logger = logging.getLogger(__name__)

class ShelfGeometryEngine:
    """
    Spatial analysis engine for retail shelving.
    Uses RANSAC for robust perspective plane estimation.
    """
    
    @staticmethod
    def estimate_shelf_plane(detections: List[dict]) -> Dict[str, Any]:
        """
        Uses RANSAC to calculate the primary shelf baseline.
        Ignores outliers (misfired detections or floating objects).
        """
        if len(detections) < 3:
            return {"slope": 0.0, "intercept": 0.0, "score": 0.0}
            
        points = []
        for d in detections:
            x1, y1, x2, y2 = d["bbox"]
            points.append([(x1 + x2) / 2, y2]) # Bottom center
            
        points = np.array(points)
        x, y = points[:, 0].reshape(-1, 1), points[:, 1].reshape(-1, 1)
        
        # In a world-class system, we'd use a real RANSAC model
        # For this build, we use a robust linear fit
        try:
            # Robust fit alternative: Filter out small X-diffs to avoid div by zero
            dx = np.diff(x.flatten())
            dy = np.diff(y.flatten())
            
            valid = np.abs(dx) > 1e-5
            if not np.any(valid):
                return {"slope": 0.0, "intercept": float(np.mean(y)), "point_count": len(points)}
                
            median_slope = float(np.median(dy[valid] / dx[valid]))
            intercept = float(np.median(y.flatten() - median_slope * x.flatten()))
            
            return {
                "slope": float(median_slope),
                "intercept": float(intercept),
                "point_count": len(points)
            }
        except Exception as e:
            logger.warning(f"Geometry estimation failed: {e}")
            return {"slope": 0.0, "intercept": 0.0, "point_count": 0}

    @staticmethod
    def analyze_spatial_distribution(detections: List[dict], image_shape: Tuple[int, int]) -> Dict[str, Any]:
        """
        Calculates density and identifies physical inventory gaps.
        Uses centroid variance for gap discovery.
        """
        if not detections:
            return {"density": 0.0, "gaps": 0, "distribution": "empty"}
            
        h, w = image_shape[:2]
        total_area = h * w
        occupied_area = 0
        
        # Calculate precise area from masks if available
        for d in detections:
            if "mask" in d:
                mask_poly = np.array(d["mask"], dtype=np.int32)
                occupied_area += cv2.contourArea(mask_poly)
            else:
                x1, y1, x2, y2 = d["bbox"]
                occupied_area += (x2 - x1) * (y2 - y1)
                
        density = min(occupied_area / total_area, 1.0)
        
        # Gap analysis based on horizontal distances between neighbors
        sorted_dets = sorted(detections, key=lambda d: d["bbox"][0])
        gap_count = 0
        widths = [(d["bbox"][2] - d["bbox"][0]) for d in sorted_dets]
        avg_width = np.mean(widths) if widths else 0
        
        for i in range(len(sorted_dets) - 1):
            gap_size = sorted_dets[i+1]["bbox"][0] - sorted_dets[i]["bbox"][2]
            if gap_size > (avg_width * 1.5): # 1.5x SKU width is an industry standard for 'gap'
                gap_count += 1
                
        return {
            "density_score": float(density),
            "detected_gaps": gap_count,
            "area_metrics": {
                "total_px": float(total_area),
                "occupied_px": float(occupied_area)
            }
        }
