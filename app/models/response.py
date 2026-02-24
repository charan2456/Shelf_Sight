from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, ConfigDict

class BoundingBox(BaseModel):
    x_min: float = Field(..., description="Minimum X coordinate (top-left)")
    y_min: float = Field(..., description="Minimum Y coordinate (top-left)")
    x_max: float = Field(..., description="Maximum X coordinate (bottom-right)")
    y_max: float = Field(..., description="Maximum Y coordinate (bottom-right)")
    
    @property
    def area(self) -> float:
        return (self.x_max - self.x_min) * (self.y_max - self.y_min)

class SKUDetection(BaseModel):
    class_id: int
    class_name: str
    confidence: float
    bbox: BoundingBox
    tile_id: Optional[str] = None

class SpatialMetrics(BaseModel):
    total_visible_area_px: float
    occupied_area_px: float
    density_score: float = Field(..., ge=0, le=1)
    shelf_line_slope: float
    estimated_gaps: int

class AnalysisResponse(BaseModel):
    model_config = ConfigDict(protected_namespaces=())
    
    image_id: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    sku_count: int
    detections: List[SKUDetection]
    spatial_analysis: SpatialMetrics
    metadata: Dict[str, Any] = {}
