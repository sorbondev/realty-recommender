"""Начальная схема БД: пользователи, объекты, история, избранное, предпочтения.

Revision ID: 0001_initial
Revises:
"""
from alembic import op
import sqlalchemy as sa

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "users",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("email", sa.String(120), nullable=False, unique=True),
        sa.Column("created_at", sa.DateTime),
    )
    op.create_table(
        "properties",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("description", sa.Text),
        sa.Column("deal_type", sa.String(20)),
        sa.Column("property_type", sa.String(30)),
        sa.Column("price", sa.Float, nullable=False),
        sa.Column("rooms", sa.Integer),
        sa.Column("area", sa.Float),
        sa.Column("floor", sa.Integer),
        sa.Column("city", sa.String(80)),
        sa.Column("address", sa.String(255)),
        sa.Column("latitude", sa.Float, nullable=False),
        sa.Column("longitude", sa.Float, nullable=False),
        sa.Column("metro", sa.String(80)),
        sa.Column("is_active", sa.Boolean),
        sa.Column("created_at", sa.DateTime),
    )
    op.create_table(
        "view_history",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id", ondelete="CASCADE")),
        sa.Column("property_id", sa.Integer, sa.ForeignKey("properties.id", ondelete="CASCADE")),
        sa.Column("weight", sa.Float),
        sa.Column("viewed_at", sa.DateTime),
    )
    op.create_table(
        "favorites",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id", ondelete="CASCADE")),
        sa.Column("property_id", sa.Integer, sa.ForeignKey("properties.id", ondelete="CASCADE")),
        sa.Column("created_at", sa.DateTime),
        sa.UniqueConstraint("user_id", "property_id", name="uix_user_property"),
    )
    op.create_table(
        "user_preferences",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id", ondelete="CASCADE"), unique=True),
        sa.Column("deal_type", sa.String(20)),
        sa.Column("property_type", sa.String(30)),
        sa.Column("price_min", sa.Float),
        sa.Column("price_max", sa.Float),
        sa.Column("rooms", sa.Integer),
        sa.Column("city", sa.String(80)),
        sa.Column("center_lat", sa.Float),
        sa.Column("center_lon", sa.Float),
        sa.Column("radius_km", sa.Float),
    )


def downgrade():
    for t in ["user_preferences", "favorites", "view_history", "properties", "users"]:
        op.drop_table(t)
