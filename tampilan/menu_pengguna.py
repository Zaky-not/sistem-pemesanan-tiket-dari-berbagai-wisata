"""Menu CLI pengguna. Hanya input dan output; aturan ada di service."""
from tampilan.umum import jalankan_menu, rupiah, tampilkan_pesanan, tampilkan_wisata


def menu_pengguna(akun, wisata_service, pemesanan_service, pembayaran_service) -> None:
    def daftar():
        tampilkan_wisata(wisata_service.daftar())

    def detail():
        daftar()
        wisata, tiket = wisata_service.detail(input("ID wisata: ").strip().upper())
        print(f"\n{wisata.nama}\nLokasi    : {wisata.lokasi}\nDeskripsi : {wisata.deskripsi}"
              f"\nHarga     : {rupiah(tiket.harga)}\nSisa tiket: {tiket.kuota}")

    def pesan():
        daftar()
        id_wisata = input("ID wisata: ").strip().upper()
        _, tiket = wisata_service.detail(id_wisata)
        print(f"Harga {rupiah(tiket.harga)}, sisa {tiket.kuota} tiket.")
        jumlah = input("Jumlah tiket: ").strip()
        total = pemesanan_service.hitung_total(id_wisata, jumlah)
        metode = pembayaran_service.daftar_metode()
        for nomor, m in enumerate(metode, 1):
            print(f"{nomor}. {m.nama}")
        pilih = input("Metode pembayaran: ").strip()
        if pilih not in [str(n) for n in range(1, len(metode) + 1)]:
            print("Metode tidak tersedia. Pemesanan dibatalkan.")
            return
        dipilih = metode[int(pilih) - 1]
        print(f"Total: {rupiah(total)}")
        if input("Buat pesanan? (y/t): ").strip().lower() != "y":
            print("Pemesanan dibatalkan.")
            return
        _, bayar = pemesanan_service.pesan(akun, id_wisata, jumlah, dipilih.kode)
        print(f"Pesanan {bayar.id_pemesanan} dibuat, total {rupiah(bayar.total)}.")
        print(dipilih.instruksi(bayar.total))
        if not dipilih.butuh_konfirmasi_admin and input("Bayar sekarang? (y/t): ").strip().lower() == "y":
            pembayaran_service.bayar(akun, bayar.id)
            print("Pembayaran berhasil. Status: LUNAS")
        else:
            print("Status: MENUNGGU")

    def riwayat():
        tampilkan_pesanan(pemesanan_service.riwayat(akun))

    def bayar_tertunda():
        riwayat()
        hasil = pembayaran_service.bayar(akun, input("ID pembayaran (B...): ").strip().upper())
        print(f"Pembayaran berhasil. Status: {hasil.status.value}")

    def batalkan():
        riwayat()
        pemesanan_service.batalkan(akun, input("ID pemesanan (P...): ").strip().upper())
        print("Pesanan dibatalkan dan kuota dikembalikan.")

    jalankan_menu(f"Menu Pengguna - {akun.nama}", [
        ("Daftar destinasi, harga, dan kuota", daftar),
        ("Detail destinasi", detail),
        ("Pesan tiket", pesan),
        ("Riwayat dan status pembayaran", riwayat),
        ("Bayar pesanan tertunda", bayar_tertunda),
        ("Batalkan pesanan", batalkan),
    ])
