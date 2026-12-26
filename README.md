# API Perpustakaan (UAS Pemrograman Berorientasi Objek)

Nama: Ahnaf Rafi Candra Saputra  
NIM: STI202504434

CRUD data buku berbasis REST API dengan Python, FastAPI, dan SQLite.

## Menjalankan
    pip install -r requirements.txt
    python main.py

Alternatif: `uvicorn main:app --reload`

Buka http://127.0.0.1:8000/docs untuk mencoba API. Ini halaman utama, jadi alamat `/` otomatis diarahkan ke sana.

Halaman index (form kelola buku) hanya dibuka dengan mengetik alamatnya secara manual: http://127.0.0.1:8000/index

## Endpoint
| Method | URL        | Fungsi         |
|--------|------------|----------------|
| POST   | /buku      | Tambah buku    |
| GET    | /buku      | Lihat semua    |
| GET    | /buku/{id} | Lihat satu     |
| PUT    | /buku/{id} | Ubah buku      |
| DELETE | /buku/{id} | Hapus buku     |

## Contoh data
    {"judul": "Laskar Pelangi", "penulis": "Andrea Hirata", "tahun": 2005, "stok": 3}

## Konsep OOP
- Abstraction: class `Repository`
- Inheritance: `Buku` dari `BukuInput`, `SQLiteBukuRepository` dari `Repository`
- Encapsulation: atribut dan method privat di `SQLiteBukuRepository`
- Polymorphism: `BukuController` menerima implementasi `Repository` apa pun