from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai import SaranIn, SaranItem, minta_saran
from app.database import get_db
from app.models import Item, Kategori

app = FastAPI(title="API CineList")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# Bentuk data sama dengan yang dipakai website UTS (judul, kategori, sutradara, tahunRilis, rating)
class ItemIn(BaseModel):
    judul: str = Field(min_length=1, max_length=200, examples=["Oppenheimer"])
    kategori: str = Field(examples=["Film"])
    sutradara: str | None = Field(default=None, max_length=200, examples=["Christopher Nolan"])
    tahunRilis: int | None = Field(default=None, ge=1888, le=2100, examples=[2023])
    rating: float | None = Field(default=None, ge=0, le=10, examples=[8.4])


class ItemOut(BaseModel):
    id: int
    judul: str
    kategori: str
    sutradara: str | None
    tahunRilis: int | None
    rating: float | None


def ke_output(item: Item) -> ItemOut:
    return ItemOut(
        id=item.id,
        judul=item.judul,
        kategori=item.kategori.nama,
        sutradara=item.sutradara,
        tahunRilis=item.tahun_rilis,
        rating=float(item.rating) if item.rating is not None else None,
    )


def cari_kategori(db: Session, nama: str) -> Kategori:
    kategori = db.scalar(select(Kategori).where(Kategori.nama == nama))
    if kategori is None:
        raise HTTPException(status_code=400, detail=f"Kategori {nama} tidak dikenal (pilih Film atau Serial)")
    return kategori


def cari_item(db: Session, item_id: int) -> Item:
    item = db.get(Item, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail=f"Item dengan id {item_id} tidak ditemukan")
    return item


@app.get("/")
def beranda():
    return {"pesan": "API CineList berjalan"}


@app.get("/kategori")
def daftar_kategori(db: Session = Depends(get_db)):
    return [{"id": k.id, "nama": k.nama} for k in db.scalars(select(Kategori).order_by(Kategori.id))]


@app.get("/item", response_model=list[ItemOut])
def daftar_item(db: Session = Depends(get_db)):
    return [ke_output(i) for i in db.scalars(select(Item).order_by(Item.id))]


@app.get("/item/{item_id}", response_model=ItemOut)
def detail_item(item_id: int, db: Session = Depends(get_db)):
    return ke_output(cari_item(db, item_id))


@app.post("/item", response_model=ItemOut, status_code=201)
def tambah_item(data: ItemIn, db: Session = Depends(get_db)):
    kategori = cari_kategori(db, data.kategori)
    item = Item(
        judul=data.judul.strip(),
        kategori_id=kategori.id,
        sutradara=data.sutradara,
        tahun_rilis=data.tahunRilis,
        rating=data.rating,
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return ke_output(item)


@app.put("/item/{item_id}", response_model=ItemOut)
def ubah_item(item_id: int, data: ItemIn, db: Session = Depends(get_db)):
    item = cari_item(db, item_id)
    item.judul = data.judul.strip()
    item.kategori_id = cari_kategori(db, data.kategori).id
    item.sutradara = data.sutradara
    item.tahun_rilis = data.tahunRilis
    item.rating = data.rating
    db.commit()
    db.refresh(item)
    return ke_output(item)


@app.delete("/item/{item_id}", status_code=204)
def hapus_item(item_id: int, db: Session = Depends(get_db)):
    item = cari_item(db, item_id)
    db.delete(item)
    db.commit()



# Tugas 4: saran AI untuk mengisi kategori, sutradara, dan tahun rilis dari judul
@app.post("/ai/saran-item", response_model=SaranItem)
async def saran_item(data: SaranIn):
    return await minta_saran(data.judul.strip())