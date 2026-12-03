# UniCashier Dimsum Mentai

Aplikasi kasir untuk UMKM dimsum mentai, dibuat dengan **Python** (logika, algoritma, penyimpanan file) dan **HTML/CSS/JavaScript** (tampilan).
Proyek UAS Pemrograman Terstruktur (SIF625204), Program Studi S1 Sistem Informasi, Universitas Lampung.

| | |
|---|---|
| Nama | A.GUSTI SHAFWAN ZAKI |
| NPM / Kelas | 2517052013 / SIF-A |
| Dosen pengampu | Rahman Taufik, S.Pd., M.Kom. |
| Repositori | https://github.com/zaki-ajaa/DimsumPosApp |
| Video demo | https://youtu.be/LWsEpC0i_VA?si=pN_UFoyZ-ujERBth |

## Fitur

- **Kasir**: menu berupa kartu bergambar, pencarian kata kunci, filter kategori, keranjang, diskon, metode bayar (Tunai/QRIS/Transfer), kembalian otomatis, dan struk yang bisa dicetak.
- **Produk**: tabel yang bisa dicari, difilter, dan diurutkan dengan klik judul kolom; tambah, ubah, hapus produk dengan validasi; penanda stok menipis.
- **Riwayat**: seluruh transaksi, bisa dicari dan diurutkan; klik baris untuk melihat struk.
- **Laporan**: total pendapatan, modal (HPP), dan laba; grafik pendapatan harian; rekap per tanggal.
- **Tampilan**: desain 3 kolom (sidebar, menu, panel pesanan) dengan palet maroon/rose/krem. Sidebar bisa diciutkan menjadi **mode ikon** (pilihan diingat browser).
- **Data permanen**: disimpan ke berkas CSV sehingga tidak hilang saat aplikasi ditutup.

## Cara menjalankan

Butuh **Python 3.9 atau lebih baru**. Tidak ada library tambahan (hanya library standar Python).

```bash
python main.py
```

Browser terbuka otomatis di `http://127.0.0.1:8000` (bila port sibuk, aplikasi memakai port berikutnya; alamat tertulis di terminal). Tekan `Ctrl+C` di terminal untuk berhenti.

Data tersimpan di folder `data/` (`produk.csv` dan `transaksi.csv`) dan dibuat otomatis saat pertama dijalankan. Untuk mengulang dari data awal, hapus folder `data/` lalu jalankan lagi.

### Unit test

```bash
python -m unittest discover -s tests -v
```

Terdapat **18 fungsi uji** dalam 3 class (`TestAlgoritma`, `TestLayanan`, `TestApiWeb`). Pengujian logika data, pencarian, dan pengurutan berjalan terpisah dari tampilan.

### Benchmark algoritma

```bash
python benchmark.py          # ukuran standar
python benchmark.py --cepat  # ukuran kecil untuk uji coba
```

Membandingkan algoritma yang dipakai aplikasi dengan pembanding sederhana pada data acak yang sama. Hasil dicetak sebagai tabel Markdown dan disimpan ke `hasil_benchmark.txt`:

1. Pengurutan: bubble sort O(n²) vs `merge_sort` O(n log n).
2. Pencarian SKU: pencarian linear O(n) vs `binary_search` O(log n), termasuk biaya membangun indeks dan titik impasnya.
3. Efek cache indeks SKU: mengurutkan ulang tiap pencarian vs indeks yang disimpan.

> Bubble sort dan pencarian linear hanya ada di `benchmark.py` sebagai pembanding, bukan di aplikasi. Waktu bergantung pada komputer; yang dibandingkan adalah rasio percepatannya.

## Struktur proyek

```
.
├── main.py              # titik masuk aplikasi
├── benchmark.py         # pembuktian optimasi algoritma
├── kasir/
│   ├── __init__.py
│   ├── validasi.py      # aturan validasi input, ValidasiError
│   ├── models.py        # class Produk, Transaksi, Keranjang
│   ├── algoritma.py     # merge sort, binary search, pencarian linear
│   ├── storage.py       # class Storage: baca/tulis CSV
│   ├── services.py      # class TokoService: logika bisnis & laporan
│   └── web.py           # server HTTP lokal + JSON API
├── static/
│   ├── index.html
│   ├── styles.css
│   └── app.js
├── tests/
│   └── test_kasir.py
└── data/                # dibuat otomatis (produk.csv, transaksi.csv)
```

Aliran ketergantungannya searah: `web → services → storage / models / algoritma / validasi`.

## Cara kerja

Browser (JavaScript) memanggil JSON API milik server Python (`kasir/web.py`, memakai library standar `http.server`). Pencarian, pengurutan, validasi, perhitungan transaksi, dan baca/tulis file seluruhnya diproses Python; JavaScript hanya menampilkan data dan mengirim input.

| Metode dan jalur | Fungsi |
|---|---|
| `GET /api/produk` | Daftar produk: cari kata kunci, filter, urut kolom |
| `POST /api/produk`, `PUT /api/produk/<sku>`, `DELETE /api/produk/<sku>` | Tambah, ubah, hapus produk |
| `POST /api/checkout` | Proses pembayaran: validasi, kurangi stok, simpan transaksi, kembalikan struk |
| `GET /api/transaksi`, `GET /api/struk/<id>` | Riwayat transaksi dan struk |
| `GET /api/laporan` | Total, rekap harian, jumlah stok menipis |
| `GET /api/meta` | Pilihan kategori dan metode pembayaran |

Perhitungan total dan diskon di browser hanya untuk tampilan; saat membayar, server menghitung ulang dan tidak mempercayai angka dari browser.

## Data

Format **CSV UTF-8** di folder `data/`.

`produk.csv`: `sku, nama, kategori, harga, hpp, stok`

```
sku,nama,kategori,harga,hpp,stok
DM001,Dimsum Mentai Original,Dimsum,15000,8000,40
```

`transaksi.csv`: `id, waktu, items, subtotal, diskon, total, hpp, metode`

```
id,waktu,items,subtotal,diskon,total,hpp,metode
TRX-0001,2026-11-28 11:30,Dimsum Mentai Keju x2; Es Teh Manis x2,48000,0,48000,26000,QRIS
```

Kategori: Dimsum, Topping, Minuman, Paket. Metode bayar: Tunai, QRIS, Transfer. Data awal (12 produk) tertanam di `kasir/storage.py`.

## Penerapan materi

| Materi | Penerapan |
|---|---|
| Sorting | `merge_sort(data, key, reverse)` buatan sendiri (stabil, O(n log n)); klik judul kolom di tabel memanggilnya lewat API |
| Searching | `binary_search` untuk SKU pada indeks terurut yang di-cache; `cari_linear` untuk kata kunci (tidak peka huruf besar/kecil) |
| File handling | Semua operasi memakai `with open()`; mode `'r'` (baca), `'w'` (tulis ulang produk), `'a'` (tambah transaksi), `'x'` (buat `transaksi.csv` pertama kali) |
| `*args` | `hitung_total(*angka)` menjumlahkan sejumlah angka (total pendapatan dan HPP) |
| `**kwargs` dan `lambda` | `filter_produk(**kriteria)` memetakan filter ke fungsi `lambda` dalam kamus `ATURAN_FILTER` |
| Keyword argument | Parameter `key` dan `reverse` pada merge sort, serta `kata`, `kategori`, `stok_maks` pada filter |
| OOP | `Produk`, `Transaksi`, `Keranjang`, `Storage`, `TokoService`, `PenangananRequest`, `AplikasiWeb`, `ValidasiError` |
| Modularitas | Enam modul dalam package `kasir` ditambah `main.py` |
| Error handling | `try/except` untuk `FileNotFoundError`, `ValueError`, `csv.Error`; `raise ValidasiError` untuk input tidak valid; `assert` pada `merge_sort` |
| Unit test | `unittest`, 18 fungsi uji dalam 3 class |
| Dokumentasi | Setiap modul, class, dan fungsi memiliki docstring; tiap library dijelaskan lewat komentar di atas `import` |

Bila `produk.csv` hilang, file dibuat dari data awal. Bila ada baris yang rusak, baris itu dilewati dan dicatat sebagai peringatan. Bila seluruh isinya rusak, data awal dipakai agar aplikasi tidak crash.

## Tabel refactoring

| No | Sebelum | Sesudah | Manfaat |
|---|---|---|---|
| 1 | Pengurutan tiap kolom ditulis terpisah | Satu `merge_sort(data, key, reverse)` generik di `algoritma.py` | Satu algoritma O(n log n), stabil, dipakai semua tabel, mudah diuji |
| 2 | Cari produk per SKU dengan loop linear O(n) setiap kali | `binary_search` pada indeks SKU terurut yang di-cache di `TokoService` | Pencarian SKU O(log n); cache dibuang saat data berubah (bukti di `benchmark.py`) |
| 3 | Validasi input tersebar di form | Dipusatkan di `validasi.py` (`validasi_produk`, `ke_int`) | Tampilan tidak perlu tahu aturan; bisa diuji tanpa UI |
| 4 | Logika saring dan urut berada di handler HTTP | Dipindah ke `TokoService.daftar_produk` / `daftar_transaksi` | Handler tipis; logika bisa diuji tanpa server |
| 5 | Filter produk berupa deretan `if` | Kamus `ATURAN_FILTER` berisi `lambda` dan `**kwargs` | Menambah filter cukup satu baris |

## Keterbatasan

- Dirancang untuk satu kasir di satu komputer (server lokal tanpa login); belum ada peran pengguna.
- Penyimpanan berupa CSV, cocok untuk skala UMKM kecil.
- Pengembangan lanjutan: status transaksi (menunggu/selesai/dibatalkan) dengan pengembalian stok, riwayat pergerakan stok, dan ekspor laporan.
