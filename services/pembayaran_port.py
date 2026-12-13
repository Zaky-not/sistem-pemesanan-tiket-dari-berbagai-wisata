"""Kontrak layanan pembayaran yang dibutuhkan PemesananService."""
from abc import ABC, abstractmethod

from models.metode_pembayaran import MetodePembayaran
from models.pembayaran import Pembayaran
from models.pemesanan import Pemesanan


class PembayaranPort(ABC):
    """Abstraksi agar layanan pemesanan tidak terikat implementasi pembayaran."""

    @abstractmethod
    def metode(self, kode: str) -> MetodePembayaran:
        """Ambil metode pembayaran berdasarkan kode."""

    @abstractmethod
    def buat(self, pemesanan: Pemesanan, kode_metode: str) -> Pembayaran:
        """Buat pembayaran untuk sebuah pemesanan."""

    @abstractmethod
    def untuk_pemesanan(self, id_pemesanan: str):
        """Ambil pembayaran yang terkait dengan pemesanan."""

    @abstractmethod
    def tandai_batal(self, id_pemesanan: str) -> None:
        """Batalkan pembayaran dari pemesanan."""
