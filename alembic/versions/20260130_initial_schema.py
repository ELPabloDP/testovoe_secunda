"""initial schema

Revision ID: 001
Revises: 
Create Date: 2026-01-30 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import geoalchemy2
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '001'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Enable PostGIS extension
    op.execute('CREATE EXTENSION IF NOT EXISTS postgis')
    
    # Create buildings table
    op.create_table(
        'buildings',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('address', sa.String(), nullable=False),
        sa.Column('location', geoalchemy2.Geography(geometry_type='POINT', srid=4326), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
    )
    
    # Create index on location for spatial queries
    op.execute('CREATE INDEX IF NOT EXISTS idx_buildings_location ON buildings USING GIST (location)')
    op.create_index('ix_buildings_address', 'buildings', ['address'], unique=False)
    
    # Create activities table
    op.create_table(
        'activities',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('name', sa.String(), nullable=False, unique=True),
        sa.Column('parent_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('level', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['parent_id'], ['activities.id'], ),
        sa.CheckConstraint('level >= 1 AND level <= 3', name='check_activity_level'),
    )
    
    op.create_index('ix_activities_name', 'activities', ['name'])
    op.create_index('ix_activities_parent_id', 'activities', ['parent_id'])
    
    # Create organizations table
    op.create_table(
        'organizations',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('building_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['building_id'], ['buildings.id'], ),
    )
    
    op.create_index('ix_organizations_name', 'organizations', ['name'])
    op.create_index('ix_organizations_building_id', 'organizations', ['building_id'])
    
    # Create organization_phones table
    op.create_table(
        'organization_phones',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('organization_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('phone_number', sa.String(), nullable=False),
        sa.ForeignKeyConstraint(['organization_id'], ['organizations.id'], ),
    )
    
    op.create_index('ix_organization_phones_organization_id', 'organization_phones', ['organization_id'])
    
    # Create organization_activities association table
    op.create_table(
        'organization_activities',
        sa.Column('organization_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('activity_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.ForeignKeyConstraint(['activity_id'], ['activities.id'], ),
        sa.ForeignKeyConstraint(['organization_id'], ['organizations.id'], ),
        sa.PrimaryKeyConstraint('organization_id', 'activity_id')
    )


def downgrade() -> None:
    op.drop_table('organization_activities')
    op.drop_table('organization_phones')
    op.drop_table('organizations')
    op.drop_table('activities')
    op.drop_table('buildings')
    op.execute('DROP EXTENSION IF EXISTS postgis')
