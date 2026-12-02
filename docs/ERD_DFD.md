# Desain Sistem — SPK Lucy's Cake Manado

Mitra: **Lucy's Cake Manado** (toko kue & katering), Paniki Bawah, Tamansari B2 No. 1, Mapanget, Kota Manado.

Diagram ditulis dalam **Mermaid**. Untuk dijadikan gambar laporan: buka https://mermaid.live,
tempel kode diagram, lalu klik *Actions → PNG/SVG*. (VS Code dengan ekstensi "Markdown Preview Mermaid" juga bisa.)

Sistem menyelesaikan tiga masalah di mitra:

| Masalah di mitra | Algoritma | Alasan pemilihan |
|---|---|---|
| Bingung memilih tempat belanja bahan baku & kemasan (Aneka Sari, Aroma, Pasar Bersehati, Pasar Paniki, Duta Plastik, Freshmart Paniki) | **SAW** | Memilih 1 dari beberapa alternatif berdasarkan banyak kriteria berbobot; tidak butuh data historis; perhitungan mudah dijelaskan. |
| Produk kadang tersisa/basi atau kurang stok di momen tertentu | **C4.5** | Menghasilkan aturan JIKA–MAKA yang bisa dibaca pemilik, sehingga keputusan produksi punya alasan yang jelas. |
| Pesanan katering dibatalkan atau DP tidak dilunasi | **Naive Bayes** | Menghasilkan **peluang** (misal 70% batal) untuk menimbang risiko; tetap baik untuk data kecil dan atribut kategorikal. |

---

## 1. Context Diagram (DFD Level 0)

```mermaid
flowchart LR
    P[Pemilik Toko]
    S((0<br>SPK Lucy's Cake<br>Manado))
    P -- "data supplier, kriteria, penilaian" --> S
    P -- "data produk, data penjualan" --> S
    P -- "data pelanggan, data pesanan" --> S
    P -- "permintaan prediksi" --> S
    S -- "ranking supplier (SAW)" --> P
    S -- "pohon, aturan & prediksi kelarisan (C4.5)" --> P
    S -- "peluang pesanan batal (Naive Bayes)" --> P
    S -- "riwayat hasil prediksi" --> P
```

**Penjelasan:** Sistem hanya memiliki satu entitas luar, yaitu **Pemilik Toko**. Pemilik memasukkan
data operasional toko (supplier, produk, penjualan, pelanggan, pesanan) dan menerima tiga keluaran utama:
ranking supplier, prediksi kelarisan produk, dan peluang pesanan batal. Aplikasi dibuat tanpa login agar
bisa langsung dibuka oleh pemilik (dan penguji) dari link aplikasi.

---

## 2. DFD Level 1

```mermaid
flowchart TB
    P[Pemilik Toko]

    P1((1.0<br>Kelola Data<br>Master))
    P2((2.0<br>Perhitungan<br>SAW))
    P3((3.0<br>Prediksi Kelarisan<br>C4.5))
    P4((4.0<br>Prediksi Risiko<br>Naive Bayes))
    P5((5.0<br>Laporan Riwayat<br>Prediksi))

    D1[(D1 supplier)]
    D2[(D2 kriteria)]
    D3[(D3 penilaian)]
    D4[(D4 produk)]
    D5[(D5 penjualan)]
    D6[(D6 pelanggan)]
    D7[(D7 pesanan)]
    D8[(D8 hasil_prediksi)]

    P -- "data master" --> P1
    P1 --> D1 & D2 & D3 & D4 & D5 & D6 & D7

    D1 & D2 & D3 -- "alternatif, bobot, nilai" --> P2
    P2 -- "matriks R, nilai V, ranking" --> P

    P -- "produk, momen, promo" --> P3
    D4 & D5 -- "data latih" --> P3
    P3 -- "hasil prediksi" --> D8
    P3 -- "pohon, aturan, kelarisan" --> P

    P -- "pesanan berstatus Proses" --> P4
    D6 & D7 -- "data latih" --> P4
    P4 -- "hasil prediksi" --> D8
    P4 -- "prior, likelihood, peluang" --> P

    D8 -- "riwayat" --> P5
    P5 -- "laporan riwayat" --> P
```

**Penjelasan proses** (nomor proses ditulis juga sebagai komentar di `streamlit_app.py`):

| No | Proses | Masukan | Data store | Keluaran | Fungsi / menu |
|---|---|---|---|---|---|
| 1.0 | Kelola Data Master | data master | D1–D7 (tulis/hapus) | data tersimpan | `halaman_data()` · menu Data Master |
| 2.0 | Perhitungan SAW | — | D1, D2, D3 (baca) | normalisasi, nilai preferensi, ranking | `halaman_saw()` · menu SAW Supplier |
| 3.0 | Prediksi Kelarisan C4.5 | produk, momen, promo | D4, D5 (baca), D8 (tulis) | gain ratio, pohon, aturan, hasil | `halaman_c45()` · menu C4.5 Kelarisan |
| 4.0 | Prediksi Risiko Naive Bayes | pesanan berstatus Proses | D6, D7 (baca), D8 (tulis) | prior, likelihood, peluang | `halaman_nb()` · menu Naive Bayes Pesanan |
| 5.0 | Laporan Riwayat Prediksi | — | D8 (baca) | tabel riwayat | `halaman_riwayat()` · menu Riwayat |

Hasil SAW tidak disimpan ke tabel karena selalu dihitung ulang dari data terbaru (D1–D3);
setiap perubahan bobot atau nilai langsung terlihat pada ranking.

---

## 3. ERD

```mermaid
erDiagram
    SUPPLIER ||--o{ PENILAIAN : dinilai
    KRITERIA ||--o{ PENILAIAN : menilai
    PRODUK ||--o{ PENJUALAN : tercatat
    PELANGGAN ||--o{ PESANAN : memesan

    SUPPLIER {
        int id PK
        text nama
        text alamat
        text telepon
    }
    KRITERIA {
        int id PK
        text kode UK
        text nama
        real bobot
        text jenis "Benefit/Cost"
    }
    PENILAIAN {
        int id PK
        int supplier_id FK
        int kriteria_id FK
        real nilai
    }
    PRODUK {
        int id PK
        text nama
        text jenis
        text kategori_harga
    }
    PENJUALAN {
        int id PK
        int produk_id FK
        text momen
        text promo
        text kelarisan "label C4.5"
    }
    PELANGGAN {
        int id PK
        text nama
        text telepon
        text tipe
    }
    PESANAN {
        int id PK
        int pelanggan_id FK
        text tanggal
        text besar_pesanan
        text dp
        text waktu_pesan
        text status "label NB"
    }
    HASIL_PREDIKSI {
        int id PK
        text metode
        text objek
        text hasil
        real keyakinan
        text waktu
    }
```

**Penjelasan entitas dan relasi:**

- **SUPPLIER – PENILAIAN – KRITERIA** (dipakai SAW): relasi banyak-ke-banyak antara supplier dan kriteria
  dipecah oleh tabel PENILAIAN. Setiap pasangan supplier–kriteria hanya punya satu nilai (unik).
  KRITERIA menyimpan bobot dan jenis (Benefit/Cost).
- **PRODUK – PENJUALAN** (dipakai C4.5): satu produk punya banyak catatan penjualan (1:N).
  Atribut C4.5 = `jenis`, `kategori_harga` (dari PRODUK) + `momen`, `promo` (dari PENJUALAN);
  label = `kelarisan` (Laris/Sedang/Kurang).
- **PELANGGAN – PESANAN** (dipakai Naive Bayes): satu pelanggan punya banyak pesanan (1:N).
  Atribut NB = `tipe` (dari PELANGGAN) + `besar_pesanan`, `dp`, `waktu_pesan` (dari PESANAN);
  label = `status`. Pesanan **Lunas/Batal** menjadi data latih; pesanan **Proses** yang diprediksi.
- **HASIL_PREDIKSI**: menyimpan setiap hasil prediksi C4.5 dan Naive Bayes untuk laporan riwayat.
  Tabel ini berdiri sendiri (tanpa relasi): objek yang diprediksi disimpan sebagai teks agar riwayat
  tetap utuh walaupun data produk atau pesanannya kemudian dihapus.

Penghapusan bersifat *cascade*: menghapus supplier juga menghapus penilaiannya, menghapus produk juga
menghapus data penjualannya, dan menghapus pelanggan juga menghapus pesanannya.

---

## 4. Kesesuaian program dengan desain

| Desain | Program |
|---|---|
| Entitas & atribut ERD | `schema.sql` (nama tabel dan kolom sama persis) |
| Data store D1–D8 | tabel `supplier` … `hasil_prediksi` |
| Proses 1.0–5.0 | fungsi `halaman_*` di `streamlit_app.py` (ditandai komentar nomor proses) |
| Algoritma SAW, C4.5, Naive Bayes | `algoritma.py` (ditulis manual, tanpa library ML) |
