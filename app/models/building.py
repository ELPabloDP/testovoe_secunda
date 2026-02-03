import uuid
from datetime import datetime

from sqlalchemy import Column, String, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from geoalchemy2 import Geography
from geoalchemy2.shape import to_shape

from app.database import Base


class Building(Base):
    __tablename__ = "buildings"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    address = Column(String, nullable=False, index=True)
    # Используем PostGIS для хранения координат - эффективнее для геопоиска



    location = Column(Geography(geometry_type='POINT', srid=4326), nullable=False)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    organizations = relationship("Organization", back_populates="building")


    
    @property
    def latitude(self) -> float:
        """Извлекает широту из Geography поля"""
        if self.location is not None:
            point = to_shape(self.location)
            return point.y
        return 0.0

    
    @property
    def longitude(self) -> float:
        """Извлекает долготу из Geography поля"""
        if self.location is not None:
            point = to_shape(self.location)
            return point.x
        return 0.0
        
    
    def __repr__(self):
        return f"<Building(id={self.id}, address='{self.address}')>"
