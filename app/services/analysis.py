import logging
from typing import BinaryIO
from sqlalchemy.orm import Session
from app.engine.detector import ShelfDetector
from app.engine.geometry import ShelfGeometryEngine
from app.models.orm import AnalysisRecord
from app.utils.image import bytes_to_numpy
import uuid

logger = logging.getLogger(__name__)

class ShelfAnalysisService:
    """
    Orchestrates the analysis pipeline: Detection -> Geometry -> Persistence.
    """
    def __init__(self, db: Session):
        self.db = db
        self.detector = ShelfDetector()
        self.geometry = ShelfGeometryEngine()

    async def process_analysis(self, image_bytes: bytes, filename: str) -> AnalysisRecord:
        """
        Executes the full automated analysis pipeline.
        """
        try:
            # 1. Preprocessing
            image_np = bytes_to_numpy(image_bytes)
            h, w = image_np.shape[:2]
            
            # 2. Automated Inference (Tiled + Segmented)
            detections = self.detector.run_elite_inference(image_np)
            
            # 3. Spatial & Geometry Analysis
            geo_stats = self.geometry.estimate_shelf_plane(detections)
            spatial_stats = self.geometry.analyze_spatial_distribution(detections, (h, w))
            
            # 4. Prepare Persistence Object
            record = AnalysisRecord(
                filename=filename,
                sku_count=len(detections),
                density_score=spatial_stats["density_score"],
                gaps_detected=spatial_stats["detected_gaps"],
                spatial_data={
                    "plane": geo_stats,
                    "metrics": spatial_stats["area_metrics"]
                },
                raw_results=detections,
                status="completed"
            )
            
            self.db.add(record)
            self.db.commit()
            self.db.refresh(record)
            
            logger.info(f"Analysis completed for {filename}. Record ID: {record.id}")
            return record
            
        except Exception as e:
            logger.error(f"Analysis pipeline failed: {str(e)}")
            # In a real system, we'd log this to Sentry
            raise e
