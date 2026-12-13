"""Titik masuk aplikasi: merakit repository, service, dan menu awal."""
from getpass import getpass
from pathlib import Path

from exceptions import AplikasiError
from models.akun import Izin
from models.metode_pembayaran import EWallet, TransferBank, TunaiDiLokasi
from repositories.pabrik import buat_repository
from services.auth_service import AuthService
from services.pembayaran_service import PembayaranService
from services.pemesanan_service import PemesananService
from services.wisata_service import WisataService
from tampilan.menu_admin import menu_admin
from tampilan.menu_pengguna import menu_pengguna

FOLDER_DATA = Path(__file__).parent / "data"


def rakit_service(folder_data) -> tuple:
    """Satu-satunya tempat class konkret disambungkan."""
    repo = buat_repository(folder_data)
    auth = AuthService(repo["akun"])
    wisata = WisataService(repo["wisata"], repo["tiket"], repo["pemesanan"], repo["pembayaran"])
    pembayaran = PembayaranService(repo["pembayaran"], repo["pemesanan"],
                                   [TransferBank(), EWallet(), TunaiDiLokasi()])
    pemesanan = PemesananService(repo["pemesanan"], repo["tiket"], repo["wisata"], pembayaran)
    return auth, wisata, pemesanan, pembayaran


def main() -> None:
    auth, wisata, pemesanan, pembayaran = rakit_service(FOLDER_DATA)
    try:
        auth.siapkan_admin_awal()
        wisata.siapkan_data_awal()
    except AplikasiError as error:
        print(f"Aplikasi tidak bisa dimulai: {error}")
        return

    while True:
        print("\n=== Sistem Pemesanan Tiket Wisata ===\n1. Login\n2. Registrasi\n0. Keluar")
        pilih = input("Pilih: ").strip()
        try:
            if pilih == "0":
                break
            if pilih == "1":
                akun = auth.login(input("Username: "), getpass("Password: "))
                if akun.punya_izin(Izin.KELOLA_WISATA):
                    menu_admin(akun, auth, wisata, pemesanan, pembayaran)
                else:
                    menu_pengguna(akun, wisata, pemesanan, pembayaran)
                print("Anda sudah logout.")
            elif pilih == "2":
                auth.registrasi(input("Username: "), getpass("Password (min. 8): "),
                                input("Nama lengkap: "), input("Nomor telepon: "))
                print("Registrasi berhasil. Silakan login.")
            else:
                print("Pilihan tidak tersedia.")
        except AplikasiError as error:
            print(f"Gagal: {error}")
    print("Sampai jumpa.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nAplikasi ditutup.")
