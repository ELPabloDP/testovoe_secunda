from uuid import UUID
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.organization import Organization, OrganizationCreate, OrganizationDetail
from app.services.organization_service import OrganizationService

router = APIRouter()


@router.get("/", response_model=List[OrganizationDetail])
def get_organizations(
    building_id: Optional[UUID] = Query(None, description="Фильтр по зданию"),
    activity_id: Optional[UUID] = Query(None, description="Фильтр по виду деятельности (включая дочерние)"),
    name: Optional[str] = Query(None, description="Поиск по названию"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db)
):
    """
    Получить список организаций с фильтрацией:
    - По зданию (building_id)
    - По виду деятельности (activity_id) - включая все дочерние виды
    - По названию (name) - поиск по подстроке
    """
    # применяем фильтры если они есть
    if building_id:
        return OrganizationService.get_by_building(db, building_id)
    elif activity_id:
        return OrganizationService.get_by_activity(db, activity_id)
    elif name:
        return OrganizationService.search_by_name(db, name)
    else:
        return OrganizationService.get_all(db, skip, limit)


@router.get("/{organization_id}", response_model=OrganizationDetail)
def get_organization(
    organization_id: UUID,
    db: Session = Depends(get_db)
):
    """Получить информацию об организации по ID"""
    org = OrganizationService.get_by_id(db, organization_id)
    if not org:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization not found"
        )
    return org


@router.get("/by-location/radius", response_model=List[OrganizationDetail])
def get_organizations_by_radius(
    latitude: float = Query(..., ge=-90, le=90, description="Широта центральной точки"),
    longitude: float = Query(..., ge=-180, le=180, description="Долгота центральной точки"),
    radius: float = Query(..., gt=0, description="Радиус поиска в метрах"),
    db: Session = Depends(get_db)
):
    """Получить организации в заданном радиусе от точки (PostGIS)"""
    return OrganizationService.get_by_location_radius(
        db, latitude, longitude, radius
    )


@router.get("/by-location/bbox", response_model=List[OrganizationDetail])
def get_organizations_by_bbox(
    min_lat: float = Query(..., ge=-90, le=90, description="Минимальная широта"),
    min_lon: float = Query(..., ge=-180, le=180, description="Минимальная долгота"),
    max_lat: float = Query(..., ge=-90, le=90, description="Максимальная широта"),
    max_lon: float = Query(..., ge=-180, le=180, description="Максимальная долгота"),
    db: Session = Depends(get_db)
):
    """Получить организации в прямоугольной области (bounding box)"""
    # проверяем что координаты корректные
    if min_lat >= max_lat or min_lon >= max_lon:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid bounding box coordinates"
        )
    
    return OrganizationService.get_by_location_bbox(
        db, min_lat, min_lon, max_lat, max_lon
    )


@router.post("/", response_model=OrganizationDetail, status_code=status.HTTP_201_CREATED)
def create_organization(
    org_data: OrganizationCreate,
    db: Session = Depends(get_db)
):
    """Создать новую организацию"""
    try:
        org = OrganizationService.create(db, org_data)
        return OrganizationService.get_by_id(db, org.id)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
