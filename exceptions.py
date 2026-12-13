"""Error khusus aplikasi agar menu bisa menampilkan pesan yang jelas."""


class AplikasiError(Exception):
    """Induk semua error aplikasi."""


class ValidasiError(AplikasiError):
    """Data masukan tidak valid."""


class AutentikasiError(AplikasiError):
    """Username atau password salah."""


class AksesDitolakError(AplikasiError):
    """Akun tidak memiliki izin."""


class KuotaTidakCukupError(AplikasiError):
    """Jumlah tiket melebihi sisa kuota."""


class DataTidakDitemukanError(AplikasiError):
    """ID data tidak ditemukan."""
