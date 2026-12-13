"""Buat, bayar, konfirmasi, dan tampilkan pembayaran."""
from exceptions import AksesDitolakError, DataTidakDitemukanError, ValidasiError
from models.akun import Akun, Izin
from models.metode_pembayaran import MetodePembayaran
from models.pembayaran import Pembayaran
from models.pemesanan import Pemesanan
from repositories.repository import Repository
from services.pembayaran_port import PembayaranPort


class PembayaranService(PembayaranPort):
    """Mengelola status pembayaran."""

    def __init__(self, repo_pembayaran: Repository, repo_pemesanan: Repository, daftar_metode: list):
        self._pembayaran = repo_pembayaran
        self._pemesanan = repo_pemesanan
        self._metode = {m.kode: m for m in daftar_metode}

    def daftar_metode(self) -> list:
        return list(self._metode.values())

    def metode(self, kode: str) -> MetodePembayaran:
        if kode not in self._metode:
            raise ValidasiError("Metode pembayaran tidak tersedia.")
        return self._metode[kode]

    def buat(self, pemesanan: Pemesanan, kode_metode: str) -> Pembayaran:
        """Dipanggil PemesananService; total diambil dari pemesanan, bukan input."""
        pembayaran = Pembayaran(self._pembayaran.id_baru(), pemesanan.id,
                                self.metode(kode_metode).kode, pemesanan.total)
        self._pembayaran.tambah(pembayaran)
        return pembayaran

    def untuk_pemesanan(self, id_pemesanan: str):
        return next((b for b in self._pembayaran.semua() if b.id_pemesanan == id_pemesanan), None)

    def bayar(self, aktor: Akun, id_pembayaran: str) -> Pembayaran:
        """Simulasi bayar oleh pemilik pesanan (bukan tunai)."""
        aktor.wajib_punya(Izin.PESAN_TIKET)
        pembayaran = self._pembayaran.cari(id_pembayaran)
        if self._pemesanan.cari(pembayaran.id_pemesanan).id_pengguna != aktor.id:
            raise AksesDitolakError("Ini bukan pesanan Anda.")
        if self.metode(pembayaran.kode_metode).butuh_konfirmasi_admin:
            raise ValidasiError("Pembayaran tunai dikonfirmasi admin di lokasi.")
        return self._lunasi(pembayaran)

    def konfirmasi_tunai(self, aktor: Akun, id_pembayaran: str) -> Pembayaran:
        aktor.wajib_punya(Izin.KELOLA_PEMBAYARAN)
        pembayaran = self._pembayaran.cari(id_pembayaran)
        if not self.metode(pembayaran.kode_metode).butuh_konfirmasi_admin:
            raise ValidasiError("Metode ini dibayar sendiri oleh pengguna.")
        return self._lunasi(pembayaran)

    def _lunasi(self, pembayaran: Pembayaran) -> Pembayaran:
        pembayaran.lunasi()
        self._pembayaran.perbarui(pembayaran)
        return pembayaran

    def tandai_batal(self, id_pemesanan: str) -> None:
        """Dipanggil PemesananService setelah hak akses diperiksa."""
        pembayaran = self.untuk_pemesanan(id_pemesanan)
        if pembayaran is None:
            raise DataTidakDitemukanError("Data pembayaran pesanan ini tidak ada.")
        pembayaran.batalkan()
        self._pembayaran.perbarui(pembayaran)

    def semua(self, aktor: Akun) -> list:
        aktor.wajib_punya(Izin.LIHAT_SEMUA_DATA)
        return self._pembayaran.semua()
