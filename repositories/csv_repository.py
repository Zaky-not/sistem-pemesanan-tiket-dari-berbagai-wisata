"""Implementasi Repository dengan modul csv."""
import csv
import os
from pathlib import Path

from exceptions import AplikasiError, DataTidakDitemukanError, ValidasiError
from repositories.repository import Repository


class CsvRepository(Repository):
    """Membaca dan menulis satu file CSV.

    ke_baris mengubah objek menjadi dict; dari_baris sebaliknya.
    Dengan dua fungsi ini satu class cukup untuk semua jenis data.
    """

    def __init__(self, path, kolom: list, awalan_id: str, ke_baris, dari_baris):
        self._path = Path(path)
        self._kolom = kolom
        self._awalan = awalan_id
        self._ke_baris = ke_baris
        self._dari_baris = dari_baris

    def semua(self) -> list:
        if not self._path.exists() or self._path.stat().st_size == 0:
            return []
        try:
            with self._path.open(newline="", encoding="utf-8") as file:
                pembaca = csv.DictReader(file)
                if pembaca.fieldnames != self._kolom:
                    raise ValueError("header tidak sesuai")
                return [self._dari_baris(baris) for baris in pembaca]
        except (OSError, csv.Error, KeyError, ValueError, TypeError, AttributeError, AplikasiError) as error:
            raise ValidasiError(f"File {self._path.name} rusak atau tidak terbaca: {error}") from error

    def cari(self, id_data: str):
        for objek in self.semua():
            if objek.id == id_data:
                return objek
        raise DataTidakDitemukanError(f"Data dengan ID '{id_data}' tidak ditemukan.")

    def tambah(self, objek) -> None:
        data = self.semua()
        if any(lama.id == objek.id for lama in data):
            raise ValidasiError(f"ID {objek.id} sudah dipakai.")
        self._tulis(data + [objek])

    def perbarui(self, objek) -> None:
        self.cari(objek.id)
        self._tulis([objek if lama.id == objek.id else lama for lama in self.semua()])

    def hapus(self, id_data: str) -> None:
        self.cari(id_data)
        self._tulis([objek for objek in self.semua() if objek.id != id_data])

    def id_baru(self) -> str:
        try:
            nomor = [int(objek.id[len(self._awalan):]) for objek in self.semua()]
        except ValueError as error:
            raise ValidasiError(f"Ada ID tidak valid di {self._path.name}.") from error
        return f"{self._awalan}{max(nomor, default=0) + 1:03d}"

    def _tulis(self, data: list) -> None:
        """Tulis ke file sementara lalu ganti file lama sekaligus."""
        self._path.parent.mkdir(parents=True, exist_ok=True)
        sementara = self._path.with_suffix(".tmp")
        try:
            with sementara.open("w", newline="", encoding="utf-8") as file:
                penulis = csv.DictWriter(file, fieldnames=self._kolom)
                penulis.writeheader()
                penulis.writerows(self._ke_baris(objek) for objek in data)
            os.replace(sementara, self._path)
        except OSError as error:
            raise ValidasiError(f"Gagal menyimpan {self._path.name}: {error}") from error
