"""create tables

Revision ID: 0001
Revises: 
Create Date: 2026-12-09 20:18:08.428260
"""
from alembic import op
import sqlalchemy as sa


revision = '0001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table('organizations',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('name', sa.String(length=120), nullable=False),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('name')
    )
    op.create_table('teams',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('organization_id', sa.Integer(), nullable=False),
    sa.Column('name', sa.String(length=120), nullable=False),
    sa.ForeignKeyConstraint(['organization_id'], ['organizations.id'], ),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('id', 'organization_id', name='uq_teams_id_organization'),
    sa.UniqueConstraint('organization_id', 'name')
    )
    op.create_index(op.f('ix_teams_organization_id'), 'teams', ['organization_id'], unique=False)
    op.create_table('users',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('email', sa.String(length=254), nullable=False),
    sa.Column('full_name', sa.String(length=120), nullable=False),
    sa.Column('password_hash', sa.String(length=100), nullable=False),
    sa.Column('role', sa.String(length=16), nullable=False),
    sa.Column('organization_id', sa.Integer(), nullable=False),
    sa.Column('team_id', sa.Integer(), nullable=True),
    sa.CheckConstraint("(role = 'hr' AND team_id IS NULL) OR (role = 'employee' AND team_id IS NOT NULL)", name='ck_users_only_employees_have_a_team'),
    sa.CheckConstraint("role IN ('employee', 'hr')", name='ck_users_role_is_known'),
    sa.ForeignKeyConstraint(['organization_id'], ['organizations.id'], ),
    sa.ForeignKeyConstraint(['team_id', 'organization_id'], ['teams.id', 'teams.organization_id'], name='fk_users_team_in_same_organization'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('email')
    )
    op.create_index(op.f('ix_users_organization_id'), 'users', ['organization_id'], unique=False)
    op.create_index(op.f('ix_users_team_id'), 'users', ['team_id'], unique=False)
    op.create_table('checkins',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('user_id', sa.Integer(), nullable=False),
    sa.Column('status', sa.String(length=16), nullable=False),
    sa.Column('connected', sa.SmallInteger(), nullable=True),
    sa.Column('supported', sa.SmallInteger(), nullable=True),
    sa.Column('workload', sa.SmallInteger(), nullable=True),
    sa.Column('score', sa.Numeric(precision=4, scale=1), nullable=True),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('submitted_at', sa.DateTime(timezone=True), nullable=True),
    sa.CheckConstraint("(status = 'draft' AND score IS NULL AND submitted_at IS NULL) OR (status = 'submitted' AND connected IS NOT NULL AND supported IS NOT NULL AND workload IS NOT NULL AND score IS NOT NULL AND submitted_at IS NOT NULL)", name='ck_checkins_submitted_ones_are_complete'),
    sa.CheckConstraint("status IN ('draft', 'submitted')", name='ck_checkins_status_is_known'),
    sa.CheckConstraint('connected BETWEEN 0 AND 10', name='ck_checkins_connected_0_to_10'),
    sa.CheckConstraint('supported BETWEEN 0 AND 10', name='ck_checkins_supported_0_to_10'),
    sa.CheckConstraint('workload BETWEEN 0 AND 10', name='ck_checkins_workload_0_to_10'),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_checkins_user_submitted_at', 'checkins', ['user_id', 'submitted_at'], unique=False)
    op.create_index('uq_checkins_one_draft_per_user', 'checkins', ['user_id'], unique=True, postgresql_where=sa.text("status = 'draft'"))


def downgrade() -> None:
    op.drop_index('uq_checkins_one_draft_per_user', table_name='checkins', postgresql_where=sa.text("status = 'draft'"))
    op.drop_index('ix_checkins_user_submitted_at', table_name='checkins')
    op.drop_table('checkins')
    op.drop_index(op.f('ix_users_team_id'), table_name='users')
    op.drop_index(op.f('ix_users_organization_id'), table_name='users')
    op.drop_table('users')
    op.drop_index(op.f('ix_teams_organization_id'), table_name='teams')
    op.drop_table('teams')
    op.drop_table('organizations')
