"""Destinasi wisata."""
import validasi


class Wisata:
    """Nama, lokasi, deskripsi, dan status aktif."""

    def __init__(self, id_wisata: str, nama: str, lokasi: str, deskripsi: str, aktif: bool = True):
        self._id = id_wisata
        self.nama = nama
        self.lokasi = lokasi
        self.deskripsi = deskripsi
        self.aktif = aktif

    @property
    def id(self) -> str:
        return self._id

    @property
    def nama(self) -> str:
        return self._nama

    @nama.setter
    def nama(self, nilai: str) -> None:
        self._nama = validasi.teks_wajib(nilai, "Nama wisata")

    @property
    def lokasi(self) -> str:
        return self._lokasi

    @lokasi.setter
    def lokasi(self, nilai: str) -> None:
        self._lokasi = validasi.teks_wajib(nilai, "Lokasi")

    @property
    def deskripsi(self) -> str:
        return self._deskripsi

    @deskripsi.setter
    def deskripsi(self, nilai: str) -> None:
        self._deskripsi = validasi.teks_wajib(nilai, "Deskripsi")

    @property
    def aktif(self) -> bool:
        return self._aktif

    @aktif.setter
    def aktif(self, nilai: bool) -> None:
        self._aktif = bool(nilai)
