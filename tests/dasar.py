"""Persiapan bersama: setiap tes memakai folder data sementara."""
import tempfile
import unittest

from main import rakit_service
from services.auth_service import ADMIN_PASSWORD, ADMIN_USERNAME


class TesDasar(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = folder.name
        self.muat_ulang()
        self.auth.siapkan_admin_awal()
        self.wisata.siapkan_data_awal()
        self.auth.registrasi("budi", "rahasia123", "Budi", "081234567890")
        self.budi = self.auth.login("budi", "rahasia123")
        self.admin = self.auth.login(ADMIN_USERNAME, ADMIN_PASSWORD)

    def muat_ulang(self):
        """Buat objek baru yang membaca file yang sama."""
        self.auth, self.wisata, self.pemesanan, self.pembayaran = rakit_service(self.folder)

    def kuota(self, id_wisata="W001"):
        return self.wisata.detail(id_wisata, termasuk_nonaktif=True)[1].kuota

    def isi_file(self):
        from pathlib import Path
        return {p.name: p.read_text(encoding="utf-8") for p in Path(self.folder).iterdir()}
