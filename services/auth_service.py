"""Registrasi, login, hashing, admin awal, daftar pengguna."""
import hashlib
import hmac
import secrets

import validasi
from exceptions import AutentikasiError, ValidasiError
from models.admin import Admin
from models.akun import Akun, Izin
from models.pengguna import Pengguna
from repositories.repository import Repository

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "Admin#12345"  # hanya untuk pengujian tugas
ITERASI = 100_000


class AuthService:
    """Autentikasi dan data akun."""

    def __init__(self, repo_akun: Repository):
        self._repo = repo_akun

    @staticmethod
    def _hash(password: str, salt: str = None) -> str:
        """Format hasil: salt$hash (PBKDF2-SHA256)."""
        salt = salt or secrets.token_hex(16)
        digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), ITERASI)
        return f"{salt}${digest.hex()}"

    def _cari_username(self, username: str):
        return next((a for a in self._repo.semua() if a.username == username), None)

    def registrasi(self, username: str, password: str, nama: str, no_telepon: str) -> Pengguna:
        """Registrasi publik selalu menghasilkan role pengguna."""
        username = validasi.username(username)
        if self._cari_username(username):
            raise ValidasiError("Username sudah dipakai.")
        akun = Pengguna(self._repo.id_baru(), username, self._hash(validasi.password(password)),
                        validasi.teks_wajib(nama, "Nama"), validasi.no_telepon(no_telepon))
        self._repo.tambah(akun)
        return akun

    def login(self, username: str, password: str) -> Akun:
        akun = self._cari_username(username.strip().lower())
        if akun is not None:
            salt = akun.password_hash.split("$")[0]
            if hmac.compare_digest(self._hash(password, salt), akun.password_hash):
                return akun
        raise AutentikasiError("Username atau password salah.")

    def siapkan_admin_awal(self) -> None:
        akun = self._repo.semua()
        if any(a.role == "admin" for a in akun):
            return
        if any(a.username == ADMIN_USERNAME for a in akun):
            raise ValidasiError("Username 'admin' dipakai akun non-admin. Periksa akun.csv.")
        self._repo.tambah(Admin(self._repo.id_baru(), ADMIN_USERNAME,
                                self._hash(ADMIN_PASSWORD), "Administrator"))

    def daftar_pengguna(self, aktor: Akun) -> list:
        aktor.wajib_punya(Izin.LIHAT_SEMUA_DATA)
        return [a for a in self._repo.semua() if a.role == "pengguna"]
