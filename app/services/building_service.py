from uuid import UUID
from typing import List, Optional
from sqlalchemy.orm import Session
from geoalchemy2.elements import WKTElement

from app.models.building import Building
from app.schemas.building import BuildingCreate


class BuildingService:
    
    @staticmethod
    def get_all(db: Session, skip: int = 0, limit: int = 100) -> List[Building]:
        """Get all buildings with pagination"""
        return db.query(Building).offset(skip).limit(limit).all()
    
    @staticmethod
    def get_by_id(db: Session, building_id: UUID) -> Optional[Building]:
        """Get building by ID"""
        return db.query(Building).filter(Building.id == building_id).first()
    
    @staticmethod
    def create(db: Session, building_data: BuildingCreate) -> Building:
        """Create a new building"""
        # Create PostGIS point from lat/lon
        location = WKTElement(
            f'POINT({building_data.longitude} {building_data.latitude})',
            srid=4326
        )
        
        building = Building(
            address=building_data.address,
            location=location
        )
        
        db.add(building)
        db.commit()
        db.refresh(building)
        
        return building
