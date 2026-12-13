"""Buat, batalkan, dan tampilkan pesanan."""
from datetime import datetime

from exceptions import AksesDitolakError, DataTidakDitemukanError
from models.akun import Akun, Izin
from models.pemesanan import Pemesanan
from repositories.repository import Repository
from services.pembayaran_port import PembayaranPort


class PemesananService:
    """Aturan kuota: dikurangi saat pesanan dibuat, kembali saat dibatalkan."""

    def __init__(self, repo_pemesanan: Repository, repo_tiket: Repository,
                 repo_wisata: Repository, pembayaran_service: PembayaranPort):
        self._pemesanan = repo_pemesanan
        self._tiket = repo_tiket
        self._wisata = repo_wisata
        self._pembayaran = pembayaran_service

    def _tiket_aktif(self, id_wisata: str):
        if not self._wisata.cari(id_wisata).aktif:
            raise DataTidakDitemukanError("Wisata ini sudah tidak tersedia.")
        for tiket in self._tiket.semua():
            if tiket.id_wisata == id_wisata:
                return tiket
        raise DataTidakDitemukanError("Tiket untuk wisata ini tidak ada.")

    def hitung_total(self, id_wisata: str, jumlah) -> int:
        """Pratinjau total sekaligus cek kuota; tidak mengubah file."""
        tiket = self._tiket_aktif(id_wisata)
        total = tiket.hitung_total(jumlah)
        tiket.kurangi_kuota(jumlah)  # hanya pada objek di memori
        return total

    def pesan(self, aktor: Akun, id_wisata: str, jumlah, kode_metode: str) -> tuple:
        """Mengembalikan (Pemesanan, Pembayaran)."""
        aktor.wajib_punya(Izin.PESAN_TIKET)
        self._pembayaran.metode(kode_metode)
        tiket = self._tiket_aktif(id_wisata)
        tiket.kurangi_kuota(jumlah)
        pemesanan = Pemesanan(self._pemesanan.id_baru(), aktor.id, tiket.id, int(jumlah),
                              tiket.harga, datetime.now().strftime("%Y-%m-%d %H:%M"))
        # Kuota ditulis lebih dulu: jika proses terputus, tiket tidak terjual berlebih.
        self._tiket.perbarui(tiket)
        self._pemesanan.tambah(pemesanan)
        return pemesanan, self._pembayaran.buat(pemesanan, kode_metode)

    def batalkan(self, aktor: Akun, id_pemesanan: str) -> None:
        pemesanan = self._pemesanan.cari(id_pemesanan)
        if not aktor.punya_izin(Izin.KELOLA_PEMBAYARAN):
            aktor.wajib_punya(Izin.PESAN_TIKET)
            if pemesanan.id_pengguna != aktor.id:
                raise AksesDitolakError("Ini bukan pesanan Anda.")
        tiket = self._tiket.cari(pemesanan.id_tiket)
        # Status diubah dulu (menolak pesanan LUNAS/DIBATALKAN), baru kuota kembali.
        self._pembayaran.tandai_batal(pemesanan.id)
        tiket.tambah_kuota(pemesanan.jumlah)
        self._tiket.perbarui(tiket)

    def riwayat(self, aktor: Akun) -> list:
        aktor.wajib_punya(Izin.LIHAT_RIWAYAT)
        return self._rincian([p for p in self._pemesanan.semua() if p.id_pengguna == aktor.id])

    def semua(self, aktor: Akun) -> list:
        aktor.wajib_punya(Izin.LIHAT_SEMUA_DATA)
        return self._rincian(self._pemesanan.semua())

    def _rincian(self, daftar: list) -> list:
        """List (Pemesanan, nama wisata, Pembayaran atau None)."""
        nama = {w.id: w.nama for w in self._wisata.semua()}
        tiket = {t.id: nama.get(t.id_wisata, "?") for t in self._tiket.semua()}
        return [(p, tiket.get(p.id_tiket, "?"), self._pembayaran.untuk_pemesanan(p.id))
                for p in daftar]
