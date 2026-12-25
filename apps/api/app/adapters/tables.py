"""Table definitions. Alembic migrations create them; see alembic/versions."""

from datetime import date, time

from geoalchemy2 import Geography
from sqlalchemy import Boolean, Date, ForeignKey, Index, SmallInteger, Text, Time, text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Place(Base):
    __tablename__ = "places"

    id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), primary_key=True, server_default=text("gen_random_uuid()")
    )
    name: Mapped[str] = mapped_column(Text)
    kind: Mapped[str] = mapped_column(Text)  # pharmacy | urgent_care | clinic | er | asu
    location: Mapped[object] = mapped_column(Geography("POINT", srid=4326, spatial_index=False))
    area: Mapped[str] = mapped_column(Text)  # tempe | phoenix | mesa
    phone: Mapped[str | None] = mapped_column(Text)
    phone_source: Mapped[str | None] = mapped_column(Text)
    phone_verified_at: Mapped[date | None] = mapped_column(Date)
    osm_id: Mapped[str | None] = mapped_column(Text)
    npi: Mapped[str | None] = mapped_column(Text)
    source: Mapped[str] = mapped_column(Text)
    last_verified_at: Mapped[date] = mapped_column(Date)
    stale: Mapped[bool] = mapped_column(Boolean, server_default=text("false"))

    __table_args__ = (
        Index("places_location_gist", "location", postgresql_using="gist"),
        Index("places_area_kind", "area", "kind"),
    )


class PlaceHours(Base):
    __tablename__ = "place_hours"

    place_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), ForeignKey("places.id", ondelete="CASCADE"), primary_key=True
    )
    weekday: Mapped[int] = mapped_column(SmallInteger, primary_key=True)  # 0 = Monday
    opens: Mapped[time] = mapped_column(Time, primary_key=True)
    closes: Mapped[time] = mapped_column(Time)
    hand_verified: Mapped[bool] = mapped_column(Boolean, server_default=text("false"))
    source: Mapped[str] = mapped_column(Text)
    last_verified_at: Mapped[date] = mapped_column(Date)


class CareFactRow(Base):
    __tablename__ = "care_facts"

    key: Mapped[str] = mapped_column(Text, primary_key=True)
    value: Mapped[dict[str, object]] = mapped_column(JSONB)
    source_label: Mapped[str] = mapped_column(Text)
    source_url: Mapped[str] = mapped_column(Text)
    last_verified_at: Mapped[date] = mapped_column(Date)
    review_by: Mapped[date | None] = mapped_column(Date)
