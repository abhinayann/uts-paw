import json
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import engine
from app.models import Item, Kategori

BERKAS_JSON = Path(__file__).parent.parent / "app" / "public" / "data" / "koleksi.json"

with Session(engine) as db:
    for nama in ["Film", "Serial"]:
        if db.scalar(select(Kategori).where(Kategori.nama == nama)) is None:
            db.add(Kategori(nama=nama))
    db.commit()

    if db.scalar(select(Item).limit(1)) is not None:
        print("Tabel item sudah berisi data, seed dilewati.")
    else:
        kategori = {k.nama: k.id for k in db.scalars(select(Kategori))}
        data = json.loads(BERKAS_JSON.read_text(encoding="utf-8"))
        for d in data:
            db.add(Item(
                judul=d["judul"],
                kategori_id=kategori[d["kategori"]],
                sutradara=d.get("sutradara"),
                tahun_rilis=d.get("tahunRilis"),
                rating=d.get("rating"),
            ))
        db.commit()
        print(f"{len(data)} item dari koleksi.json berhasil dimasukkan.")