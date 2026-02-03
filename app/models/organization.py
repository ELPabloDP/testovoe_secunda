import uuid
from datetime import datetime

from sqlalchemy import Column, String, DateTime, ForeignKey, Table
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.database import Base


# Association table for many-to-many relationship
organization_activities = Table(
    'organization_activities',
    Base.metadata,
    Column('organization_id', UUID(as_uuid=True), ForeignKey('organizations.id'), primary_key=True),
    Column('activity_id', UUID(as_uuid=True), ForeignKey('activities.id'), primary_key=True)
)


class Organization(Base):
    __tablename__ = "organizations"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False, index=True)
    building_id = Column(UUID(as_uuid=True), ForeignKey("buildings.id"), nullable=False, index=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    building = relationship("Building", back_populates="organizations")
    phones = relationship("OrganizationPhone", back_populates="organization", cascade="all, delete-orphan")
    activities = relationship("Activity", secondary=organization_activities, backref="organizations")
    
    def __repr__(self):
        return f"<Organization(id={self.id}, name='{self.name}')>"


class OrganizationPhone(Base):
    __tablename__ = "organization_phones"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    organization_id = Column(UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False, index=True)
    phone_number = Column(String, nullable=False)
    
    # Relationship
    organization = relationship("Organization", back_populates="phones")
    
    def __repr__(self):
        return f"<OrganizationPhone(id={self.id}, phone='{self.phone_number}')>"


# For backwards compatibility
OrganizationActivity = organization_activities
