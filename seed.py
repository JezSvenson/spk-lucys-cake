"""Data dummy yang dibuat mendekati kondisi toko kue & katering rumahan.
Ganti/tambah data sesuai hasil wawancara dengan mitra."""
import random


KRITERIA = [  # kode, nama, bobot, jenis
    ('C1', 'Tingkat harga (1-5, 5 = paling mahal)', 30, 'Cost'),
    ('C2', 'Kualitas barang (1-5)', 25, 'Benefit'),
    ('C3', 'Ketepatan kirim (1-5)', 20, 'Benefit'),
    ('C4', 'Kemudahan pembayaran (1-5)', 15, 'Benefit'),
    ('C5', 'Jarak (km)', 10, 'Cost'),
]

# Tempat belanja langganan Lucy's Cake (dari pemilik). Nilai kriteria, telepon, dan jarak masih DUMMY:
# jarak (km) = perkiraan dari Paniki Bawah, Mapanget; cek ulang di Google Maps dan lengkapi alamatnya.
SUPPLIER = [  # nama, alamat, telepon, nilai C1..C5
    ('Aneka Sari Manado', 'Kota Manado', '0800-0000-0101', [3, 5, 4, 4, 10]),
    ('Aroma Manado', 'Kota Manado', '0800-0000-0102', [4, 5, 4, 3, 11]),
    ('Pasar Bersehati', 'Calaca, Kec. Wenang, Kota Manado', '0800-0000-0103', [1, 3, 2, 1, 13]),
    ('Pasar Paniki', 'Paniki, Kec. Mapanget, Kota Manado', '0800-0000-0104', [2, 3, 2, 1, 2]),
    ('Toko Duta Plastik', 'Kota Manado', '0800-0000-0105', [3, 4, 3, 3, 9]),
    ('Freshmart Paniki Manado', 'Paniki, Kec. Mapanget, Kota Manado', '0800-0000-0106', [4, 4, 3, 5, 2.5]),
]

PRODUK = [  # nama, jenis, kategori_harga
    ('Bolu Pandan', 'Kue Basah', 'Murah'),
    ('Brownies Kukus', 'Kue Basah', 'Sedang'),
    ('Lapis Legit', 'Kue Basah', 'Mahal'),
    ('Klepon', 'Kue Basah', 'Murah'),
    ('Nastar', 'Kue Kering', 'Sedang'),
    ('Kastengel', 'Kue Kering', 'Mahal'),
    ('Putri Salju', 'Kue Kering', 'Sedang'),
    ('Tart Ulang Tahun', 'Tart', 'Mahal'),
    ('Tart Mini', 'Tart', 'Sedang'),
    ('Snack Box Isi 4', 'Snack Box', 'Murah'),
    ('Nasi Box Ayam Bakar', 'Nasi Box', 'Sedang'),
    ('Tumpeng Mini', 'Nasi Box', 'Mahal'),
]

MOMEN = ['Hari Biasa', 'Ramadan-Lebaran', 'Akhir Tahun', 'Musim Nikah']
# pola permintaan per jenis produk di tiap momen (0 = sepi, 3 = sangat ramai)
POLA = {
    'Kue Basah':  [2, 2, 1, 2],
    'Kue Kering': [0, 3, 2, 1],
    'Tart':       [2, 0, 2, 1],
    'Snack Box':  [1, 2, 1, 3],
    'Nasi Box':   [1, 2, 1, 3],
}

PELANGGAN = [  # nama, tipe
    ('Ibu Rina', 'Langganan'), ('Bapak Joko', 'Baru'), ('Ibu Wati', 'Langganan'),
    ('Mas Dimas', 'Baru'), ('Ibu Siti', 'Langganan'), ('Mbak Lala', 'Baru'),
    ('Bapak Hendra', 'Langganan'), ('Ibu Yanti', 'Baru'), ('Panitia Arisan RT 05', 'Langganan'),
    ('Mbak Dewi', 'Baru'), ('Bapak Agus', 'Langganan'), ('Ibu Ratna', 'Baru'),
    ('Kantor Kelurahan', 'Langganan'), ('Mas Rizky', 'Baru'), ('Ibu Nur', 'Langganan'),
]


def isi_data(db):
    rnd = random.Random(42)  # tetap, agar data dummy sama setiap kali dibuat ulang

    for k in KRITERIA:
        db.execute('INSERT INTO kriteria (kode, nama, bobot, jenis) VALUES (?,?,?,?)', k)
    for nama, alamat, telp, nilai in SUPPLIER:
        sid = db.execute('INSERT INTO supplier (nama, alamat, telepon) VALUES (?,?,?)', (nama, alamat, telp)).lastrowid
        for i, v in enumerate(nilai, start=1):
            db.execute('INSERT INTO penilaian (supplier_id, kriteria_id, nilai) VALUES (?,?,?)', (sid, i, v))

    for nama, jenis, harga in PRODUK:
        pid = db.execute('INSERT INTO produk (nama, jenis, kategori_harga) VALUES (?,?,?)', (nama, jenis, harga)).lastrowid
        for m, momen in enumerate(MOMEN):
            promo = rnd.choice(['Ya', 'Tidak'])
            skor = POLA[jenis][m] + {'Murah': 1, 'Sedang': 0, 'Mahal': -1}[harga] + (promo == 'Ya')
            if rnd.random() < 0.08:  # sedikit noise, seperti data nyata
                skor += rnd.choice([-1, 1])
            kelas = 'Laris' if skor >= 3 else 'Sedang' if skor == 2 else 'Kurang'
            db.execute('INSERT INTO penjualan (produk_id, momen, promo, kelarisan) VALUES (?,?,?,?)', (pid, momen, promo, kelas))

    ids = []
    for i, (nama, tipe) in enumerate(PELANGGAN, start=1):
        ids.append((db.execute('INSERT INTO pelanggan (nama, telepon, tipe) VALUES (?,?,?)',
                               (nama, f'0800-1111-{i:04d}', tipe)).lastrowid, tipe))
    for i in range(55):
        pid, tipe = rnd.choice(ids)
        besar = rnd.choices(['Kecil', 'Sedang', 'Besar'], [45, 35, 20])[0]
        dp = rnd.choices(['Tanpa DP', 'DP < 50%', 'DP >= 50%'], [20, 30, 50])[0]
        waktu = rnd.choices(['Mendadak', 'Normal', 'Jauh Hari'], [20, 50, 30])[0]
        if i >= 50:  # 5 pesanan terakhir belum selesai -> untuk diprediksi
            tanggal, status = f'2026-12-{i - 45:02d}', 'Proses'
        else:
            risiko = (tipe == 'Baru') + {'Tanpa DP': 2, 'DP < 50%': 1, 'DP >= 50%': 0}[dp] \
                + (waktu == 'Mendadak') + (besar == 'Besar')
            peluang_batal = {0: 0.03, 1: 0.07, 2: 0.15, 3: 0.4}.get(risiko, 0.7)
            status = 'Batal' if rnd.random() < peluang_batal else 'Lunas'
            tanggal = f'2026-{rnd.randint(1, 11):02d}-{rnd.randint(1, 28):02d}'
        db.execute('INSERT INTO pesanan (pelanggan_id, tanggal, besar_pesanan, dp, waktu_pesan, status) VALUES (?,?,?,?,?,?)',
                   (pid, tanggal, besar, dp, waktu, status))
