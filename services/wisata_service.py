"""Kelola destinasi, harga, dan kuota."""
from exceptions import DataTidakDitemukanError, ValidasiError
from models.akun import Akun, Izin
from models.pembayaran import StatusPembayaran
from models.tiket import Tiket
from models.wisata import Wisata
from repositories.repository import Repository

DATA_AWAL = [
    ("Wisata A", "Lokasi A", "Destinasi contoh A", 25_000, 100),
    ("Wisata B", "Lokasi B", "Destinasi contoh B", 35_000, 100),
    ("Wisata C", "Lokasi C", "Destinasi contoh C", 50_000, 100),
]


class WisataService:
    """Setiap destinasi punya tepat satu tiket."""

    def __init__(self, repo_wisata: Repository, repo_tiket: Repository,
                 repo_pemesanan: Repository, repo_pembayaran: Repository):
        self._wisata = repo_wisata
        self._tiket = repo_tiket
        self._pemesanan = repo_pemesanan
        self._pembayaran = repo_pembayaran

    def siapkan_data_awal(self) -> None:
        if self._wisata.semua() or self._tiket.semua():
            return
        for data in DATA_AWAL:
            self._simpan_baru(*data)

    def daftar(self, termasuk_nonaktif: bool = False) -> list:
        """List pasangan (Wisata, Tiket)."""
        tiket = {t.id_wisata: t for t in self._tiket.semua()}
        return [(w, tiket[w.id]) for w in self._wisata.semua()
                if w.id in tiket and (w.aktif or termasuk_nonaktif)]

    def detail(self, id_wisata: str, termasuk_nonaktif: bool = False) -> tuple:
        for wisata, tiket in self.daftar(termasuk_nonaktif):
            if wisata.id == id_wisata:
                return wisata, tiket
        raise DataTidakDitemukanError(f"Wisata '{id_wisata}' tidak ditemukan.")

    def tambah(self, aktor: Akun, nama, lokasi, deskripsi, harga, kuota) -> Wisata:
        aktor.wajib_punya(Izin.KELOLA_WISATA)
        return self._simpan_baru(nama, lokasi, deskripsi, harga, kuota)

    def _simpan_baru(self, nama, lokasi, deskripsi, harga, kuota) -> Wisata:
        # Kedua objek dibuat (dan divalidasi) sebelum ada yang disimpan.
        wisata = Wisata(self._wisata.id_baru(), nama, lokasi, deskripsi)
        tiket = Tiket(self._tiket.id_baru(), wisata.id, harga, kuota)
        self._wisata.tambah(wisata)
        self._tiket.tambah(tiket)
        return wisata

    def ubah(self, aktor: Akun, id_wisata, nama, lokasi, deskripsi, aktif: bool) -> None:
        aktor.wajib_punya(Izin.KELOLA_WISATA)
        wisata = self._wisata.cari(id_wisata)
        wisata.nama, wisata.lokasi, wisata.deskripsi, wisata.aktif = nama, lokasi, deskripsi, aktif
        self._wisata.perbarui(wisata)

    def ubah_harga(self, aktor: Akun, id_wisata: str, harga) -> None:
        aktor.wajib_punya(Izin.KELOLA_WISATA)
        tiket = self.detail(id_wisata, termasuk_nonaktif=True)[1]
        tiket.harga = harga
        self._tiket.perbarui(tiket)

    def ubah_kuota(self, aktor: Akun, id_wisata: str, kuota) -> None:
        """Kuota = sisa tiket yang masih bisa dipesan."""
        aktor.wajib_punya(Izin.KELOLA_WISATA)
        tiket = self.detail(id_wisata, termasuk_nonaktif=True)[1]
        tiket.kuota = kuota
        self._tiket.perbarui(tiket)

    def hapus(self, aktor: Akun, id_wisata: str) -> str:
        """Mengembalikan 'dihapus' atau 'dinonaktifkan'."""
        aktor.wajib_punya(Izin.KELOLA_WISATA)
        wisata, tiket = self.detail(id_wisata, termasuk_nonaktif=True)
        pesanan = {p.id for p in self._pemesanan.semua() if p.id_tiket == tiket.id}
        if any(b.id_pemesanan in pesanan and b.status == StatusPembayaran.MENUNGGU
               for b in self._pembayaran.semua()):
            raise ValidasiError("Masih ada pesanan belum lunas untuk wisata ini.")
        if pesanan:
            wisata.aktif = False
            self._wisata.perbarui(wisata)
            return "dinonaktifkan"
        self._wisata.hapus(wisata.id)
        self._tiket.hapus(tiket.id)
        return "dihapus"
