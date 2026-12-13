"""Fungsi validasi data masukan. Dipakai service dan menu."""
import re

from exceptions import ValidasiError


def teks_wajib(nilai: str, nama_kolom: str) -> str:
    nilai = nilai.strip()
    if not nilai:
        raise ValidasiError(f"{nama_kolom} tidak boleh kosong.")
    return nilai


def bilangan_bulat(nilai, nama_kolom: str, minimal: int = 0) -> int:
    """Menerima int atau teks berisi angka; menolak desimal."""
    teks = str(nilai).strip()
    if not re.fullmatch(r"[0-9]{1,12}", teks):
        raise ValidasiError(f"{nama_kolom} harus berupa bilangan bulat (maksimal 12 digit).")
    angka = int(teks)
    if angka < minimal:
        raise ValidasiError(f"{nama_kolom} minimal {minimal}.")
    return angka


def username(nilai: str) -> str:
    nilai = nilai.strip().lower()
    if not re.fullmatch(r"[a-z0-9_]{3,20}", nilai):
        raise ValidasiError("Username 3-20 karakter: huruf, angka, atau garis bawah.")
    return nilai


def password(nilai: str) -> str:
    if len(nilai) < 8:
        raise ValidasiError("Password minimal 8 karakter.")
    return nilai


def no_telepon(nilai: str) -> str:
    nilai = nilai.strip()
    if not re.fullmatch(r"[0-9]{8,15}", nilai):
        raise ValidasiError("Nomor telepon harus 8-15 digit angka.")
    return nilai
