"""Data pembayaran dan statusnya."""
from enum import Enum

from exceptions import ValidasiError


class StatusPembayaran(Enum):
    """Satu-satunya sumber status transaksi."""

    MENUNGGU = "MENUNGGU"
    LUNAS = "LUNAS"
    DIBATALKAN = "DIBATALKAN"


class Pembayaran:
    """Metode, total, dan perubahan status."""

    def __init__(self, id_pembayaran: str, id_pemesanan: str, kode_metode: str,
                 total: int, status: StatusPembayaran = StatusPembayaran.MENUNGGU):
        self._id = id_pembayaran
        self._id_pemesanan = id_pemesanan
        self._kode_metode = kode_metode
        self._total = total
        self.__status = status

    @property
    def id(self) -> str:
        return self._id

    @property
    def id_pemesanan(self) -> str:
        return self._id_pemesanan

    @property
    def kode_metode(self) -> str:
        return self._kode_metode

    @property
    def total(self) -> int:
        return self._total

    @property
    def status(self) -> StatusPembayaran:
        return self.__status

    def lunasi(self) -> None:
        self.__ubah_status(StatusPembayaran.LUNAS)

    def batalkan(self) -> None:
        self.__ubah_status(StatusPembayaran.DIBATALKAN)

    def __ubah_status(self, status_baru: StatusPembayaran) -> None:
        """Hanya transaksi MENUNGGU yang boleh berubah."""
        if self.__status != StatusPembayaran.MENUNGGU:
            raise ValidasiError(f"Transaksi sudah {self.__status.value}, tidak bisa diubah.")
        self.__status = status_baru
