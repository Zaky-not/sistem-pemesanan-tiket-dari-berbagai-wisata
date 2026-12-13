"""Tiket satu destinasi."""
import validasi
from exceptions import KuotaTidakCukupError


class Tiket:
    """Harga tetap, sisa kuota, dan perhitungan total."""

    def __init__(self, id_tiket: str, id_wisata: str, harga: int, kuota: int):
        self._id = id_tiket
        self._id_wisata = id_wisata
        self.harga = harga
        self.kuota = kuota

    @property
    def id(self) -> str:
        return self._id

    @property
    def id_wisata(self) -> str:
        return self._id_wisata

    @property
    def harga(self) -> int:
        return self.__harga

    @harga.setter
    def harga(self, nilai: int) -> None:
        self.__harga = validasi.bilangan_bulat(nilai, "Harga", minimal=1)

    @property
    def kuota(self) -> int:
        return self.__kuota

    @kuota.setter
    def kuota(self, nilai: int) -> None:
        self.__kuota = validasi.bilangan_bulat(nilai, "Kuota", minimal=0)

    def hitung_total(self, jumlah: int) -> int:
        return self.harga * validasi.bilangan_bulat(jumlah, "Jumlah tiket", minimal=1)

    def kurangi_kuota(self, jumlah: int) -> None:
        jumlah = validasi.bilangan_bulat(jumlah, "Jumlah tiket", minimal=1)
        if jumlah > self.kuota:
            raise KuotaTidakCukupError(f"Kuota tidak cukup. Sisa tiket: {self.kuota}.")
        self.kuota -= jumlah

    def tambah_kuota(self, jumlah: int) -> None:
        self.kuota += validasi.bilangan_bulat(jumlah, "Jumlah tiket", minimal=1)
