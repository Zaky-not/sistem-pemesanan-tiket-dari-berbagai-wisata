"""Fungsi tampilan yang dipakai kedua menu."""
from exceptions import AplikasiError


def rupiah(nilai: int) -> str:
    return "Rp" + f"{nilai:,}".replace(",", ".")


def jalankan_menu(judul: str, pilihan: list) -> None:
    """pilihan = list (label, fungsi). Nomor 0 selalu keluar/logout."""
    while True:
        print(f"\n=== {judul} ===")
        for nomor, (label, _) in enumerate(pilihan, 1):
            print(f"{nomor}. {label}")
        print("0. Logout")
        jawaban = input("Pilih: ").strip()
        if jawaban == "0":
            return
        if jawaban not in [str(n) for n in range(1, len(pilihan) + 1)]:
            print("Pilihan tidak tersedia.")
            continue
        try:
            pilihan[int(jawaban) - 1][1]()
        except AplikasiError as error:
            print(f"Gagal: {error}")


def tampilkan_wisata(daftar: list) -> None:
    if not daftar:
        print("Belum ada destinasi.")
    for wisata, tiket in daftar:
        status = "" if wisata.aktif else " [NONAKTIF]"
        print(f"{wisata.id} | {wisata.nama} | {rupiah(tiket.harga)} | sisa {tiket.kuota}{status}")


def tampilkan_pesanan(rincian: list) -> None:
    if not rincian:
        print("Belum ada pemesanan.")
    for pesanan, nama_wisata, bayar in rincian:
        print(f"{pesanan.id} | {pesanan.tanggal} | pemesan {pesanan.id_pengguna} | {nama_wisata} | "
              f"{pesanan.jumlah} x {rupiah(pesanan.harga_satuan)} = {rupiah(pesanan.total)}")
        if bayar:
            print(f"      pembayaran {bayar.id} | {bayar.kode_metode} | {bayar.status.value}")
        else:
            print("      pembayaran: DATA TIDAK LENGKAP, hubungi admin")
