from sqlalchemy import Column, Integer, String, Float, DateTime, JSON, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base
from datetime import datetime
import uuid

class AnalysisRecord(Base):
    __tablename__ = "analysis_records"

    id = Column(String, primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    filename = Column(String)
    timestamp = Column(DateTime, default=datetime.utcnow)
    sku_count = Column(Integer)
    density_score = Column(Float)
    gaps_detected = Column(Integer)
    
    # Store full results as JSON for flexibility
    raw_results = Column(JSON)
    spatial_data = Column(JSON)
    
    status = Column(String, default="completed") # processing, completed, failed
