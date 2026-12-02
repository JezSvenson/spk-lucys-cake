-- Struktur tabel = ERD (lihat docs/ERD_DFD.md). Nama tabel = nama data store di DFD.
PRAGMA foreign_keys = ON;

-- ===== SAW: pemilihan supplier bahan baku & kemasan =====
CREATE TABLE supplier (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    nama    TEXT NOT NULL,
    alamat  TEXT,
    telepon TEXT
);

CREATE TABLE kriteria (
    id    INTEGER PRIMARY KEY AUTOINCREMENT,
    kode  TEXT NOT NULL UNIQUE,
    nama  TEXT NOT NULL,
    bobot REAL NOT NULL CHECK (bobot > 0),
    jenis TEXT NOT NULL CHECK (jenis IN ('Benefit', 'Cost'))
);

CREATE TABLE penilaian (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    supplier_id INTEGER NOT NULL REFERENCES supplier(id) ON DELETE CASCADE,
    kriteria_id INTEGER NOT NULL REFERENCES kriteria(id) ON DELETE CASCADE,
    nilai       REAL NOT NULL CHECK (nilai > 0),
    UNIQUE (supplier_id, kriteria_id)
);

-- ===== C4.5: prediksi kelarisan produk =====
CREATE TABLE produk (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    nama           TEXT NOT NULL,
    jenis          TEXT NOT NULL,     -- Kue Basah / Kue Kering / Tart / Snack Box / Nasi Box
    kategori_harga TEXT NOT NULL      -- Murah / Sedang / Mahal
);

CREATE TABLE penjualan (               -- data latih C4.5
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    produk_id INTEGER NOT NULL REFERENCES produk(id) ON DELETE CASCADE,
    momen     TEXT NOT NULL,          -- Hari Biasa / Ramadan-Lebaran / Akhir Tahun / Musim Nikah
    promo     TEXT NOT NULL,          -- Ya / Tidak
    kelarisan TEXT NOT NULL           -- Laris / Sedang / Kurang
);

-- ===== Naive Bayes: prediksi risiko pesanan batal =====
CREATE TABLE pelanggan (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    nama    TEXT NOT NULL,
    telepon TEXT,
    tipe    TEXT NOT NULL             -- Baru / Langganan
);

CREATE TABLE pesanan (                 -- status Lunas/Batal = data latih, Proses = diprediksi
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    pelanggan_id  INTEGER NOT NULL REFERENCES pelanggan(id) ON DELETE CASCADE,
    tanggal       TEXT NOT NULL,
    besar_pesanan TEXT NOT NULL,      -- Kecil / Sedang / Besar
    dp            TEXT NOT NULL,      -- Tanpa DP / DP < 50% / DP >= 50%
    waktu_pesan   TEXT NOT NULL,      -- Mendadak / Normal / Jauh Hari
    status        TEXT NOT NULL       -- Proses / Lunas / Batal
);

-- ===== hasil dari proses C4.5 dan Naive Bayes =====
CREATE TABLE hasil_prediksi (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    metode      TEXT NOT NULL,        -- C4.5 / Naive Bayes
    objek       TEXT NOT NULL,
    hasil       TEXT NOT NULL,
    keyakinan   REAL,                 -- peluang (Naive Bayes); kosong untuk C4.5
    waktu       TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);
