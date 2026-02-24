from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.services.analysis import ShelfAnalysisService
from app.models.response import AnalysisResponse
from app.models.orm import AnalysisRecord
from typing import List
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/analyze", response_model=AnalysisResponse)
async def upload_and_analyze(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Endpoint for shelf image analysis.
    Implements detection, segmentation, and spatial metrics.
    """
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Invalid file type. Please upload an image.")
    
    try:
        contents = await file.read()
        service = ShelfAnalysisService(db)
        record = await service.process_analysis(contents, file.filename)
        
        # Mapping ORM to Response (Elite Pydantic v2 pattern)
        return AnalysisResponse(
            image_id=record.id,
            timestamp=record.timestamp,
            sku_count=record.sku_count,
            detections=record.raw_results,
            spatial_analysis={
                "total_visible_area_px": record.spatial_data["metrics"]["total_px"],
                "occupied_area_px": record.spatial_data["metrics"]["occupied_px"],
                "density_score": record.density_score,
                "shelf_line_slope": record.spatial_data["plane"]["slope"],
                "estimated_gaps": record.gaps_detected
            },
            metadata={"engine": "Shelf-YOLOv8-Tiled"}
        )
    except Exception as e:
        logger.error(f"API Error: {str(e)}")
        raise HTTPException(status_code=500, detail="An internal error occurred during analysis.")

@router.get("/history", response_model=List[AnalysisResponse])
async def get_analysis_history(db: Session = Depends(get_db)):
    """
    Retrieves the historical record of analyses.
    """
    records = db.query(AnalysisRecord).order_by(AnalysisRecord.timestamp.desc()).limit(20).all()
    # Simplified mapping for history (omitting deep detections for speed)
    return [
        AnalysisResponse(
            image_id=r.id,
            timestamp=r.timestamp,
            sku_count=r.sku_count,
            detections=[], # Hide detections in summary view
            spatial_analysis={
                "density_score": r.density_score,
                "estimated_gaps": r.gaps_detected,
                "total_visible_area_px": 0, "occupied_area_px": 0, "shelf_line_slope": 0
            }
        ) for r in records
    ]
