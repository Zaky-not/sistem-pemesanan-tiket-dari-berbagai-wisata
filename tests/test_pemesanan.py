"""Tes pemesanan, pembayaran, harga, dan penyimpanan."""
import unittest
from pathlib import Path

from exceptions import (AksesDitolakError, DataTidakDitemukanError,
                        KuotaTidakCukupError, ValidasiError)
from models.pembayaran import StatusPembayaran
from tests.dasar import TesDasar


class TesPemesanan(TesDasar):
    def pesan(self, jumlah=3, metode="TRANSFER"):
        return self.pemesanan.pesan(self.budi, "W001", jumlah, metode)

    def test_pemesanan_berhasil_dan_total_benar(self):
        pesanan, bayar = self.pesan()
        self.assertEqual((pesanan.total, bayar.total), (75_000, 75_000))
        self.assertEqual(bayar.status, StatusPembayaran.MENUNGGU)
        self.assertEqual(self.kuota(), 97)
        self.assertEqual(len(self.pemesanan.riwayat(self.budi)), 1)

    def test_melebihi_kuota_atau_input_salah_tidak_mengubah_file(self):
        sebelum = self.isi_file()
        with self.assertRaises(KuotaTidakCukupError):
            self.pesan(101)
        for jumlah in [0, -1, "1.5", "abc", ""]:
            with self.assertRaises(ValidasiError):
                self.pesan(jumlah)
        with self.assertRaises(ValidasiError):
            self.pesan(1, "KARTU")
        self.assertEqual(self.isi_file(), sebelum)

    def test_seluruh_kuota_boleh_dipesan(self):
        self.pesan(100)
        self.assertEqual(self.kuota(), 0)
        with self.assertRaises(KuotaTidakCukupError):
            self.pesan(1)

    def test_pembayaran_berhasil_dan_tidak_bisa_dua_kali(self):
        _, bayar = self.pesan()
        self.assertEqual(self.pembayaran.bayar(self.budi, bayar.id).status, StatusPembayaran.LUNAS)
        with self.assertRaises(ValidasiError):
            self.pembayaran.bayar(self.budi, bayar.id)

    def test_tunai_hanya_dikonfirmasi_admin(self):
        _, bayar = self.pesan(1, "TUNAI")
        with self.assertRaises(ValidasiError):
            self.pembayaran.bayar(self.budi, bayar.id)
        hasil = self.pembayaran.konfirmasi_tunai(self.admin, bayar.id)
        self.assertEqual(hasil.status, StatusPembayaran.LUNAS)

    def test_batal_mengembalikan_kuota_sekali_saja(self):
        pesanan, _ = self.pesan()
        self.pemesanan.batalkan(self.budi, pesanan.id)
        self.assertEqual(self.kuota(), 100)
        with self.assertRaises(ValidasiError):
            self.pemesanan.batalkan(self.budi, pesanan.id)
        self.assertEqual(self.kuota(), 100)

    def test_pesanan_lunas_tidak_bisa_dibatalkan(self):
        pesanan, bayar = self.pesan()
        self.pembayaran.bayar(self.budi, bayar.id)
        with self.assertRaises(ValidasiError):
            self.pemesanan.batalkan(self.admin, pesanan.id)
        self.assertEqual(self.kuota(), 97)

    def test_pengguna_lain_tidak_bisa_melihat_membayar_membatalkan(self):
        pesanan, bayar = self.pesan()
        self.auth.registrasi("ani", "rahasia123", "Ani", "081111111111")
        ani = self.auth.login("ani", "rahasia123")
        self.assertEqual(self.pemesanan.riwayat(ani), [])
        with self.assertRaises(AksesDitolakError):
            self.pembayaran.bayar(ani, bayar.id)
        with self.assertRaises(AksesDitolakError):
            self.pemesanan.batalkan(ani, pesanan.id)

    def test_data_tetap_ada_setelah_dimuat_ulang(self):
        pesanan, bayar = self.pesan()
        self.pembayaran.bayar(self.budi, bayar.id)
        self.muat_ulang()
        budi = self.auth.login("budi", "rahasia123")
        [(tersimpan, nama, status)] = self.pemesanan.riwayat(budi)
        self.assertEqual((tersimpan.id, nama, status.status),
                         (pesanan.id, "Wisata A", StatusPembayaran.LUNAS))
        self.assertEqual(self.kuota(), 97)

    def test_admin_ubah_harga_pengguna_lihat_harga_baru(self):
        lama, _ = self.pesan(1)
        self.wisata.ubah_harga(self.admin, "W001", 30_000)
        self.muat_ulang()
        self.assertEqual(self.wisata.detail("W001")[1].harga, 30_000)
        self.assertEqual(self.pesan(2)[0].total, 60_000)
        self.assertEqual(self.pemesanan.riwayat(self.budi)[0][0].total, lama.total)

    def test_harga_dan_kuota_tidak_valid_ditolak(self):
        for fungsi, nilai in [(self.wisata.ubah_harga, 0), (self.wisata.ubah_harga, "abc"),
                              (self.wisata.ubah_kuota, -5)]:
            with self.assertRaises(ValidasiError):
                fungsi(self.admin, "W001", nilai)

    def test_tambah_ubah_hapus_wisata(self):
        baru = self.wisata.tambah(self.admin, "Pantai, Indah", "Bali", 'Pasir "putih"', 10_000, 5)
        self.wisata.ubah(self.admin, baru.id, "Pantai Baru", "Bali", "Bagus", True)
        self.muat_ulang()
        self.assertEqual(self.wisata.detail(baru.id)[0].nama, "Pantai Baru")
        self.assertEqual(self.wisata.hapus(self.admin, baru.id), "dihapus")
        with self.assertRaises(DataTidakDitemukanError):
            self.wisata.detail(baru.id, termasuk_nonaktif=True)

    def test_hapus_wisata_yang_pernah_dipesan(self):
        _, bayar = self.pesan()
        with self.assertRaises(ValidasiError):
            self.wisata.hapus(self.admin, "W001")
        self.pembayaran.bayar(self.budi, bayar.id)
        self.assertEqual(self.wisata.hapus(self.admin, "W001"), "dinonaktifkan")
        with self.assertRaises(DataTidakDitemukanError):
            self.pesan(1)
        self.assertEqual(self.pemesanan.riwayat(self.budi)[0][1], "Wisata A")

    def test_file_hilang_kosong_dan_rusak(self):
        path = Path(self.folder) / "pemesanan.csv"
        path.unlink(missing_ok=True)
        self.assertEqual(self.pemesanan.riwayat(self.budi), [])
        path.write_text("")
        self.assertEqual(self.pemesanan.riwayat(self.budi), [])
        path.write_text("salah,header\n1,2\n")
        with self.assertRaises(ValidasiError):
            self.pemesanan.riwayat(self.budi)


if __name__ == "__main__":
    unittest.main()
