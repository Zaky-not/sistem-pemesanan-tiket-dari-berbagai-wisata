"""Class dasar akun dan daftar izin."""
from abc import ABC, abstractmethod
from enum import Enum, auto

from exceptions import AksesDitolakError


class Izin(Enum):
    """Daftar hak akses."""

    PESAN_TIKET = auto()
    LIHAT_RIWAYAT = auto()
    KELOLA_WISATA = auto()
    KELOLA_PEMBAYARAN = auto()
    LIHAT_SEMUA_DATA = auto()


class Akun(ABC):
    """Identitas, hash password, dan pemeriksaan izin."""

    def __init__(self, id_akun: str, username: str, password_hash: str, nama: str):
        self._id = id_akun
        self._username = username
        self.__password_hash = password_hash
        self._nama = nama

    @property
    def id(self) -> str:
        return self._id

    @property
    def username(self) -> str:
        return self._username

    @property
    def password_hash(self) -> str:
        return self.__password_hash

    @property
    def nama(self) -> str:
        return self._nama

    @property
    @abstractmethod
    def role(self) -> str:
        """Nama role yang disimpan di CSV."""

    @abstractmethod
    def hak_akses(self) -> set:
        """Kumpulan Izin milik role ini."""

    def punya_izin(self, izin: Izin) -> bool:
        return izin in self.hak_akses()

    def wajib_punya(self, izin: Izin) -> None:
        if not self.punya_izin(izin):
            raise AksesDitolakError("Anda tidak memiliki akses ke fitur ini.")
