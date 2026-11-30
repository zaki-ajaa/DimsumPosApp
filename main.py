"""main.py - titik masuk aplikasi UniCashier Dimsum Mentai.

Jalankan:  python main.py   (browser terbuka otomatis)
"""
# os: akses sistem operasi, di sini untuk menyusun path berkas/folder dan membuat folder.
import os

# modul internal services.py: logika bisnis kasir (TokoService) dan fungsi bantu.
from kasir.services import TokoService
# modul internal storage.py: penyimpanan data ke berkas CSV.
from kasir.storage import Storage
# modul internal web.py: server HTTP dan rute JSON API.
from kasir.web import AplikasiWeb


def main():
    """Siapkan penyimpanan & service, lalu jalankan server web lokal."""
    # Folder data berada di samping main.py, jadi tidak bergantung dari mana program dijalankan.
    folder_data = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
    # Storage = baca/tulis file; TokoService = logika bisnis yang memakai Storage.
    service = TokoService(Storage(folder_data))
    # Jalankan server; browser terbuka otomatis ke alamat aplikasi.
    AplikasiWeb(service).jalankan()


if __name__ == "__main__":
    main()
