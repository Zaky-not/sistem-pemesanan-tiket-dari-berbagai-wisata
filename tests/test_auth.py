"""Tes login, registrasi, dan hak akses."""
import unittest

from exceptions import AksesDitolakError, AutentikasiError, ValidasiError
from tests.dasar import TesDasar


class TesAuth(TesDasar):
    def test_login_benar(self):
        self.assertEqual(self.budi.role, "pengguna")
        self.assertEqual(self.admin.role, "admin")

    def test_password_salah_dan_username_tidak_ada(self):
        for username, password in [("budi", "salah12345"), ("tidakada", "rahasia123")]:
            with self.assertRaises(AutentikasiError):
                self.auth.login(username, password)

    def test_password_tidak_disimpan_polos(self):
        self.assertNotIn("rahasia123", self.isi_file()["akun.csv"])

    def test_registrasi_tidak_valid_ditolak(self):
        for data in [("BUDI", "rahasia123", "B", "081234567890"),   # sudah dipakai
                     ("ani", "pendek", "Ani", "081234567890"),
                     ("ani", "rahasia123", " ", "081234567890"),
                     ("ani", "rahasia123", "Ani", "abc")]:
            with self.assertRaises(ValidasiError):
                self.auth.registrasi(*data)

    def test_pengguna_tidak_bisa_akses_fungsi_admin(self):
        sebelum = self.isi_file()
        aksi = [
            lambda: self.wisata.tambah(self.budi, "X", "Y", "Z", 1000, 1),
            lambda: self.wisata.ubah(self.budi, "W001", "X", "Y", "Z", True),
            lambda: self.wisata.ubah_harga(self.budi, "W001", 1),
            lambda: self.wisata.ubah_kuota(self.budi, "W001", 999),
            lambda: self.wisata.hapus(self.budi, "W001"),
            lambda: self.auth.daftar_pengguna(self.budi),
            lambda: self.pemesanan.semua(self.budi),
            lambda: self.pembayaran.semua(self.budi),
            lambda: self.pembayaran.konfirmasi_tunai(self.budi, "B001"),
        ]
        for fungsi in aksi:
            with self.assertRaises(AksesDitolakError):
                fungsi()
        self.assertEqual(self.isi_file(), sebelum)

    def test_admin_tidak_bisa_memesan(self):
        with self.assertRaises(AksesDitolakError):
            self.pemesanan.pesan(self.admin, "W001", 1, "TRANSFER")
        with self.assertRaises(AksesDitolakError):
            self.pemesanan.riwayat(self.admin)


if __name__ == "__main__":
    unittest.main()
