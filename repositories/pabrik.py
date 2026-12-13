"""Pemetaan objek <-> baris CSV dan pembuatan kelima repository."""
from pathlib import Path

from models.admin import Admin
from models.pembayaran import Pembayaran, StatusPembayaran
from models.pemesanan import Pemesanan
from models.pengguna import Pengguna
from models.tiket import Tiket
from models.wisata import Wisata
from repositories.csv_repository import CsvRepository


def _akun_ke_baris(a):
    return {"id_akun": a.id, "username": a.username, "password_hash": a.password_hash,
            "nama": a.nama, "no_telepon": getattr(a, "no_telepon", ""), "role": a.role}


def _akun_dari_baris(b):
    if b["role"] == "admin":
        return Admin(b["id_akun"], b["username"], b["password_hash"], b["nama"])
    if b["role"] == "pengguna":
        return Pengguna(b["id_akun"], b["username"], b["password_hash"], b["nama"], b["no_telepon"])
    raise ValueError(f"role tidak dikenal: {b['role']}")


def buat_repository(folder) -> dict:
    folder = Path(folder)

    def repo(nama, awalan, kolom, ke_baris, dari_baris):
        return CsvRepository(folder / f"{nama}.csv", kolom.split(","), awalan, ke_baris, dari_baris)

    return {
        "akun": repo("akun", "A", "id_akun,username,password_hash,nama,no_telepon,role",
                     _akun_ke_baris, _akun_dari_baris),
        "wisata": repo(
            "wisata", "W", "id_wisata,nama,lokasi,deskripsi,aktif",
            lambda w: {"id_wisata": w.id, "nama": w.nama, "lokasi": w.lokasi,
                       "deskripsi": w.deskripsi, "aktif": int(w.aktif)},
            lambda b: Wisata(b["id_wisata"], b["nama"], b["lokasi"], b["deskripsi"], b["aktif"] == "1")),
        "tiket": repo(
            "tiket", "T", "id_tiket,id_wisata,harga,kuota",
            lambda t: {"id_tiket": t.id, "id_wisata": t.id_wisata, "harga": t.harga, "kuota": t.kuota},
            lambda b: Tiket(b["id_tiket"], b["id_wisata"], b["harga"], b["kuota"])),
        "pemesanan": repo(
            "pemesanan", "P", "id_pemesanan,id_pengguna,id_tiket,jumlah,harga_satuan,tanggal",
            lambda p: {"id_pemesanan": p.id, "id_pengguna": p.id_pengguna, "id_tiket": p.id_tiket,
                       "jumlah": p.jumlah, "harga_satuan": p.harga_satuan, "tanggal": p.tanggal},
            lambda b: Pemesanan(b["id_pemesanan"], b["id_pengguna"], b["id_tiket"],
                                int(b["jumlah"]), int(b["harga_satuan"]), b["tanggal"])),
        "pembayaran": repo(
            "pembayaran", "B", "id_pembayaran,id_pemesanan,kode_metode,total,status",
            lambda p: {"id_pembayaran": p.id, "id_pemesanan": p.id_pemesanan,
                       "kode_metode": p.kode_metode, "total": p.total, "status": p.status.value},
            lambda b: Pembayaran(b["id_pembayaran"], b["id_pemesanan"], b["kode_metode"],
                                 int(b["total"]), StatusPembayaran(b["status"]))),
    }
