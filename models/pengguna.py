"""Akun pemesan tiket."""
from models.akun import Akun, Izin


class Pengguna(Akun):
    """Boleh memesan tiket dan melihat riwayat sendiri."""

    def __init__(self, id_akun, username, password_hash, nama, no_telepon: str):
        super().__init__(id_akun, username, password_hash, nama)
        self._no_telepon = no_telepon

    @property
    def no_telepon(self) -> str:
        return self._no_telepon

    @property
    def role(self) -> str:
        return "pengguna"

    def hak_akses(self) -> set:
        return {Izin.PESAN_TIKET, Izin.LIHAT_RIWAYAT}
