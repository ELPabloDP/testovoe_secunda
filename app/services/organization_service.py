from uuid import UUID
from typing import List, Optional
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import select, or_, text
from geoalchemy2.functions import ST_DWithin, ST_MakePoint, ST_MakeEnvelope, ST_Within

from app.models.organization import Organization, OrganizationPhone
from app.models.building import Building
from app.models.activity import Activity
from app.schemas.organization import OrganizationCreate


class OrganizationService:
    
    @staticmethod
    def get_all(db: Session, skip: int = 0, limit: int = 100) -> List[Organization]:
        """Get all organizations with pagination"""
        return db.query(Organization).offset(skip).limit(limit).all()
    
    @staticmethod
    def get_by_id(db: Session, org_id: UUID) -> Optional[Organization]:
        """Get organization by ID with all relations"""
        return db.query(Organization).options(
            joinedload(Organization.building),
            joinedload(Organization.phones),
            joinedload(Organization.activities)
        ).filter(Organization.id == org_id).first()
    
    @staticmethod
    def get_by_building(db: Session, building_id: UUID) -> List[Organization]:
        """Get all organizations in a specific building"""
        return db.query(Organization).options(
            joinedload(Organization.phones),
            joinedload(Organization.activities)
        ).filter(Organization.building_id == building_id).all()
    
    @staticmethod
    def get_by_activity(db: Session, activity_id: UUID) -> List[Organization]:
        """Get organizations by activity including all child activities"""
        # Рекурсивный запрос для обхода дерева деятельностей
        # Находит все дочерние виды деятельности автоматически
        cte = text("""
            WITH RECURSIVE activity_tree AS (
                SELECT id FROM activities WHERE id = :activity_id
                UNION ALL
                SELECT a.id FROM activities a
                INNER JOIN activity_tree at ON a.parent_id = at.id
            )
            SELECT DISTINCT o.id
            FROM organizations o
            JOIN organization_activities oa ON o.id = oa.organization_id
            WHERE oa.activity_id IN (SELECT id FROM activity_tree)
        """)
        
        result = db.execute(cte, {"activity_id": str(activity_id)})
        org_ids = [row[0] for row in result]

        if not org_ids:
            return []
        
        # Подгружаем все связи сразу чтобы избежать N+1 проблемы
        return db.query(Organization).options(
            joinedload(Organization.building),
            joinedload(Organization.phones),
            joinedload(Organization.activities)
        ).filter(Organization.id.in_(org_ids)).all()
    
    @staticmethod
    def search_by_name(db: Session, name: str) -> List[Organization]:
        """Search organizations by name (case-insensitive)"""
        return db.query(Organization).options(
            joinedload(Organization.building),
            joinedload(Organization.phones),
            joinedload(Organization.activities)
        ).filter(Organization.name.ilike(f"%{name}%")).all()
    
    @staticmethod
    def get_by_location_radius(
        db: Session,
        latitude: float,
        longitude: float,
        radius_meters: float
    ) -> List[Organization]:
        """Get organizations within radius from a point using PostGIS"""
        # PostGIS ожидает lon, lat (не наоборот!)
        point = ST_MakePoint(longitude, latitude)
        
        orgs = db.query(Organization).join(Building).filter(
            ST_DWithin(Building.location, point, radius_meters)
        ).options(
            joinedload(Organization.building),
            joinedload(Organization.phones),
            joinedload(Organization.activities)
        ).all()

        return orgs
    
    @staticmethod
    def get_by_location_bbox(
        db: Session,
        min_lat: float,
        min_lon: float,
        max_lat: float,
        max_lon: float
    ) -> List[Organization]:
        """
        Get organizations within a bounding box (rectangle).
        Uses PostGIS ST_Within for spatial query.
        """
        bbox = ST_MakeEnvelope(min_lon, min_lat, max_lon, max_lat, 4326)
        
        orgs = db.query(Organization).join(Building).filter(
            ST_Within(Building.location, bbox)
        ).options(
            joinedload(Organization.building),
            joinedload(Organization.phones),
            joinedload(Organization.activities)
        ).all()
        
        return orgs
    
    @staticmethod
    def create(db: Session, org_data: OrganizationCreate) -> Organization:
        """Create a new organization with phones and activities"""
        org = Organization(
            name=org_data.name,
            building_id=org_data.building_id
        )
        db.add(org)
        db.flush()  # нужен ID для связанных таблиц
        
        # добавляем телефоны
        for phone in org_data.phone_numbers:
            phone_obj = OrganizationPhone(
                organization_id=org.id,
                phone_number=phone
            )
            db.add(phone_obj)
        
        # привязываем виды деятельности
        activities = db.query(Activity).filter(
            Activity.id.in_(org_data.activity_ids)
        ).all()
        org.activities = activities
        
        db.commit()
        db.refresh(org)
        
        return org
