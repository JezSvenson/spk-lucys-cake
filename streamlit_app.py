"""SPK Lucy's Cake Manado: SAW (supplier), C4.5 (kelarisan produk), Naive Bayes (risiko pesanan batal).
Nomor proses di komentar = nomor proses di DFD Level 1 (docs/ERD_DFD.md).
Jalankan: streamlit run streamlit_app.py"""
import datetime
import os
import sqlite3

import pandas as pd
import streamlit as st

import algoritma
from seed import isi_data

NAMA_MITRA = "Lucy's Cake Manado"
ALAMAT_MITRA = 'Paniki Bawah, Tamansari B2 No. 1, Mapanget, Kota Manado'
BASE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE, 'database.db')

OPSI = {
    'jenis_kriteria': ['Benefit', 'Cost'],
    'jenis_produk': ['Kue Basah', 'Kue Kering', 'Tart', 'Snack Box', 'Nasi Box'],
    'harga': ['Murah', 'Sedang', 'Mahal'],
    'momen': ['Hari Biasa', 'Ramadan-Lebaran', 'Akhir Tahun', 'Musim Nikah'],
    'promo': ['Ya', 'Tidak'],
    'kelarisan': ['Laris', 'Sedang', 'Kurang'],
    'tipe': ['Baru', 'Langganan'],
    'besar': ['Kecil', 'Sedang', 'Besar'],
    'dp': ['Tanpa DP', 'DP < 50%', 'DP >= 50%'],
    'waktu': ['Mendadak', 'Normal', 'Jauh Hari'],
    'status': ['Proses', 'Lunas', 'Batal'],
}

# Data master (proses 1.0). Kolom: (nama, label, tipe, opsi). tipe: text/number/date/pilih/fk
TABEL = {
    'supplier': {'judul': 'Supplier', 'kolom': [
        ('nama', 'Nama Supplier', 'text', None), ('alamat', 'Alamat', 'text', None), ('telepon', 'Telepon', 'text', None)]},
    'kriteria': {'judul': 'Kriteria SAW', 'upsert': ('kode',), 'info': 'Isi kode yang sudah ada untuk mengubah nama, bobot, atau jenisnya.',
                 'kolom': [('kode', 'Kode', 'text', None), ('nama', 'Nama Kriteria', 'text', None),
                           ('bobot', 'Bobot', 'number', None), ('jenis', 'Jenis', 'pilih', OPSI['jenis_kriteria'])]},
    'penilaian': {'judul': 'Penilaian Supplier', 'upsert': ('supplier_id', 'kriteria_id'),
                  'info': 'Memilih supplier dan kriteria yang sudah dinilai akan memperbarui nilainya. Nilai harus > 0.',
                  'kolom': [('supplier_id', 'Supplier', 'fk', ('supplier', 'nama')),
                            ('kriteria_id', 'Kriteria', 'fk', ('kriteria', 'nama')), ('nilai', 'Nilai', 'number', None)]},
    'produk': {'judul': 'Produk', 'kolom': [
        ('nama', 'Nama Produk', 'text', None), ('jenis', 'Jenis', 'pilih', OPSI['jenis_produk']),
        ('kategori_harga', 'Kategori Harga', 'pilih', OPSI['harga'])]},
    'penjualan': {'judul': 'Data Penjualan (data latih C4.5)', 'kolom': [
        ('produk_id', 'Produk', 'fk', ('produk', 'nama')), ('momen', 'Momen', 'pilih', OPSI['momen']),
        ('promo', 'Promo', 'pilih', OPSI['promo']), ('kelarisan', 'Kelarisan', 'pilih', OPSI['kelarisan'])]},
    'pelanggan': {'judul': 'Pelanggan', 'kolom': [
        ('nama', 'Nama', 'text', None), ('telepon', 'Telepon', 'text', None), ('tipe', 'Tipe', 'pilih', OPSI['tipe'])]},
    'pesanan': {'judul': 'Pesanan (Lunas/Batal = data latih Naive Bayes)', 'kolom': [
        ('pelanggan_id', 'Pelanggan', 'fk', ('pelanggan', 'nama')), ('tanggal', 'Tanggal', 'date', None),
        ('besar_pesanan', 'Besar Pesanan', 'pilih', OPSI['besar']), ('dp', 'DP', 'pilih', OPSI['dp']),
        ('waktu_pesan', 'Waktu Pesan', 'pilih', OPSI['waktu']), ('status', 'Status', 'pilih', OPSI['status'])]},
}
BOLEH_KOSONG = ('alamat', 'telepon')

ATR_C45 = ['jenis', 'kategori_harga', 'momen', 'promo']
ATR_NB = ['tipe', 'besar_pesanan', 'dp', 'waktu_pesan']
LABEL = {'jenis': 'Jenis Produk', 'kategori_harga': 'Kategori Harga', 'momen': 'Momen', 'promo': 'Promo',
         'tipe': 'Tipe Pelanggan', 'besar_pesanan': 'Besar Pesanan', 'dp': 'DP', 'waktu_pesan': 'Waktu Pesan'}


# ---------------------------------------------------------------- database
def db():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    con.execute('PRAGMA foreign_keys = ON')
    return con


@st.cache_resource
def siapkan_database():
    """Sekali per proses: buat tabel + data dummy bila database belum ada."""
    with db() as con:
        if not con.execute("SELECT 1 FROM sqlite_master WHERE name = 'supplier'").fetchone():
            with open(os.path.join(BASE, 'schema.sql'), encoding='utf-8') as f:
                con.executescript(f.read())
            isi_data(con)
    return True


def tabel_df(rows):
    return pd.DataFrame([dict(r) for r in rows])


def tampil(df):
    st.dataframe(df, hide_index=True, use_container_width=True)


def simpan_prediksi(metode, objek, hasil, keyakinan=None):
    with db() as con:
        con.execute('INSERT INTO hasil_prediksi (metode, objek, hasil, keyakinan) VALUES (?,?,?,?)',
                    (metode, objek, hasil, keyakinan))


def halaman_beranda():
    st.title(f'SPK {NAMA_MITRA}')
    st.caption(ALAMAT_MITRA)
    c = st.columns(3)
    c[0].info('**SAW**  \nMemilih supplier bahan baku & kemasan terbaik')
    c[1].info('**C4.5**  \nMemprediksi kelarisan produk per momen')
    c[2].info('**Naive Bayes**  \nMemprediksi risiko pesanan batal')
    st.subheader('Jumlah data')
    with db() as con:
        jumlah = {cfg['judul']: con.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0] for t, cfg in TABEL.items()}
        jumlah['Hasil Prediksi'] = con.execute('SELECT COUNT(*) FROM hasil_prediksi').fetchone()[0]
    cols = st.columns(4)
    for i, (judul, n) in enumerate(jumlah.items()):
        cols[i % 4].metric(judul, n)


# ---------------------------------------------------------------- 1.0 Kelola data master
def halaman_data():
    tabel = st.selectbox('Tabel', list(TABEL), format_func=lambda t: TABEL[t]['judul'])
    cfg = TABEL[tabel]  # nama tabel & kolom hanya dari daftar TABEL, aman dipakai di SQL
    st.title(cfg['judul'])
    with db() as con:
        fk = {c: {r['id']: r[lbl] for r in con.execute(f'SELECT id, {lbl} FROM {t} ORDER BY {lbl}')}
              for c, _, tipe, o in cfg['kolom'] if tipe == 'fk' for t, lbl in [o]}
        baris = con.execute(f'SELECT * FROM {tabel} ORDER BY id DESC').fetchall()

    with st.form(f'tambah_{tabel}', clear_on_submit=True):
        st.write('**Tambah / perbarui data**')
        nilai = {}
        cols = st.columns(len(cfg['kolom']))
        for col, (c, label, tipe, opsi) in zip(cols, cfg['kolom']):
            if tipe == 'pilih':
                nilai[c] = col.selectbox(label, opsi)
            elif tipe == 'fk':
                nilai[c] = col.selectbox(label, list(fk[c]), format_func=fk[c].get)
            elif tipe == 'number':
                nilai[c] = col.number_input(label, min_value=0.0, value=None, format='%g')
            elif tipe == 'date':
                nilai[c] = col.date_input(label, value=datetime.date.today()).isoformat()
            else:
                nilai[c] = col.text_input(label).strip()
        if cfg.get('info'):
            st.caption(cfg['info'])
        if st.form_submit_button(f"Simpan {cfg['judul'].split(' (')[0]}", type='primary'):
            salah = next((f'{label} wajib diisi.' for c, label, _, _ in cfg['kolom']
                          if nilai[c] in (None, '') and c not in BOLEH_KOSONG), None)
            salah = salah or next((f'{label} harus lebih dari 0.' for c, label, tipe, _ in cfg['kolom']
                                   if tipe == 'number' and nilai[c] <= 0), None)
            if salah:
                st.error(salah)
            else:
                kolom = [k[0] for k in cfg['kolom']]
                sql = f'INSERT INTO {tabel} ({",".join(kolom)}) VALUES ({",".join("?" * len(kolom))})'
                if 'upsert' in cfg:
                    ubah = [c for c in kolom if c not in cfg['upsert']]
                    sql += f' ON CONFLICT({",".join(cfg["upsert"])}) DO UPDATE SET ' + ','.join(f'{c}=excluded.{c}' for c in ubah)
                with db() as con:
                    con.execute(sql, [nilai[c] for c in kolom])
                st.success('Data tersimpan.')
                st.rerun()

    if not baris:
        st.info('Belum ada data. Isi form di atas untuk menambah.')
        return
    df = tabel_df(baris)
    for c, label, tipe, _ in cfg['kolom']:
        if tipe == 'fk':
            df[c] = df[c].map(fk[c])
    tampil(df.rename(columns={'id': 'ID', **{c: label for c, label, _, _ in cfg['kolom']}}))

    with st.expander('Hapus data'):
        pilih = st.selectbox('ID yang dihapus', [r['id'] for r in baris])
        yakin = st.checkbox(f'Saya yakin menghapus data #{pilih}. Data terkait (penilaian/penjualan/pesanan) ikut terhapus.')
        if st.button('Hapus data', disabled=not yakin):
            with db() as con:
                con.execute(f'DELETE FROM {tabel} WHERE id = ?', (pilih,))
            st.rerun()


# ---------------------------------------------------------------- 2.0 Perhitungan SAW
def halaman_saw():
    st.title('Pemilihan Supplier Bahan Baku & Kemasan (SAW)')
    with db() as con:
        kriteria = [dict(r) for r in con.execute('SELECT * FROM kriteria ORDER BY kode')]
        alternatif = {s['nama']: {} for s in con.execute('SELECT nama FROM supplier')}
        for r in con.execute('SELECT s.nama, k.kode, p.nilai FROM penilaian p JOIN supplier s ON s.id = p.supplier_id '
                             'JOIN kriteria k ON k.id = p.kriteria_id'):
            alternatif[r['nama']][r['kode']] = r['nilai']
    h = algoritma.saw(alternatif, kriteria) if kriteria else None
    if not h or not h['ranking']:
        st.warning('Belum ada supplier dengan penilaian lengkap untuk semua kriteria.')
        return
    kode = [k['kode'] for k in kriteria]
    st.success(f"Rekomendasi: **{h['ranking'][0][0]}** dengan nilai preferensi {h['ranking'][0][1]:.4f}")

    st.subheader('1. Kriteria dan bobot')
    st.caption('Bobot dinormalisasi: W = bobot / Σ bobot (total bobot harus 1).')
    tampil(pd.DataFrame([{'Kode': k['kode'], 'Kriteria': k['nama'], 'Jenis': k['jenis'], 'Bobot': k['bobot'],
                          'W': round(h['bobot'][k['kode']], 4)} for k in kriteria]))
    st.subheader('2. Matriks keputusan (X)')
    tampil(pd.DataFrame(h['matriks']).T[kode].rename_axis('Supplier').reset_index())
    st.subheader('3. Matriks ternormalisasi (R)')
    st.caption('Benefit: r = x / max(x). Cost: r = min(x) / x.')
    tampil(pd.DataFrame(h['normal']).T[kode].round(4).rename_axis('Supplier').reset_index())
    st.subheader('4. Nilai preferensi dan ranking')
    st.caption('V = Σ (W × r)')
    tampil(pd.DataFrame([{'Ranking': i, 'Supplier': a,
                          **{f'W×r {c}': round(h['normal'][a][c] * h['bobot'][c], 4) for c in kode}, 'V': round(v, 4)}
                         for i, (a, v) in enumerate(h['ranking'], start=1)]))
    if h['tidak_lengkap']:
        st.caption('Tidak dihitung karena penilaiannya belum lengkap: ' + ', '.join(h['tidak_lengkap']))


# ---------------------------------------------------------------- 3.0 Prediksi kelarisan (C4.5)
def teks_pohon(p, tingkat=0):
    if 'kelas' in p:
        return f" → **{p['kelas']}** ({p['jumlah']} data)\n"
    out = '\n'
    for v, sub in p['cabang'].items():
        out += '    ' * tingkat + f"- {LABEL[p['atribut']]} = **{v}**" + teks_pohon(sub, tingkat + 1)
    return out


def teks_aturan(syarat, kelas):
    return 'JIKA ' + ' DAN '.join(f'{LABEL[a]} = {v}' for a, v in syarat) + f' MAKA {kelas}'


def halaman_c45():
    st.title('Prediksi Kelarisan Produk (C4.5)')
    with db() as con:
        latih = [dict(r) for r in con.execute('SELECT p.jenis, p.kategori_harga, j.momen, j.promo, j.kelarisan '
                                              'FROM penjualan j JOIN produk p ON p.id = j.produk_id')]
        produk = {r['id']: dict(r) for r in con.execute('SELECT * FROM produk ORDER BY nama')}
    if not latih:
        st.warning('Data penjualan masih kosong. Isi data latih dulu di menu Data Master.')
        return
    entropi, tabel_gain = algoritma.hitung_gain_ratio(latih, ATR_C45, 'kelarisan')
    pohon = algoritma.c45(latih, ATR_C45, 'kelarisan')

    with st.form('prediksi_c45'):
        c = st.columns(3)
        pid = c[0].selectbox('Produk', list(produk),
                             format_func=lambda i: f"{produk[i]['nama']} ({produk[i]['jenis']}, {produk[i]['kategori_harga']})")
        momen = c[1].selectbox('Momen', OPSI['momen'])
        promo = c[2].selectbox('Promo', OPSI['promo'])
        if st.form_submit_button('Prediksi Kelarisan', type='primary'):
            p = produk[pid]
            kelas, jalur = algoritma.prediksi_c45(pohon, {'jenis': p['jenis'], 'kategori_harga': p['kategori_harga'],
                                                         'momen': momen, 'promo': promo})
            objek = f"{p['nama']} | {momen} | Promo: {promo}"
            simpan_prediksi('C4.5', objek, kelas)
            st.success(f'{objek}: **{kelas}**')
            st.caption('Aturan yang dilalui: ' + teks_aturan(jalur, kelas))

    st.subheader(f'1. Perhitungan simpul akar ({len(latih)} data latih, entropi total = {entropi:.4f})')
    st.caption('Gain = Entropi(S) − Σ(|Sv|/|S|)·Entropi(Sv); Split Info = −Σ(|Sv|/|S|)·log2(|Sv|/|S|); '
               'Gain Ratio = Gain / Split Info. Gain ratio tertinggi menjadi akar.')
    tampil(pd.DataFrame([{'Atribut': LABEL[t['atribut']],
                          'Nilai: jumlah per kelas': '; '.join(f"{v}: " + ', '.join(f'{k} {j}' for k, j in c.items())
                                                              for v, c in t['nilai'].items()),
                          'Gain': round(t['gain'], 4), 'Split Info': round(t['split_info'], 4),
                          'Gain Ratio': round(t['gain_ratio'], 4)}
                         for t in sorted(tabel_gain, key=lambda t: -t['gain_ratio'])]))
    st.subheader('2. Pohon keputusan')
    st.markdown(teks_pohon(pohon))
    st.subheader('3. Aturan (rule) yang dihasilkan')
    tampil(pd.DataFrame([{'No': i, 'Aturan': teks_aturan(s, k), 'Jumlah data': n}
                         for i, (s, k, n) in enumerate(algoritma.aturan_c45(pohon), start=1)]))


# ---------------------------------------------------------------- 4.0 Prediksi risiko batal (Naive Bayes)
def halaman_nb():
    st.title('Prediksi Risiko Pesanan Batal (Naive Bayes)')
    sql = ('SELECT ps.id, pl.nama, ps.tanggal, pl.tipe, ps.besar_pesanan, ps.dp, ps.waktu_pesan, ps.status '
           'FROM pesanan ps JOIN pelanggan pl ON pl.id = ps.pelanggan_id ')
    with db() as con:
        latih = [dict(r) for r in con.execute(sql + "WHERE ps.status IN ('Lunas','Batal')")]
        proses = {r['id']: dict(r) for r in con.execute(sql + "WHERE ps.status = 'Proses' ORDER BY ps.tanggal")}
    n = len(latih)
    st.caption(f"Data latih: {n} pesanan selesai (Lunas {sum(d['status'] == 'Lunas' for d in latih)}, "
               f"Batal {sum(d['status'] == 'Batal' for d in latih)}). Pesanan berstatus Proses bisa diprediksi.")
    if not latih:
        st.warning('Belum ada pesanan Lunas/Batal untuk data latih.')
        return
    if not proses:
        st.info('Tidak ada pesanan berstatus Proses. Tambahkan lewat menu Data Master → Pesanan.')
        return

    with st.form('prediksi_nb'):
        pid = st.selectbox('Pesanan yang masih Proses', list(proses), format_func=lambda i: (
            f"#{i} {proses[i]['nama']} · {proses[i]['tanggal']} · {proses[i]['tipe']}, {proses[i]['besar_pesanan']}, "
            f"{proses[i]['dp']}, {proses[i]['waktu_pesan']}"))
        if not st.form_submit_button('Prediksi Risiko', type='primary'):
            return
    ps = proses[pid]
    kasus = {a: ps[a] for a in ATR_NB}
    h = algoritma.naive_bayes(latih, ATR_NB, 'status', kasus)
    objek = f"Pesanan #{pid} - {ps['nama']} ({ps['tanggal']})"
    simpan_prediksi('Naive Bayes', objek, h['hasil'], h['peluang'][h['hasil']])
    st.success(f"{objek}: **{h['hasil']}** (peluang {h['peluang'][h['hasil']] * 100:.1f}%)")
    if h['hasil'] == 'Batal':
        st.warning('Saran: minta DP minimal 50% sebelum mulai produksi.')

    st.subheader('1. Probabilitas prior P(kelas)')
    tampil(pd.DataFrame([{'Kelas': c, 'Jumlah': h['jumlah_kelas'][c],
                          'P(kelas)': f"{h['jumlah_kelas'][c]}/{n} = {p:.4f}"} for c, p in h['prior'].items()]))
    st.subheader('2. Likelihood P(atribut | kelas)')
    if h['laplace']:
        st.warning('Ada atribut yang jumlah cocoknya 0, sehingga perkaliannya akan menjadi 0. Karena itu dipakai '
                   '**Laplace smoothing**: P = (jumlah cocok + 1) / (jumlah kelas + banyak nilai atribut).')
    else:
        st.caption('P(atribut | kelas) = jumlah data kelas itu yang nilainya cocok / jumlah data kelas itu.')

    def pecahan(c, a):
        if h['laplace']:
            return f"({h['cocok'][c][a]}+1)/({h['jumlah_kelas'][c]}+{h['banyak_nilai'][a]}) = {h['likelihood'][c][a]:.4f}"
        return f"{h['cocok'][c][a]}/{h['jumlah_kelas'][c]} = {h['likelihood'][c][a]:.4f}"
    tampil(pd.DataFrame([{'Atribut = nilai': f'{LABEL[a]} = {v}', **{f'P(· | {c})': pecahan(c, a) for c in h['prior']}}
                         for a, v in kasus.items()]))
    st.subheader('3. Posterior')
    st.caption('Skor = P(kelas) × Π P(atribut | kelas), lalu dinormalisasi menjadi peluang.')
    tampil(pd.DataFrame([{'Kelas': c, 'Skor': f'{s:.6f}', 'Peluang': f"{h['peluang'][c] * 100:.1f}%"}
                         for c, s in h['skor'].items()]))


# ---------------------------------------------------------------- 5.0 Laporan riwayat prediksi
def halaman_riwayat():
    st.title('Riwayat Hasil Prediksi')
    with db() as con:
        baris = con.execute('SELECT waktu AS Waktu, metode AS Metode, objek AS Objek, hasil AS Hasil, '
                            'keyakinan AS Peluang FROM hasil_prediksi ORDER BY id DESC').fetchall()
    if not baris:
        st.info('Belum ada prediksi. Jalankan prediksi di menu C4.5 atau Naive Bayes.')
        return
    df = tabel_df(baris)
    df['Peluang'] = df['Peluang'].map(lambda x: '-' if pd.isna(x) else f'{x * 100:.1f}%')
    tampil(df)


# ---------------------------------------------------------------- navigasi
st.set_page_config(page_title=f'SPK {NAMA_MITRA}', page_icon='🎂', layout='wide')
siapkan_database()

HALAMAN = {'Beranda': halaman_beranda, 'Data Master': halaman_data, 'SAW Supplier': halaman_saw,
           'C4.5 Kelarisan': halaman_c45, 'Naive Bayes Pesanan': halaman_nb, 'Riwayat': halaman_riwayat}
with st.sidebar:
    st.header(NAMA_MITRA)
    st.caption(ALAMAT_MITRA)
    menu = st.radio('Menu', list(HALAMAN))
HALAMAN[menu]()
