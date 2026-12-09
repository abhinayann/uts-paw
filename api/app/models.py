from datetime import datetime
from decimal import Decimal

from sqlalchemy import CheckConstraint, ForeignKey, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Kategori(Base):
    __tablename__ = "kategori"

    id: Mapped[int] = mapped_column(primary_key=True)
    nama: Mapped[str] = mapped_column(String(20), unique=True)

    item: Mapped[list["Item"]] = relationship(back_populates="kategori")


class Item(Base):
    __tablename__ = "item"
    __table_args__ = (
        CheckConstraint("tahun_rilis BETWEEN 1888 AND 2100", name="cek_tahun_rilis"),
        CheckConstraint("rating BETWEEN 0 AND 10", name="cek_rating"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    judul: Mapped[str] = mapped_column(String(200))
    kategori_id: Mapped[int] = mapped_column(ForeignKey("kategori.id", ondelete="RESTRICT"))
    sutradara: Mapped[str | None] = mapped_column(String(200))
    tahun_rilis: Mapped[int | None]
    rating: Mapped[Decimal | None] = mapped_column(Numeric(3, 1))
    dibuat_pada: Mapped[datetime] = mapped_column(server_default=func.now())

    kategori: Mapped[Kategori] = relationship(back_populates="item")