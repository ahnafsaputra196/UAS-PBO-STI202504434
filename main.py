"""REST API Perpustakaan: CRUD berbasis OOP dengan FastAPI dan SQLite."""
import os
import socket
import sqlite3
from abc import ABC, abstractmethod
from contextlib import closing
from pathlib import Path

from fastapi import APIRouter, FastAPI, HTTPException
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import FileResponse, RedirectResponse
from pydantic import BaseModel, Field


# ---------- Model (validasi data) ----------
class BukuInput(BaseModel):
    judul: str = Field(min_length=1)
    penulis: str = Field(min_length=1)
    tahun: int = Field(ge=1000, le=2100)
    stok: int = Field(ge=0)


class Buku(BukuInput):          # Inheritance: mewarisi BukuInput
    id: int


# ---------- Abstraction: kontrak operasi CRUD ----------
class Repository(ABC):
    @abstractmethod
    def create(self, data: BukuInput) -> Buku: ...

    @abstractmethod
    def get_all(self) -> list[Buku]: ...

    @abstractmethod
    def get_by_id(self, id: int) -> Buku | None: ...

    @abstractmethod
    def update(self, id: int, data: BukuInput) -> Buku | None: ...

    @abstractmethod
    def delete(self, id: int) -> bool: ...


# ---------- Implementasi penyimpanan SQLite ----------
class SQLiteBukuRepository(Repository):
    def __init__(self, db_path: str = "perpustakaan.db"):
        self.__db_path = db_path        # Encapsulation: atribut privat
        self.__execute(
            """CREATE TABLE IF NOT EXISTS buku (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                judul TEXT NOT NULL,
                penulis TEXT NOT NULL,
                tahun INTEGER NOT NULL,
                stok INTEGER NOT NULL)"""
        )

    def __execute(self, sql: str, params: tuple = ()):
        with closing(sqlite3.connect(self.__db_path)) as conn:
            conn.row_factory = sqlite3.Row
            with conn:                  # commit otomatis
                cur = conn.execute(sql, params)
                return cur.fetchall(), cur.lastrowid, cur.rowcount

    def create(self, data):
        _, new_id, _ = self.__execute(
            "INSERT INTO buku (judul, penulis, tahun, stok) VALUES (?, ?, ?, ?)",
            (data.judul, data.penulis, data.tahun, data.stok),
        )
        return Buku(id=new_id, **data.model_dump())

    def get_all(self):
        rows, _, _ = self.__execute("SELECT * FROM buku")
        return [Buku(**dict(r)) for r in rows]

    def get_by_id(self, id):
        rows, _, _ = self.__execute("SELECT * FROM buku WHERE id = ?", (id,))
        return Buku(**dict(rows[0])) if rows else None

    def update(self, id, data):
        _, _, jumlah = self.__execute(
            "UPDATE buku SET judul=?, penulis=?, tahun=?, stok=? WHERE id=?",
            (data.judul, data.penulis, data.tahun, data.stok, id),
        )
        return Buku(id=id, **data.model_dump()) if jumlah else None

    def delete(self, id):
        _, _, jumlah = self.__execute("DELETE FROM buku WHERE id = ?", (id,))
        return jumlah > 0


# ---------- Controller: endpoint REST ----------
class BukuController:
    def __init__(self, repo: Repository):   # Polymorphism: repo apa pun bisa dipakai
        self.repo = repo
        self.router = APIRouter(prefix="/buku", tags=["Buku"])
        self.router.add_api_route("", self.tambah, methods=["POST"], status_code=201)
        self.router.add_api_route("", self.semua, methods=["GET"])
        self.router.add_api_route("/{id}", self.detail, methods=["GET"])
        self.router.add_api_route("/{id}", self.ubah, methods=["PUT"])
        self.router.add_api_route("/{id}", self.hapus, methods=["DELETE"])

    @staticmethod
    def _tidak_ada():
        return HTTPException(status_code=404, detail="Buku tidak ditemukan")

    def tambah(self, data: BukuInput) -> Buku:
        return self.repo.create(data)

    def semua(self) -> list[Buku]:
        return self.repo.get_all()

    def detail(self, id: int) -> Buku:
        buku = self.repo.get_by_id(id)
        if buku is None:
            raise self._tidak_ada()
        return buku

    def ubah(self, id: int, data: BukuInput) -> Buku:
        buku = self.repo.update(id, data)
        if buku is None:
            raise self._tidak_ada()
        return buku

    def hapus(self, id: int) -> dict:
        if not self.repo.delete(id):
            raise self._tidak_ada()
        return {"pesan": "Buku berhasil dihapus"}


def get_local_ip() -> str:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"


app = FastAPI(
    title="API Perpustakaan",
    description="**Nama:** Ahnaf Rafi Candra Saputra<br>**NIM:** STI202504434",
    docs_url=None,
)


@app.get("/docs", include_in_schema=False)
def dokumentasi():
    return get_swagger_ui_html(
        openapi_url=app.openapi_url,
        title=app.title,
        swagger_favicon_url="data:,",   # ikon tab dikosongkan
    )


app.include_router(BukuController(SQLiteBukuRepository()).router)


@app.get("/", include_in_schema=False)
def utama():
    return RedirectResponse("/docs")


@app.get("/index", include_in_schema=False)
def beranda():
    return FileResponse(Path(__file__).with_name("index.html"))


if __name__ == "__main__":
    import uvicorn

    port = int(os.getenv("PORT", "8000"))
    ip_lokal = get_local_ip()
    print(f"Akses lokal   : http://127.0.0.1:{port}/docs")
    print(f"Akses jaringan: http://{ip_lokal}:{port}/docs")
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)