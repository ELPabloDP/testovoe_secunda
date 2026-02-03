from uuid import UUID
from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.activity import Activity, ActivityCreate, ActivityTree
from app.services.activity_service import ActivityService

router = APIRouter()


@router.get("/", response_model=List[Activity])
def get_activities(
    db: Session = Depends(get_db)
):
    """Получить список всех видов деятельности"""
    return ActivityService.get_all(db)


@router.get("/tree", response_model=List[ActivityTree])
def get_activities_tree(
    db: Session = Depends(get_db)
):
    """Получить дерево видов деятельности"""
    return ActivityService.get_tree(db)


@router.get("/{activity_id}", response_model=Activity)
def get_activity(
    activity_id: UUID,
    db: Session = Depends(get_db)
):
    """Получить информацию о виде деятельности по ID"""
    activity = ActivityService.get_by_id(db, activity_id)
    if not activity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Activity not found"
        )
    return activity


@router.get("/{activity_id}/descendants", response_model=List[Activity])
def get_activity_descendants(
    activity_id: UUID,
    db: Session = Depends(get_db)
):
    """Получить все дочерние виды деятельности"""
    activity = ActivityService.get_by_id(db, activity_id)
    if not activity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Activity not found"
        )
    return ActivityService.get_descendants(db, activity_id)


@router.post("/", response_model=Activity, status_code=status.HTTP_201_CREATED)
def create_activity(
    activity_data: ActivityCreate,
    db: Session = Depends(get_db)
):
    """Создать новый вид деятельности"""
    try:
        return ActivityService.create(db, activity_data)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
