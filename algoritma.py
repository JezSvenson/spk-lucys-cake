"""Algoritma SAW, Naive Bayes, dan C4.5 ditulis manual (tanpa library ML)
agar setiap langkah perhitungan bisa ditampilkan di aplikasi dan laporan.
Catatan: DecisionTree di scikit-learn memakai CART, bukan C4.5."""
import math
from collections import Counter


# ---------------------------------------------------------------- SAW
def saw(alternatif, kriteria):
    """alternatif: {nama: {kode_kriteria: nilai}}
    kriteria: [{'kode','nama','bobot','jenis'}] jenis = 'Benefit' / 'Cost'.
    Alternatif yang nilainya belum lengkap tidak ikut dihitung."""
    kodes = [k['kode'] for k in kriteria]
    lengkap = {a: n for a, n in alternatif.items() if all(k in n for k in kodes)}
    tidak_lengkap = [a for a in alternatif if a not in lengkap]
    total_bobot = sum(k['bobot'] for k in kriteria) or 1
    bobot = {k['kode']: k['bobot'] / total_bobot for k in kriteria}  # bobot dinormalisasi agar jumlahnya 1

    normal = {a: {} for a in lengkap}
    for k in kriteria:
        kol = [lengkap[a][k['kode']] for a in lengkap]
        if not kol:
            break
        for a in lengkap:
            x = lengkap[a][k['kode']]
            normal[a][k['kode']] = x / max(kol) if k['jenis'] == 'Benefit' else min(kol) / x

    skor = {a: sum(normal[a][c] * bobot[c] for c in kodes) for a in lengkap}
    ranking = sorted(skor.items(), key=lambda t: t[1], reverse=True)
    return {'matriks': lengkap, 'normal': normal, 'bobot': bobot, 'skor': skor,
            'ranking': ranking, 'tidak_lengkap': tidak_lengkap}


# ---------------------------------------------------------------- Naive Bayes
def naive_bayes(data, atribut, kelas, kasus):
    """data: list of dict; atribut: list nama kolom; kelas: nama kolom label;
    kasus: dict atribut->nilai yang diprediksi.
    Rumus biasa seperti hitung manual: P(atribut|kelas) = jumlah cocok / jumlah kelas.
    Laplace smoothing ((cocok+1) / (jumlah kelas + banyak nilai)) hanya dipakai bila ada
    likelihood bernilai 0, karena satu nilai 0 membuat seluruh perkalian kelas itu menjadi 0."""
    n = len(data)
    hitung_kelas = Counter(d[kelas] for d in data)
    prior = {c: hitung_kelas[c] / n for c in hitung_kelas}
    cocok = {c: {a: sum(1 for d in data if d[kelas] == c and d[a] == kasus[a]) for a in atribut}
             for c in hitung_kelas}
    laplace = any(v == 0 for per_a in cocok.values() for v in per_a.values())
    banyak_nilai = {a: len({d[a] for d in data} | {kasus[a]}) for a in atribut}

    likelihood, skor = {}, {}
    for c in hitung_kelas:
        if laplace:
            likelihood[c] = {a: (cocok[c][a] + 1) / (hitung_kelas[c] + banyak_nilai[a]) for a in atribut}
        else:
            likelihood[c] = {a: cocok[c][a] / hitung_kelas[c] for a in atribut}
        skor[c] = prior[c] * math.prod(likelihood[c].values())
    total = sum(skor.values())
    peluang = {c: skor[c] / total for c in skor}
    hasil = max(peluang, key=peluang.get)
    return {'prior': prior, 'likelihood': likelihood, 'skor': skor, 'peluang': peluang, 'hasil': hasil,
            'jumlah_kelas': dict(hitung_kelas), 'cocok': cocok, 'laplace': laplace, 'banyak_nilai': banyak_nilai}


# ---------------------------------------------------------------- C4.5
def entropi(data, kelas):
    n = len(data)
    return -sum((m / n) * math.log2(m / n) for m in Counter(d[kelas] for d in data).values()) if n else 0.0


def hitung_gain_ratio(data, atribut, kelas):
    """Tabel perhitungan untuk satu simpul: entropi, gain, split info, gain ratio tiap atribut."""
    n, e = len(data), entropi(data, kelas)
    tabel = []
    for a in atribut:
        grup = {}
        for d in data:
            grup.setdefault(d[a], []).append(d)
        gain = e - sum(len(g) / n * entropi(g, kelas) for g in grup.values())
        split = -sum(len(g) / n * math.log2(len(g) / n) for g in grup.values())
        tabel.append({'atribut': a, 'gain': gain, 'split_info': split,
                      'gain_ratio': gain / split if split > 0 else 0.0,
                      'nilai': {v: dict(Counter(d[kelas] for d in g)) for v, g in grup.items()}})
    return e, tabel


def c45(data, atribut, kelas):
    """Bangun pohon C4.5 (atribut kategorikal, pemilihan dengan gain ratio)."""
    mayoritas = Counter(d[kelas] for d in data).most_common(1)[0][0]
    if len({d[kelas] for d in data}) == 1 or not atribut:
        return {'kelas': mayoritas, 'jumlah': len(data)}
    _, tabel = hitung_gain_ratio(data, atribut, kelas)
    terbaik = max(tabel, key=lambda t: t['gain_ratio'])
    if terbaik['gain_ratio'] <= 0:
        return {'kelas': mayoritas, 'jumlah': len(data)}
    a = terbaik['atribut']
    sisa = [x for x in atribut if x != a]
    cabang = {}
    for v in sorted({d[a] for d in data}):
        cabang[v] = c45([d for d in data if d[a] == v], sisa, kelas)
    return {'atribut': a, 'cabang': cabang, 'mayoritas': mayoritas, 'jumlah': len(data)}


def prediksi_c45(pohon, kasus):
    """Mengembalikan (kelas, jalur aturan). Nilai yang tidak ada di pohon memakai kelas mayoritas simpul."""
    jalur = []
    while 'kelas' not in pohon:
        v = kasus.get(pohon['atribut'])
        if v not in pohon['cabang']:
            return pohon['mayoritas'], jalur
        jalur.append((pohon['atribut'], v))
        pohon = pohon['cabang'][v]
    return pohon['kelas'], jalur


def aturan_c45(pohon, syarat=()):
    """Ubah pohon menjadi daftar aturan JIKA ... MAKA ..."""
    if 'kelas' in pohon:
        return [(list(syarat), pohon['kelas'], pohon['jumlah'])]
    hasil = []
    for v, sub in pohon['cabang'].items():
        hasil += aturan_c45(sub, syarat + ((pohon['atribut'], v),))
    return hasil


# ---------------------------------------------------------------- self-test
if __name__ == '__main__':
    # SAW: B lebih murah dan kualitas sama -> B ranking 1
    r = saw({'A': {'C1': 100, 'C2': 4}, 'B': {'C1': 80, 'C2': 4}, 'C': {'C1': 90}},
            [{'kode': 'C1', 'nama': 'Harga', 'bobot': 60, 'jenis': 'Cost'},
             {'kode': 'C2', 'nama': 'Kualitas', 'bobot': 40, 'jenis': 'Benefit'}])
    assert r['ranking'][0][0] == 'B' and r['tidak_lengkap'] == ['C']
    assert abs(r['skor']['B'] - 1.0) < 1e-9 and abs(r['skor']['A'] - (0.6 * 0.8 + 0.4)) < 1e-9

    # Dataset klasik "Play Tennis": akar C4.5 (gain ratio) = Outlook
    baris = """Sunny Hot High Weak No|Sunny Hot High Strong No|Overcast Hot High Weak Yes|Rain Mild High Weak Yes
Rain Cool Normal Weak Yes|Rain Cool Normal Strong No|Overcast Cool Normal Strong Yes|Sunny Mild High Weak No
Sunny Cool Normal Weak Yes|Rain Mild Normal Weak Yes|Sunny Mild Normal Strong Yes|Overcast Mild High Strong Yes
Overcast Hot Normal Weak Yes|Rain Mild High Strong No""".replace('\n', '|').split('|')
    atr = ['Outlook', 'Temp', 'Humidity', 'Wind']
    data = [dict(zip(atr + ['Play'], b.split())) for b in baris]
    pohon = c45(data, atr, 'Play')
    assert pohon['atribut'] == 'Outlook'
    assert prediksi_c45(pohon, {'Outlook': 'Sunny', 'Humidity': 'Normal'})[0] == 'Yes'
    assert prediksi_c45(pohon, {'Outlook': 'Rain', 'Wind': 'Strong'})[0] == 'No'
    assert ([('Outlook', 'Overcast')], 'Yes', 4) in aturan_c45(pohon)

    # Naive Bayes pada data yang sama (contoh buku teks: Sunny, Cool, High, Strong -> No)
    nb = naive_bayes(data, atr, 'Play', {'Outlook': 'Sunny', 'Temp': 'Cool', 'Humidity': 'High', 'Wind': 'Strong'})
    assert nb['hasil'] == 'No' and not nb['laplace']
    assert abs(nb['skor']['No'] - 0.020571) < 1e-6 and abs(nb['skor']['Yes'] - 0.005291) < 1e-6  # angka buku teks
    # Overcast tidak pernah muncul di kelas No -> likelihood 0 -> Laplace dipakai
    nb = naive_bayes(data, atr, 'Play', {'Outlook': 'Overcast', 'Temp': 'Hot', 'Humidity': 'High', 'Wind': 'Weak'})
    assert nb['laplace'] and nb['likelihood']['No']['Outlook'] == 1 / 8 and nb['hasil'] == 'Yes'
    print('Semua self-test algoritma lulus.')
