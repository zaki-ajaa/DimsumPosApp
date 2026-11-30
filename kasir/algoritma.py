"""algoritma.py - algoritma pengurutan & pencarian buatan sendiri.

Semua fungsi di sini murni (tidak menyentuh UI/file) sehingga mudah diuji.
"""


def kunci_urut(nilai):
    """Samakan perbandingan teks (abaikan huruf besar/kecil); angka apa adanya."""
    # Teks diseragamkan ke huruf kecil; angka dipakai apa adanya.
    return nilai.lower() if isinstance(nilai, str) else nilai


def merge_sort(data, key=lambda x: x, reverse=False):
    """Merge sort (stabil), kompleksitas O(n log n).

    Args:
        data: list yang akan diurutkan (tidak diubah, hasil berupa list baru).
        key: fungsi pengambil nilai pembanding (default: elemen itu sendiri).
        reverse: True untuk urut menurun.
    """
    assert callable(key), "key harus berupa fungsi"
    # Basis rekursi: list dengan 0 atau 1 elemen sudah terurut.
    if len(data) <= 1:
        return list(data)
    # 1) Bagi: pecah list menjadi dua bagian (kiri dan kanan).
    tengah = len(data) // 2
    # 2) Taklukkan: urutkan tiap bagian secara rekursif.
    kiri = merge_sort(data[:tengah], key, reverse)
    kanan = merge_sort(data[tengah:], key, reverse)
    # 3) Gabungkan dua bagian yang sudah terurut menjadi satu.
    return _gabung(kiri, kanan, key, reverse)


def _gabung(kiri, kanan, key, reverse):
    """Gabungkan dua list yang sudah terurut menjadi satu list terurut."""
    hasil, i, j = [], 0, 0
    # Bandingkan elemen terdepan kedua list, lalu ambil yang harus lebih dulu.
    while i < len(kiri) and j < len(kanan):
        a, b = key(kiri[i]), key(kanan[j])
        # '<=' / '>=' (bukan '<' / '>') menjaga urutan elemen sama tetap stabil
        ambil_kiri = a >= b if reverse else a <= b
        if ambil_kiri:
            hasil.append(kiri[i])
            i += 1
        else:
            hasil.append(kanan[j])
            j += 1
    # Salah satu list sudah habis; sisa list yang lain sudah terurut, tinggal ditambahkan.
    hasil.extend(kiri[i:])
    hasil.extend(kanan[j:])
    return hasil


def binary_search(data, target, key=lambda x: x):
    """Binary search O(log n) pada `data` yang SUDAH terurut naik menurut `key`.

    Returns:
        indeks elemen yang cocok, atau -1 bila tidak ditemukan.
    """
    # Wilayah pencarian awal: seluruh list. Tiap langkah dipersempit setengahnya, jadi O(log n).
    kiri, kanan = 0, len(data) - 1
    while kiri <= kanan:
        tengah = (kiri + kanan) // 2
        nilai = key(data[tengah])
        # Ditemukan: kembalikan indeksnya.
        if nilai == target:
            return tengah
        # Nilai tengah lebih kecil dari target: buang bagian kiri. Jika tidak, buang bagian kanan.
        if nilai < target:
            kiri = tengah + 1
        else:
            kanan = tengah - 1
    return -1


def cari_linear(data, kata, ambil_teks):
    """Pencarian kata kunci (substring, tidak peka huruf besar/kecil).

    Args:
        data: list objek.
        kata: kata kunci; kosong berarti semua data cocok.
        ambil_teks: fungsi yang mengubah satu objek menjadi teks yang dicari.
    """
    # Normalisasi kata kunci agar pencarian tidak peka huruf besar/kecil.
    kata = kata.strip().lower()
    if not kata:
        return list(data)
    # Simpan objek yang teks pencariannya mengandung kata kunci (substring).
    return [d for d in data if kata in ambil_teks(d).lower()]
