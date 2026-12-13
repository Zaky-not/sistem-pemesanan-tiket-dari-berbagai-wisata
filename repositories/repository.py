"""Kontrak penyimpanan yang dipakai service."""
from abc import ABC, abstractmethod


class Repository(ABC):
    """Operasi data tanpa bergantung pada jenis penyimpanan."""

    @abstractmethod
    def semua(self) -> list:
        """Semua objek."""

    @abstractmethod
    def cari(self, id_data: str):
        """Objek dengan ID tersebut; DataTidakDitemukanError jika tidak ada."""

    @abstractmethod
    def tambah(self, objek) -> None:
        """Simpan objek baru."""

    @abstractmethod
    def perbarui(self, objek) -> None:
        """Simpan perubahan objek."""

    @abstractmethod
    def hapus(self, id_data: str) -> None:
        """Hapus objek."""

    @abstractmethod
    def id_baru(self) -> str:
        """ID unik berikutnya."""
