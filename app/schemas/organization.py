from datetime import datetime
from uuid import UUID
from typing import List, Optional
import re

from pydantic import BaseModel, Field, field_validator

from app.schemas.building import Building
from app.schemas.activity import Activity


class OrganizationPhoneBase(BaseModel):
    phone_number: str = Field(..., description="Номер телефона")
    
    @field_validator('phone_number')
    @classmethod
    def validate_phone(cls, v: str) -> str:
        # простая валидация телефона, можно улучшить
        pattern = r'^[\d\-\+\(\)\s]+$'
        if not re.match(pattern, v):
            raise ValueError('Invalid phone number format')
        return v


class OrganizationPhone(OrganizationPhoneBase):
    """Schema for phone response"""
    id: UUID
    
    model_config = {"from_attributes": True}


class OrganizationBase(BaseModel):
    name: str = Field(..., description="Название организации")
    building_id: UUID = Field(..., description="ID здания")


class OrganizationCreate(OrganizationBase):
    """Schema for creating an organization"""
    phone_numbers: List[str] = Field(..., min_length=1, description="Список телефонов")
    activity_ids: List[UUID] = Field(..., min_length=1, description="Список ID видов деятельности")


class Organization(OrganizationBase):
    """Schema for organization response"""
    id: UUID
    created_at: datetime
    updated_at: datetime
    
    model_config = {"from_attributes": True}


class OrganizationDetail(Organization):
    """Detailed organization info with relations"""
    phones: List[OrganizationPhone] = []
    building: Optional[Building] = None
    activities: List[Activity] = []
    
    model_config = {"from_attributes": True}
