"""places, hours and care facts, with PostGIS

Revision ID: 0001
"""

import geoalchemy2
import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0001"
down_revision = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS postgis")
    op.create_table(
        "places",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=False),
            server_default=sa.text("gen_random_uuid()"),
            primary_key=True,
        ),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("kind", sa.Text(), nullable=False),
        sa.Column(
            "location",
            geoalchemy2.Geography("POINT", srid=4326, spatial_index=False),
            nullable=False,
        ),
        sa.Column("area", sa.Text(), nullable=False),
        sa.Column("phone", sa.Text()),
        sa.Column("phone_source", sa.Text()),
        sa.Column("phone_verified_at", sa.Date()),
        sa.Column("osm_id", sa.Text()),
        sa.Column("npi", sa.Text()),
        sa.Column("source", sa.Text(), nullable=False),
        sa.Column("last_verified_at", sa.Date(), nullable=False),
        sa.Column("stale", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.CheckConstraint(
            "kind in ('pharmacy','urgent_care','clinic','er','asu')", name="places_kind"
        ),
        sa.CheckConstraint("area in ('tempe','phoenix','mesa')", name="places_area"),
    )
    op.create_index("places_location_gist", "places", ["location"], postgresql_using="gist")
    op.create_index("places_area_kind", "places", ["area", "kind"])
    op.create_table(
        "place_hours",
        sa.Column(
            "place_id",
            postgresql.UUID(as_uuid=False),
            sa.ForeignKey("places.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column("weekday", sa.SmallInteger(), primary_key=True),
        sa.Column("opens", sa.Time(), primary_key=True),
        sa.Column("closes", sa.Time(), nullable=False),
        sa.Column("hand_verified", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.Column("source", sa.Text(), nullable=False),
        sa.Column("last_verified_at", sa.Date(), nullable=False),
        sa.CheckConstraint("weekday between 0 and 6", name="place_hours_weekday"),
    )
    op.create_table(
        "care_facts",
        sa.Column("key", sa.Text(), primary_key=True),
        sa.Column("value", postgresql.JSONB(), nullable=False),
        sa.Column("source_label", sa.Text(), nullable=False),
        sa.Column("source_url", sa.Text(), nullable=False),
        sa.Column("last_verified_at", sa.Date(), nullable=False),
        sa.Column("review_by", sa.Date()),
    )


def downgrade() -> None:
    op.drop_table("care_facts")
    op.drop_table("place_hours")
    op.drop_index("places_area_kind", table_name="places")
    op.drop_index("places_location_gist", table_name="places")
    op.drop_table("places")
