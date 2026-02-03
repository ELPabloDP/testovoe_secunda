from datetime import datetime
from uuid import UUID
from typing import Optional, List

from pydantic import BaseModel, Field


class ActivityBase(BaseModel):
    name: str = Field(..., description="Название вида деятельности")
    parent_id: Optional[UUID] = Field(None, description="ID родительской деятельности")


class ActivityCreate(ActivityBase):
    """Schema for creating an activity"""
    pass


class Activity(ActivityBase):
    """Schema for activity response"""
    id: UUID
    level: int = Field(..., ge=1, le=3, description="Уровень вложенности (1-3)")
    created_at: datetime
    updated_at: datetime
    
    model_config = {"from_attributes": True}


class ActivityTree(Activity):
    """Activity with children for tree view"""
    children: List['ActivityTree'] = []
    
    model_config = {"from_attributes": True}


# For recursive model
ActivityTree.model_rebuild()
