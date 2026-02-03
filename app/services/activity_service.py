from uuid import UUID
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.models.activity import Activity
from app.schemas.activity import ActivityCreate, ActivityTree


class ActivityService:
    
    @staticmethod
    def get_all(db: Session) -> List[Activity]:
        """Get all activities"""
        return db.query(Activity).all()
    
    @staticmethod
    def get_by_id(db: Session, activity_id: UUID) -> Optional[Activity]:
        """Get activity by ID"""
        return db.query(Activity).filter(Activity.id == activity_id).first()
    
    @staticmethod
    def get_tree(db: Session) -> List[ActivityTree]:
        """Get activities as a tree structure"""
        # Get all activities
        activities = db.query(Activity).all()
        
        # Build tree
        activity_map = {act.id: act for act in activities}
        roots = []
        
        for activity in activities:
            if activity.parent_id is None:
                roots.append(activity)
        
        def build_tree(activity: Activity) -> ActivityTree:
            children = [
                build_tree(child)
                for child in activities
                if child.parent_id == activity.id
            ]
            return ActivityTree(
                id=activity.id,
                name=activity.name,
                parent_id=activity.parent_id,
                level=activity.level,
                created_at=activity.created_at,
                updated_at=activity.updated_at,
                children=children
            )
        
        return [build_tree(root) for root in roots]




    #специальный отдельный запрос рекурсивный тк у нас етсь вложеность в структуре направления деятельности компаний    
    @staticmethod
    def get_descendants(db: Session, activity_id: UUID) -> List[Activity]:
        """
        Get all descendant activities using recursive CTE.
        """
        cte = text("""
            WITH RECURSIVE activity_tree AS (
                SELECT id, name, parent_id, level
                FROM activities
                WHERE id = :activity_id
                UNION ALL
                SELECT a.id, a.name, a.parent_id, a.level
                FROM activities a
                INNER JOIN activity_tree at ON a.parent_id = at.id
            )
            SELECT id FROM activity_tree WHERE id != :activity_id
        """)
        
        result = db.execute(cte, {"activity_id": str(activity_id)})
        activity_ids = [row[0] for row in result]
        
        if not activity_ids:
            return []
        
        return db.query(Activity).filter(Activity.id.in_(activity_ids)).all()
    
    @staticmethod
    def create(db: Session, activity_data: ActivityCreate) -> Activity:
        """Create a new activity"""
        # Determine level
        level = 1
        if activity_data.parent_id:
            parent = db.query(Activity).filter(
                Activity.id == activity_data.parent_id
            ).first()
            if not parent:
                raise ValueError("Parent activity not found")
            level = parent.level + 1
            if level > 3:
                raise ValueError("Maximum nesting level (3) exceeded")
        
        activity = Activity(
            name=activity_data.name,
            parent_id=activity_data.parent_id,
            level=level
        )
        
        db.add(activity)
        db.commit()
        db.refresh(activity)
        
        return activity
