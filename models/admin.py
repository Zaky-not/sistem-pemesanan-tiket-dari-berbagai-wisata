"""Akun pengelola sistem."""
from models.akun import Akun, Izin


class Admin(Akun):
    """Mengelola destinasi, tiket, pembayaran, dan melihat semua data."""

    @property
    def role(self) -> str:
        return "admin"

    def hak_akses(self) -> set:
        return {Izin.KELOLA_WISATA, Izin.KELOLA_PEMBAYARAN, Izin.LIHAT_SEMUA_DATA}
