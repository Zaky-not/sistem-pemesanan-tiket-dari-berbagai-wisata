"""Metode pembayaran (simulasi)."""
from abc import ABC, abstractmethod


class MetodePembayaran(ABC):
    """Kontrak semua metode pembayaran."""

    @property
    @abstractmethod
    def kode(self) -> str:
        """Kode yang disimpan di CSV."""

    @property
    @abstractmethod
    def nama(self) -> str:
        """Nama yang ditampilkan di menu."""

    @property
    @abstractmethod
    def butuh_konfirmasi_admin(self) -> bool:
        """True jika hanya admin yang boleh menyatakan lunas."""

    @abstractmethod
    def instruksi(self, total: int) -> str:
        """Petunjuk pembayaran untuk pengguna."""


class TransferBank(MetodePembayaran):
    """Dibayar pengguna lewat simulasi transfer."""

    kode = "TRANSFER"
    nama = "Transfer Bank"
    butuh_konfirmasi_admin = False

    def instruksi(self, total: int) -> str:
        return f"Transfer Rp{total:,} ke rekening simulasi 000-000-000.".replace(",", ".")


class EWallet(MetodePembayaran):
    """Dibayar pengguna lewat simulasi e-wallet."""

    kode = "EWALLET"
    nama = "E-Wallet"
    butuh_konfirmasi_admin = False

    def instruksi(self, total: int) -> str:
        return f"Bayar Rp{total:,} lewat e-wallet (simulasi).".replace(",", ".")


class TunaiDiLokasi(MetodePembayaran):
    """Dikonfirmasi admin di lokasi."""

    kode = "TUNAI"
    nama = "Tunai di Lokasi"
    butuh_konfirmasi_admin = True

    def instruksi(self, total: int) -> str:
        return f"Siapkan Rp{total:,} dan bayar di lokasi. Admin akan mengonfirmasi.".replace(",", ".")
