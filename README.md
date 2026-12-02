# SPK Lucy's Cake Manado (SAW · C4.5 · Naive Bayes)

Aplikasi web (Python **Streamlit** + SQLite) untuk membantu pemilik Lucy's Cake Manado (toko kue & katering,
Paniki Bawah, Tamansari B2 No. 1, Mapanget, Kota Manado):

| Menu | Algoritma | Fungsi |
|---|---|---|
| SAW Supplier | Simple Additive Weighting | Memilih supplier bahan baku & kemasan terbaik |
| C4.5 Kelarisan | C4.5 (gain ratio) | Memprediksi kelarisan produk (Laris/Sedang/Kurang) per momen |
| Naive Bayes Pesanan | Naive Bayes | Memprediksi peluang pesanan katering batal |

**Aplikasi online:** https://spk-lucys-cake.streamlit.app (tanpa login, langsung bisa dipakai)

Desain sistem (Context Diagram, DFD Level 1, ERD) ada di [docs/ERD_DFD.md](docs/ERD_DFD.md).

## Struktur file
```
streamlit_app.py  tampilan & menu (komentar nomor proses = nomor proses DFD)
algoritma.py      SAW, Naive Bayes, C4.5 ditulis manual + self-test
schema.sql        struktur tabel (= ERD)
seed.py           data dummy awal
docs/             ERD & DFD
```

## Cara menjalankan di komputer (Windows)
1. Install Python 3.10 atau lebih baru dari https://python.org (centang *Add Python to PATH*).
2. Buka folder proyek di terminal, lalu jalankan:
   ```powershell
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   streamlit run streamlit_app.py
   ```
3. Browser terbuka otomatis di http://localhost:8501. Aplikasi bisa langsung dipakai tanpa login.

File `database.db` dibuat otomatis beserta data dummy saat aplikasi pertama kali dibuka.
Untuk mengulang ke data awal, hapus `database.db` lalu jalankan lagi.

Cek algoritma (opsional): `python algoritma.py` → harus muncul "Semua self-test algoritma lulus."

## Cara memakai
1. **Data Master**: pilih tabel (supplier, kriteria, penilaian, produk, penjualan, pelanggan, pesanan), lalu tambah atau hapus data.
   - Mengubah bobot kriteria: isi form Kriteria dengan **kode yang sama** (misal `C1`) dan bobot baru.
   - Mengubah nilai supplier: isi form Penilaian dengan supplier & kriteria yang sama dan nilai baru.
2. **SAW Supplier**: langsung menampilkan bobot, matriks keputusan, normalisasi, nilai preferensi, dan ranking.
3. **C4.5 Kelarisan**: pilih produk, momen, dan promo, lalu klik *Prediksi Kelarisan*. Halaman juga
   menampilkan perhitungan gain ratio, pohon keputusan, dan daftar aturan.
4. **Naive Bayes Pesanan**: pilih pesanan berstatus *Proses*, lalu klik *Prediksi Risiko*. Halaman
   menampilkan prior, likelihood (dalam bentuk pecahan), dan peluang Lunas/Batal.
5. **Riwayat**: semua hasil prediksi C4.5 dan Naive Bayes yang pernah dibuat.

## Online gratis (untuk link di laporan) — Streamlit Community Cloud
1. Buat akun di https://github.com, lalu buat repository baru (misal `spk-lucys-cake`).
2. Upload semua file proyek **kecuali** `.venv`, `database.db`, dan `__pycache__`
   (di GitHub: *Add file → Upload files*, seret file & folder `docs`). File `.gitignore` sudah mengatur ini bila memakai git.
3. Buka https://share.streamlit.io, login dengan akun GitHub, klik **Create app** → *Deploy a public app from GitHub*.
4. Pilih repository tadi, branch `main`, main file path `streamlit_app.py`.
5. Klik **Deploy**. Link aplikasi (`https://<nama>.streamlit.app`) dipakai di laporan.

Catatan: di Streamlit Community Cloud, database kembali ke data dummy awal setiap kali aplikasi restart
(misalnya setelah tidak dibuka beberapa hari). Ini wajar untuk versi gratis dan tidak masalah untuk demo.
Karena tanpa login, siapa pun yang punya link bisa mengubah atau menghapus data; data dummy akan kembali
saat aplikasi restart.

## Menyesuaikan dengan mitra
- Data dummy: ubah daftar di `seed.py` sesuai hasil wawancara (kriteria & bobot, supplier, produk, pelanggan).
