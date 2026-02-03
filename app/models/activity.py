import uuid
from datetime import datetime

from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.database import Base


class Activity(Base):
    __tablename__ = "activities"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False, unique=True, index=True)
    parent_id = Column(UUID(as_uuid=True), ForeignKey("activities.id"), nullable=True, index=True)
    level = Column(Integer, nullable=False, default=1)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Self-referential relationship for tree structure
    parent = relationship("Activity", remote_side=[id], backref="children")
    
    # Constraint: max 3 levels
    __table_args__ = (
        CheckConstraint('level >= 1 AND level <= 3', name='check_activity_level'),
    )
    
    def __repr__(self):
        return f"<Activity(id={self.id}, name='{self.name}', level={self.level})>"
