"""services.py - logika bisnis kasir (tanpa UI).

Berisi class TokoService (kelola produk, checkout, laporan) dan fungsi bantu.
"""
# datetime: mengambil waktu sekarang untuk mencatat waktu transaksi.
from datetime import datetime

# modul internal algoritma.py: merge sort, binary search, dan pencarian linear buatan sendiri.
from .algoritma import binary_search, cari_linear, kunci_urut, merge_sort
# modul internal models.py: class data Produk, Transaksi, dan Keranjang.
from .models import BATAS_STOK_MENIPIS, Produk, Transaksi
# modul internal validasi.py: aturan validasi input dan ValidasiError.
from .validasi import METODE, ValidasiError, validasi_produk


def rupiah(angka):
    """Format angka menjadi 'Rp 15.000'."""
    # 15000 -> '15,000' -> '15.000' (pemisah ribuan gaya Indonesia).
    return "Rp " + f"{int(angka):,}".replace(",", ".")


def hitung_total(*angka):
    """Jumlahkan sejumlah angka (memakai *args), misal total pendapatan."""
    # Akumulasi angka satu per satu dari `angka` (tuple hasil *args).
    total = 0
    for a in angka:
        total += a
    return total


# Aturan filter produk: nama kriteria -> fungsi lambda (produk, nilai) -> bool
ATURAN_FILTER = {
    "kategori": lambda p, v: p.kategori == v,
    "harga_min": lambda p, v: p.harga >= v,
    "harga_maks": lambda p, v: p.harga <= v,
    "stok_maks": lambda p, v: p.stok <= v,
}


# Kolom yang boleh dipakai untuk pengurutan (mencegah akses atribut sembarangan)
KOLOM_URUT_PRODUK = ("sku", "nama", "kategori", "harga", "hpp", "stok")
KOLOM_URUT_TRX = ("id", "waktu", "items", "total", "metode")


def urutkan_objek(data, kolom, terbalik, kolom_boleh):
    """Urutkan list objek menurut atribut `kolom` memakai merge_sort buatan sendiri.

    Raise ValidasiError bila `kolom` tidak termasuk `kolom_boleh`.
    """
    # Daftar putih kolom: mencegah getattr pada atribut sembarang.
    if kolom not in kolom_boleh:
        raise ValidasiError(f"Kolom urut tidak dikenal: {kolom}")
    # key mengambil atribut `kolom` tiap objek; teks diseragamkan lewat kunci_urut.
    return merge_sort(data, key=lambda o: kunci_urut(getattr(o, kolom)), reverse=terbalik)


class TokoService:
    """Mengelola produk, transaksi, dan laporan; menyimpan lewat `storage`."""

    def __init__(self, storage):
        """Muat produk dan transaksi dari penyimpanan saat service dibuat, lalu siapkan cache indeks SKU."""
        self.storage = storage
        self.produk = storage.muat_produk()
        self.transaksi = storage.muat_transaksi()
        self._indeks_sku = None  # cache list produk terurut SKU untuk binary search

    @property
    def peringatan(self):
        """Pesan masalah file yang terjadi saat data dimuat."""
        return self.storage.peringatan

    # ---------------- produk ----------------
    def _simpan_produk(self):
        """Simpan produk ke file dan buang cache indeks SKU."""
        self._indeks_sku = None
        self.storage.simpan_produk(self.produk)

    def cari_sku(self, sku):
        """Cari satu produk berdasarkan SKU persis (binary search). None bila tidak ada."""
        # Bangun indeks terurut hanya bila belum ada (atau sudah dibuang karena data berubah).
        if self._indeks_sku is None:
            self._indeks_sku = merge_sort(self.produk, key=lambda p: p.sku)
        sku = str(sku).strip().upper()
        # Binary search O(log n) pada indeks yang terurut menurut SKU.
        pos = binary_search(self._indeks_sku, sku, key=lambda p: p.sku)
        return self._indeks_sku[pos] if pos >= 0 else None

    def tambah_produk(self, **data):
        """Tambah produk baru. `data` = sku, nama, kategori, harga, hpp, stok."""
        # Validasi dulu; error validasi langsung naik ke pemanggil.
        bersih = validasi_produk(**data)
        # SKU harus unik.
        if self.cari_sku(bersih["sku"]):
            raise ValidasiError(f"SKU {bersih['sku']} sudah dipakai")
        self.produk.append(Produk(**bersih))
        self._simpan_produk()

    def ubah_produk(self, sku_lama, **data):
        """Ubah produk dengan SKU `sku_lama`."""
        produk = self.cari_sku(sku_lama)
        if produk is None:
            raise ValidasiError("Produk tidak ditemukan")
        bersih = validasi_produk(**data)
        if bersih["sku"] != produk.sku and self.cari_sku(bersih["sku"]):
            raise ValidasiError(f"SKU {bersih['sku']} sudah dipakai")
        # Salin tiap nilai baru ke objek produk yang sama (setattr).
        for nama_field, nilai in bersih.items():
            setattr(produk, nama_field, nilai)
        self._simpan_produk()

    def hapus_produk(self, sku):
        """Hapus produk berdasarkan SKU."""
        produk = self.cari_sku(sku)
        if produk is None:
            raise ValidasiError("Produk tidak ditemukan")
        self.produk.remove(produk)
        self._simpan_produk()

    def filter_produk(self, **kriteria):
        """Cari & saring produk memakai **kwargs.

        Kriteria: kata (pencarian kata kunci), kategori, harga_min,
        harga_maks, stok_maks. Nilai None/"" diabaikan.
        """
        # Mulai dari salinan semua produk agar daftar asli tidak terubah.
        hasil = list(self.produk)
        # 'kata' diproses terpisah lewat pencarian kata kunci; sisanya filter lain lewat **kwargs.
        kata = kriteria.pop("kata", "")
        hasil = cari_linear(hasil, kata or "", lambda p: p.teks_cari())
        # Terapkan tiap filter yang diberikan (nilai kosong dilewati).
        for nama, nilai in kriteria.items():
            if nilai is None or nilai == "":
                continue
            if nama not in ATURAN_FILTER:
                raise ValidasiError(f"Filter tidak dikenal: {nama}")
            aturan = ATURAN_FILTER[nama]
            hasil = [p for p in hasil if aturan(p, nilai)]
        return hasil

    def daftar_produk(self, urut=None, terbalik=False, **kriteria):
        """Produk hasil filter (`**kriteria`), lalu diurutkan menurut kolom `urut`."""
        hasil = self.filter_produk(**kriteria)
        if urut:
            hasil = urutkan_objek(hasil, urut, terbalik, KOLOM_URUT_PRODUK)
        return hasil

    def stok_menipis(self, batas=BATAS_STOK_MENIPIS):
        """Daftar produk yang stoknya menipis."""
        return self.filter_produk(stok_maks=batas)

    # ---------------- transaksi ----------------
    def _id_baru(self):
        """Buat ID transaksi berikutnya, misal TRX-0007."""
        nomor = 0
        # Cari nomor terbesar dari ID yang ada (format TRX-0001).
        for t in self.transaksi:
            try:
                nomor = max(nomor, int(t.id.split("-")[1]))
            except (IndexError, ValueError):
                continue  # ID tidak sesuai format: abaikan
        return f"TRX-{nomor + 1:04d}"

    def checkout(self, keranjang, metode, diskon_persen=0, uang=0):
        """Proses pembayaran: validasi, kurangi stok, simpan transaksi.

        Returns:
            (Transaksi, kembalian)
        Raises:
            ValidasiError bila keranjang kosong, metode salah, stok kurang,
            atau uang tunai kurang dari total.
        """
        # --- 1) Validasi dulu sebelum mengubah data apa pun ---
        if keranjang.kosong():
            raise ValidasiError("Keranjang masih kosong")
        if metode not in METODE:
            raise ValidasiError("Metode pembayaran tidak valid")
        # Subtotal, diskon, dan total dihitung di server (angka dari browser tidak dipercaya).
        sub, diskon, total = keranjang.hitung(diskon_persen)
        if metode == "Tunai" and uang < total:
            raise ValidasiError("Uang diterima kurang dari total")
        # Pastikan produk masih ada dan stoknya cukup.
        for produk, qty in keranjang.daftar():
            if self.cari_sku(produk.sku) is not produk:
                raise ValidasiError(f"Produk {produk.nama} sudah tidak tersedia")
            if qty > produk.stok:
                raise ValidasiError(f"Stok {produk.nama} tidak cukup")

        # --- 2) Semua valid: kurangi stok ---
        for produk, qty in keranjang.daftar():
            produk.stok -= qty
        # --- 3) Catat transaksi di memori, lalu simpan permanen ke file ---
        trx = Transaksi(id=self._id_baru(),
                        waktu=datetime.now().strftime("%Y-%m-%d %H:%M"),
                        items=keranjang.ringkas_item(), subtotal=sub, diskon=diskon,
                        total=total, hpp=keranjang.hpp_total(), metode=metode)
        self.transaksi.append(trx)
        self._simpan_produk()
        self.storage.simpan_transaksi(trx)
        # Kembalian hanya relevan untuk pembayaran tunai.
        return trx, (uang - total if metode == "Tunai" else 0)

    def cari_transaksi(self, kata):
        """Cari transaksi berdasarkan kata kunci (ID, waktu, item, metode)."""
        return cari_linear(self.transaksi, kata,
                           lambda t: f"{t.id} {t.waktu} {t.items} {t.metode}")

    def daftar_transaksi(self, kata="", urut="waktu", terbalik=True):
        """Transaksi hasil pencarian kata kunci, diurutkan (default: terbaru dulu)."""
        return urutkan_objek(self.cari_transaksi(kata), urut, terbalik, KOLOM_URUT_TRX)

    def ambil_transaksi(self, id_trx):
        """Satu transaksi berdasarkan ID, atau None."""
        return next((t for t in self.transaksi if t.id == id_trx), None)

    # ---------------- laporan ----------------
    def ringkasan_harian(self):
        """Rekap per tanggal: (tanggal, jumlah_trx, pendapatan, hpp, laba), terbaru dulu."""
        # Kelompokkan transaksi per tanggal: tanggal -> [jumlah, pendapatan, hpp].
        per_hari = {}
        for t in self.transaksi:
            # 10 karakter pertama waktu adalah tanggal 'YYYY-MM-DD'.
            r = per_hari.setdefault(t.waktu[:10], [0, 0, 0])
            r[0] += 1
            r[1] += t.total
            r[2] += t.hpp
        baris = [(tgl, n, pend, hpp, pend - hpp) for tgl, (n, pend, hpp) in per_hari.items()]
        # Tanggal terbaru ditampilkan paling atas.
        return merge_sort(baris, key=lambda r: r[0], reverse=True)

    def ringkasan_total(self):
        """Total keseluruhan: dict jumlah, pendapatan, hpp, laba."""
        # Tanda * membongkar generator menjadi argumen satu per satu (memakai *args).
        pendapatan = hitung_total(*(t.total for t in self.transaksi))
        hpp = hitung_total(*(t.hpp for t in self.transaksi))
        return {"jumlah": len(self.transaksi), "pendapatan": pendapatan,
                "hpp": hpp, "laba": pendapatan - hpp}


def struk_teks(trx, uang=0, kembalian=0):
    """Susun teks struk untuk ditampilkan/dicetak."""
    # Struk disusun baris demi baris lalu digabung dengan newline.
    garis = "-" * 34
    baris = ["   UNICASHIER DIMSUM MENTAI", garis, f"{trx.id}  {trx.waktu}", garis]
    baris += [f"- {item}" for item in trx.items.split("; ")]
    baris += [garis, f"Subtotal : {rupiah(trx.subtotal)}"]
    if trx.diskon:
        baris.append(f"Diskon   : -{rupiah(trx.diskon)}")
    baris.append(f"TOTAL    : {rupiah(trx.total)}")
    baris.append(f"Metode   : {trx.metode}")
    if trx.metode == "Tunai" and uang:
        baris += [f"Tunai    : {rupiah(uang)}", f"Kembali  : {rupiah(kembalian)}"]
    baris += [garis, "   Terima kasih! Selamat menikmati"]
    return "\n".join(baris)
