"""benchmark.py - bukti optimasi algoritma sorting & searching (untuk poin bonus).

Skrip ini BERDIRI SENDIRI: tidak mengubah aplikasi maupun data. Letakkan di folder proyek
(sejajar dengan main.py), lalu jalankan:

    python benchmark.py            # ukuran standar (sekitar 5-20 detik, tergantung komputer)
    python benchmark.py --cepat    # ukuran kecil (1-2 detik), untuk uji coba

Yang dibandingkan:
  1. Pengurutan : bubble sort O(n^2) (pembanding sederhana)  vs  merge_sort O(n log n) milik proyek.
  2. Pencarian  : pencarian linear O(n)                      vs  binary_search O(log n) milik proyek.
  3. Cache      : mengurutkan ulang tiap pencarian           vs  indeks SKU di-cache (cara TokoService).

Hasil dicetak dalam tabel Markdown (siap ditempel ke laporan) dan disimpan ke hasil_benchmark.txt.
Angka waktu bergantung pada komputer, jadi sebutkan spesifikasi/laptopmu di laporan.
"""
import argparse  # argparse: membaca opsi baris perintah (--cepat)
import math  # math: log2 untuk perkiraan jumlah langkah menurut teori
import os  # os: menyusun path folder proyek dan berkas hasil
import random  # random: membuat data acak yang bisa diulang (seed tetap)
import sys  # sys: menambahkan folder proyek ke sys.path agar `import kasir` berhasil
import time  # time: perf_counter untuk mengukur waktu dengan presisi tinggi
from collections import namedtuple  # namedtuple: objek ringan bernama untuk data uji

# Tambahkan folder tempat skrip ini berada ke sys.path agar package `kasir` ditemukan.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# modul internal algoritma.py: merge sort dan binary search buatan sendiri milik proyek.
from kasir.algoritma import binary_search, merge_sort  # noqa: E402

# Satu "produk" uji: hanya butuh atribut sku (itulah yang dicari dan diurutkan).
Item = namedtuple("Item", "sku")

random.seed(42)  # seed tetap supaya data uji sama setiap kali dijalankan


def bubble_sort(data):
    """Bubble sort O(n^2) sebagai pembanding: tukar elemen bersebelahan berulang kali.

    Sudah memakai flag `ada_tukar` (berhenti lebih awal bila list sudah terurut),
    jadi ini versi bubble sort yang adil, bukan versi yang sengaja dibuat lambat.
    Mengembalikan list baru terurut menaik; list asli tidak diubah.
    """
    hasil = list(data)  # salin agar data asli tidak berubah
    n = len(hasil)
    for putaran in range(n - 1):
        ada_tukar = False
        # Elemen terbesar "mengapung" ke ujung kanan; ujung yang sudah beres dilewati.
        for i in range(n - 1 - putaran):
            if hasil[i] > hasil[i + 1]:
                hasil[i], hasil[i + 1] = hasil[i + 1], hasil[i]
                ada_tukar = True
        if not ada_tukar:  # satu putaran tanpa pertukaran berarti sudah terurut
            break
    return hasil


def cari_linear_sku(data, sku):
    """Pencarian linear O(n): periksa satu per satu dari awal sampai ketemu (atau habis)."""
    for item in data:
        if item.sku == sku:
            return item
    return None


def ukur(fungsi, ulang=3):
    """Jalankan `fungsi` sebanyak `ulang` kali; kembalikan waktu TERCEPAT dalam detik.

    Memakai nilai tercepat (bukan rata-rata) karena gangguan proses lain di komputer
    hanya bisa membuat lebih lambat, tidak pernah lebih cepat.
    """
    terbaik = float("inf")
    for _ in range(ulang):
        mulai = time.perf_counter()
        fungsi()
        terbaik = min(terbaik, time.perf_counter() - mulai)
    return terbaik


def buat_data_sku(n):
    """Buat `n` Item dengan SKU unik dalam urutan acak (seperti data nyata yang belum terurut)."""
    daftar_sku = [f"SKU{i:07d}" for i in range(n)]
    random.shuffle(daftar_sku)
    return [Item(s) for s in daftar_sku]


def tabel_markdown(judul, kepala, baris):
    """Susun judul + tabel Markdown (| kolom | kolom |) dari `kepala` dan `baris`."""
    teks = [f"### {judul}", "", "| " + " | ".join(kepala) + " |",
            "|" + "|".join("---" for _ in kepala) + "|"]
    teks += ["| " + " | ".join(str(sel) for sel in b) + " |" for b in baris]
    return "\n".join(teks) + "\n"


def benchmark_sorting(ukuran, ulang):
    """Bandingkan bubble sort vs merge_sort pada data acak; kembalikan teks tabel."""
    baris = []
    for n in ukuran:
        data = [random.randint(0, 10 * n) for _ in range(n)]
        # Cek kebenaran: kedua algoritma harus menghasilkan urutan yang sama persis.
        assert bubble_sort(data) == merge_sort(data) == sorted(data), "hasil sorting tidak sama!"
        t_bubble = ukur(lambda: bubble_sort(data), ulang)
        t_merge = ukur(lambda: merge_sort(data), ulang)
        langkah_bubble = n * (n - 1) // 2          # perkiraan perbandingan menurut teori O(n^2)
        langkah_merge = int(n * math.log2(n))      # perkiraan perbandingan menurut teori O(n log n)
        baris.append((f"{n:,}", f"{t_bubble * 1000:,.1f}", f"{t_merge * 1000:,.1f}",
                      f"{t_bubble / t_merge:,.1f}x", f"{langkah_bubble:,}", f"{langkah_merge:,}"))
    return tabel_markdown(
        "1. Pengurutan: bubble sort O(n^2) vs merge_sort O(n log n)",
        ["Jumlah data", "Bubble sort (ms)", "merge_sort (ms)", "Percepatan",
         "Langkah teori O(n^2)", "Langkah teori O(n log n)"], baris)


def benchmark_searching(ukuran, jumlah_cari, ulang):
    """Bandingkan pencarian linear vs binary_search pada SKU; kembalikan teks tabel."""
    baris = []
    for n in ukuran:
        data = buat_data_sku(n)
        target = random.sample([d.sku for d in data], min(jumlah_cari, n))  # SKU yang pasti ada

        # Binary search butuh data terurut: biaya mengurutkan SEKALI ini dihitung terpisah.
        t_bangun = ukur(lambda: merge_sort(data, key=lambda p: p.sku), 1)
        indeks = merge_sort(data, key=lambda p: p.sku)

        # Cek kebenaran: kedua metode harus menemukan objek yang sama untuk SKU yang sama.
        for t in target[:5]:
            assert cari_linear_sku(data, t) is indeks[binary_search(indeks, t, key=lambda p: p.sku)]

        def semua_linear():
            """Cari seluruh SKU target dengan pencarian linear."""
            for t in target:
                cari_linear_sku(data, t)

        def semua_biner():
            """Cari seluruh SKU target dengan binary search pada indeks terurut."""
            for t in target:
                binary_search(indeks, t, key=lambda p: p.sku)

        t_lin = ukur(semua_linear, ulang) / len(target)   # waktu rata-rata per pencarian
        t_bin = ukur(semua_biner, ulang) / len(target)
        # Impas: berapa kali mencari agar biaya membangun indeks "kembali modal".
        impas = f"{t_bangun / (t_lin - t_bin):,.0f}" if t_lin > t_bin else "-"
        baris.append((f"{n:,}", f"{t_lin * 1e6:,.1f}", f"{t_bin * 1e6:,.1f}", f"{t_lin / t_bin:,.0f}x",
                      f"{t_bangun * 1000:,.1f}", impas))
    return tabel_markdown(
        "2. Pencarian SKU: linear O(n) vs binary_search O(log n)",
        ["Jumlah produk", "Linear (µs/cari)", "Binary (µs/cari)", "Percepatan",
         "Bangun indeks sekali (ms)", "Impas (kali cari)"], baris)


def benchmark_cache(n, jumlah_cari, ulang):
    """Bandingkan mengurutkan ulang tiap pencarian vs indeks di-cache; kembalikan teks tabel."""
    data = buat_data_sku(n)
    target = random.sample([d.sku for d in data], jumlah_cari)

    def tanpa_cache():
        """Cara lambat: urutkan ulang seluruh data SETIAP kali mencari satu SKU."""
        for t in target:
            idx = merge_sort(data, key=lambda p: p.sku)
            binary_search(idx, t, key=lambda p: p.sku)

    def dengan_cache():
        """Cara TokoService: urutkan sekali, lalu pakai indeks yang sama untuk semua pencarian."""
        idx = merge_sort(data, key=lambda p: p.sku)
        for t in target:
            binary_search(idx, t, key=lambda p: p.sku)

    t_tanpa, t_dengan = ukur(tanpa_cache, ulang), ukur(dengan_cache, ulang)
    baris = [("Urutkan ulang tiap pencarian", f"{t_tanpa * 1000:,.1f}", f"{t_tanpa * 1000 / jumlah_cari:,.2f}"),
             ("Indeks SKU di-cache (dipakai aplikasi)", f"{t_dengan * 1000:,.1f}", f"{t_dengan * 1000 / jumlah_cari:,.2f}")]
    judul = f"3. Efek cache indeks SKU ({n:,} produk, {jumlah_cari} pencarian berturut-turut; percepatan {t_tanpa / t_dengan:,.1f}x)"
    return tabel_markdown(judul, ["Skenario", "Total (ms)", "Rata-rata per pencarian (ms)"], baris)


def main():
    """Jalankan semua benchmark, cetak hasilnya, dan simpan ke hasil_benchmark.txt."""
    parser = argparse.ArgumentParser(description="Benchmark sorting & searching proyek kasir.")
    parser.add_argument("--cepat", action="store_true", help="pakai ukuran data kecil (uji coba cepat)")
    opsi = parser.parse_args()

    # Ukuran data: mode cepat untuk uji coba, mode standar untuk angka laporan.
    if opsi.cepat:
        u_sort, u_cari, n_cache, ulang = (200, 500, 1000), (1_000, 10_000), 2_000, 2
    else:
        u_sort, u_cari, n_cache, ulang = (500, 1_000, 2_000, 4_000), (1_000, 10_000, 100_000), 5_000, 3

    print("Menjalankan benchmark... (bubble sort pada data besar memang butuh beberapa detik)\n")
    bagian = [
        "# Hasil benchmark sorting & searching\n",
        f"Python {sys.version.split()[0]} | seed acak tetap (42) | waktu tercepat dari {ulang} kali ulang\n",
        benchmark_sorting(u_sort, ulang),
        benchmark_searching(u_cari, 300, ulang),
        benchmark_cache(n_cache, 20, ulang),
        "Catatan: waktu bergantung pada komputer; bandingkan rasio/percepatannya, bukan angka mutlaknya.\n",
    ]
    hasil = "\n".join(bagian)
    print(hasil)

    # Simpan hasil ke berkas (mode 'w' menimpa hasil lama) agar bisa dilampirkan di laporan.
    lokasi = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hasil_benchmark.txt")
    with open(lokasi, "w", encoding="utf-8") as f:
        f.write(hasil)
    print(f"Hasil disimpan di: {lokasi}")


if __name__ == "__main__":
    main()
