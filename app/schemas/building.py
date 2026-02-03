from datetime import datetime
from uuid import UUID
from typing import Optional

from pydantic import BaseModel, Field, field_validator


class BuildingBase(BaseModel):
    address: str = Field(..., description="Адрес здания")
    latitude: float = Field(..., ge=-90, le=90, description="Широта")
    longitude: float = Field(..., ge=-180, le=180, description="Долгота")


class BuildingCreate(BuildingBase):
    """Schema for creating a building"""
    pass


class Building(BuildingBase):
    """Schema for building response"""
    id: UUID
    created_at: datetime
    updated_at: datetime
    
    model_config = {"from_attributes": True}


class BuildingDetail(Building):
    """Detailed building info with organizations count"""
    organizations_count: Optional[int] = 0
