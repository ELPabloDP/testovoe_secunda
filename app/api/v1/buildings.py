from uuid import UUID
from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.building import Building, BuildingCreate, BuildingDetail
from app.services.building_service import BuildingService

router = APIRouter()


@router.get("/", response_model=List[Building])
def get_buildings(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db)
):
    """Получить список всех зданий"""
    return BuildingService.get_all(db, skip, limit)


@router.get("/{building_id}", response_model=Building)
def get_building(
    building_id: UUID,
    db: Session = Depends(get_db)
):
    """Получить информацию о здании по ID"""
    building = BuildingService.get_by_id(db, building_id)
    if not building:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Building not found"
        )
    return building


@router.post("/", response_model=Building, status_code=status.HTTP_201_CREATED)
def create_building(
    building_data: BuildingCreate,
    db: Session = Depends(get_db)
):
    """Создать новое здание"""
    return BuildingService.create(db, building_data)
