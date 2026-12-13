"""Menu CLI admin. Hanya input dan output; aturan ada di service."""
from tampilan.umum import jalankan_menu, rupiah, tampilkan_pesanan, tampilkan_wisata


def menu_admin(akun, auth_service, wisata_service, pemesanan_service, pembayaran_service) -> None:
    def daftar():
        tampilkan_wisata(wisata_service.daftar(termasuk_nonaktif=True))

    def pilih_id():
        daftar()
        return input("ID wisata: ").strip().upper()

    def tambah():
        wisata = wisata_service.tambah(
            akun, input("Nama: "), input("Lokasi: "), input("Deskripsi: "),
            input("Harga (Rp, tanpa titik): "), input("Kuota: "))
        print(f"Wisata {wisata.id} ditambahkan.")

    def ubah():
        id_wisata = pilih_id()
        lama, _ = wisata_service.detail(id_wisata, termasuk_nonaktif=True)
        print("Kosongkan jika tidak diubah.")
        nama = input(f"Nama [{lama.nama}]: ").strip() or lama.nama
        lokasi = input(f"Lokasi [{lama.lokasi}]: ").strip() or lama.lokasi
        deskripsi = input(f"Deskripsi [{lama.deskripsi}]: ").strip() or lama.deskripsi
        jawab = input("Aktif? (y/t): ").strip().lower()
        aktif = {"y": True, "t": False}.get(jawab, lama.aktif)
        wisata_service.ubah(akun, id_wisata, nama, lokasi, deskripsi, aktif)
        print("Data wisata diperbarui.")

    def hapus():
        id_wisata = pilih_id()
        if input("Yakin hapus? (y/t): ").strip().lower() == "y":
            print(f"Wisata {wisata_service.hapus(akun, id_wisata)}.")

    def ubah_harga():
        wisata_service.ubah_harga(akun, pilih_id(), input("Harga baru: "))
        print("Harga diperbarui.")

    def ubah_kuota():
        wisata_service.ubah_kuota(akun, pilih_id(), input("Sisa kuota baru: "))
        print("Kuota diperbarui.")

    def lihat_pengguna():
        pengguna = auth_service.daftar_pengguna(akun)
        if not pengguna:
            print("Belum ada pengguna.")
        for p in pengguna:
            print(f"{p.id} | {p.username} | {p.nama} | {p.no_telepon}")

    def lihat_pesanan():
        tampilkan_pesanan(pemesanan_service.semua(akun))

    def lihat_pembayaran():
        data = pembayaran_service.semua(akun)
        if not data:
            print("Belum ada pembayaran.")
        for b in data:
            print(f"{b.id} | {b.id_pemesanan} | {b.kode_metode} | {rupiah(b.total)} | {b.status.value}")

    def konfirmasi():
        lihat_pembayaran()
        pembayaran_service.konfirmasi_tunai(akun, input("ID pembayaran (B...): ").strip().upper())
        print("Pembayaran tunai dikonfirmasi: LUNAS")

    def batalkan():
        lihat_pesanan()
        pemesanan_service.batalkan(akun, input("ID pemesanan (P...): ").strip().upper())
        print("Pesanan dibatalkan dan kuota dikembalikan.")

    jalankan_menu("Menu Admin", [
        ("Lihat destinasi", daftar),
        ("Tambah destinasi", tambah),
        ("Ubah informasi destinasi", ubah),
        ("Hapus destinasi", hapus),
        ("Ubah harga tiket", ubah_harga),
        ("Ubah kuota tiket", ubah_kuota),
        ("Lihat pengguna", lihat_pengguna),
        ("Lihat pemesanan", lihat_pesanan),
        ("Lihat pembayaran", lihat_pembayaran),
        ("Konfirmasi pembayaran tunai", konfirmasi),
        ("Batalkan pesanan belum lunas", batalkan),
    ])
