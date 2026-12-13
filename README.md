
# Sistem Pemesanan Tiket Wisata

Aplikasi terminal (CLI) Python untuk memesan tiket wisata, dengan dua aktor: Pengguna dan Admin. Proyek akhir mata kuliah Pemrograman Berorientasi Objek.

## Identitas dan Kontribusi Anggota Kelompok

| No. | Nama Anggota | NIM | File/Class yang Dikerjakan |
|---|---|---|---|
| 1 | Muhammad Albar Al-Zaky | F1E325043 | main.py, AuthService, integrasi PemesananService, pengujian aplikasi |
| 2 | Ibnu Ubaidillah | F1E325054 | Wisata, Tiket, Pemesanan, WisataService, fitur pemesanan |
| 3 | Dafa Islami Haris | F1E325038 | Pembayaran, MetodePembayaran, TransferBank, EWallet, TunaiDiLokasi, PembayaranService, CsvRepository|

**Pekerjaan bersama (integrasi, pengujian, dokumentasi):** [diisi sesuai kenyataan]



## Tujuan

Menerapkan empat pilar OOP dan prinsip SOLID pada aplikasi pemesanan tiket yang datanya tersimpan permanen di CSV.

## Fitur Pengguna

- Registrasi, login, logout.
- Daftar dan detail destinasi, harga, serta sisa kuota.
- Pesan tiket, total dihitung otomatis, pilih metode pembayaran.
- Riwayat pemesanan dan status pembayaran milik sendiri.
- Bayar pesanan tertunda dan batalkan pesanan yang belum lunas.

## Fitur Admin

- Login, logout, menu administrasi.
- Tambah, ubah, hapus destinasi; ubah harga dan kuota.
- Lihat seluruh pengguna, pemesanan, dan pembayaran.
- Konfirmasi pembayaran tunai; batalkan pesanan yang belum lunas.

## Teknologi

Python 3 (diuji pada 3.13), hanya library bawaan: `csv`, `hashlib`, `hmac`, `secrets`, `getpass`, `abc`, `enum`, `unittest`. Tanpa database.

## Cara Menjalankan

```bash
cd pemesanan_tiket_wisata
python main.py        # di Linux/macOS: python3 main.py
```

Saat pertama dijalankan, aplikasi membuat akun admin dan tiga destinasi contoh: Wisata A Rp25.000, Wisata B Rp35.000, Wisata C Rp50.000 (kuota 100). Destinasi contoh dibuat lagi jika `wisata.csv` dan `tiket.csv` sama-sama kosong.

## Login dan Registrasi

- **Registrasi:** menu `2`. Username 3-20 karakter (huruf, angka, `_`), password minimal 8 karakter, telepon 8-15 digit.
- **Login:** menu `1`. Role dibaca dari data akun dan menentukan menu yang dibuka.
- Saat mengetik password, karakter memang tidak tampil.

**Akun Admin awal (hanya untuk pengujian):** username `admin`, password `Admin#12345`.

## Cara Menjalankan Pengujian

```bash
python -m unittest -v
```

Tes memakai folder sementara, jadi isi `data/` tidak berubah.

## Struktur Folder

```text
pemesanan_tiket_wisata/
├── main.py              # merakit objek dan menu awal
├── validasi.py          # validasi data masukan
├── exceptions.py        # error aplikasi
├── models/              # akun, pengguna, admin, wisata, tiket,
│                        # pemesanan, pembayaran, metode_pembayaran
├── repositories/        # repository (abstrak), csv_repository, pabrik
├── services/            # auth, wisata, pemesanan, pembayaran
├── tampilan/            # umum, menu_pengguna, menu_admin
├── data/                # lima file CSV
└── tests/               # dasar, test_auth, test_pemesanan
```

## Aturan Bisnis

- Kuota adalah **sisa tiket yang bisa dipesan**. Dikurangi saat pesanan dibuat (status MENUNGGU) dan dikembalikan saat dibatalkan.
- Status: `MENUNGGU` → `LUNAS` atau `DIBATALKAN`. Status akhir tidak bisa diubah.
- Transfer Bank dan E-Wallet dibayar pengguna (simulasi). Tunai dikonfirmasi admin.
- Harga disimpan di pesanan (`harga_satuan`), sehingga perubahan harga tidak mengubah transaksi lama.
- Hapus destinasi: ditolak jika ada pesanan belum lunas, dinonaktifkan jika punya riwayat, dihapus jika belum pernah dipesan.

## Class Diagram

```mermaid
classDiagram
    class Akun {
        <<abstract>>
        +id
        +username
        +password_hash
        +nama
        +role* str
        +hak_akses()* set
        +punya_izin(izin) bool
        +wajib_punya(izin)
    }
    class Pengguna {
        +no_telepon
        +role str
        +hak_akses() set
    }
    class Admin {
        +role str
        +hak_akses() set
    }
    class Wisata {
        +id
        +nama
        +lokasi
        +deskripsi
        +aktif
    }
    class Tiket {
        +id
        +id_wisata
        +harga
        +kuota
        +hitung_total(jumlah) int
        +kurangi_kuota(jumlah)
        +tambah_kuota(jumlah)
    }
    class Pemesanan {
        +id
        +id_pengguna
        +id_tiket
        +jumlah
        +harga_satuan
        +tanggal
        +total
    }
    class Pembayaran {
        +id
        +id_pemesanan
        +kode_metode
        +total
        +status
        +lunasi()
        +batalkan()
    }
    class MetodePembayaran {
        <<abstract>>
        +kode* str
        +nama* str
        +butuh_konfirmasi_admin* bool
        +instruksi(total)* str
    }
    Akun <|-- Pengguna
    Akun <|-- Admin
    Akun ..> Izin
    MetodePembayaran <|-- TransferBank
    MetodePembayaran <|-- EWallet
    MetodePembayaran <|-- TunaiDiLokasi
    Pembayaran --> StatusPembayaran
    Wisata "1" -- "1" Tiket : id_wisata
    Pengguna "1" -- "0..*" Pemesanan : id_pengguna
    Tiket "1" -- "0..*" Pemesanan : id_tiket
    Pemesanan "1" -- "1" Pembayaran : id_pemesanan
```

```mermaid
classDiagram
    class Repository {
        <<abstract>>
        +semua()* list
        +cari(id_data)* object
        +tambah(objek)*
        +perbarui(objek)*
        +hapus(id_data)*
        +id_baru()* str
    }
    class AuthService {
        +registrasi(username, password, nama, no_telepon)
        +login(username, password)
        +siapkan_admin_awal()
        +daftar_pengguna(aktor)
    }
    class WisataService {
        +siapkan_data_awal()
        +daftar(termasuk_nonaktif)
        +detail(id_wisata, termasuk_nonaktif)
        +tambah(aktor, nama, lokasi, deskripsi, harga, kuota)
        +ubah(aktor, id_wisata, nama, lokasi, deskripsi, aktif)
        +ubah_harga(aktor, id_wisata, harga)
        +ubah_kuota(aktor, id_wisata, kuota)
        +hapus(aktor, id_wisata)
    }
    class PemesananService {
        +hitung_total(id_wisata, jumlah)
        +pesan(aktor, id_wisata, jumlah, kode_metode)
        +batalkan(aktor, id_pemesanan)
        +riwayat(aktor)
        +semua(aktor)
    }
    class PembayaranService {
        +daftar_metode()
        +metode(kode)
        +buat(pemesanan, kode_metode)
        +untuk_pemesanan(id_pemesanan)
        +bayar(aktor, id_pembayaran)
        +konfirmasi_tunai(aktor, id_pembayaran)
        +tandai_batal(id_pemesanan)
        +semua(aktor)
    }
    Repository <|-- CsvRepository
    AuthService --> Repository
    WisataService --> Repository
    PemesananService --> Repository
    PemesananService --> PembayaranService
    PembayaranService --> Repository
    PembayaranService --> MetodePembayaran
```

## Tanggung Jawab Class

| Class | Tanggung jawab |
|---|---|
| `Akun` | Identitas dan pemeriksaan izin (abstrak) |
| `Pengguna`, `Admin` | Menentukan role dan hak akses masing-masing |
| `Izin`, `StatusPembayaran` | Daftar nilai tetap (enum) |
| `Wisata` | Informasi destinasi dan validasinya |
| `Tiket` | Harga, kuota, hitung total |
| `Pemesanan` | Catatan pesanan yang hanya bisa dibaca |
| `Pembayaran` | Status transaksi dan perubahannya |
| `MetodePembayaran` dan turunannya | Perilaku tiap metode bayar |
| `Repository`, `CsvRepository` | Kontrak dan implementasi penyimpanan |
| `AuthService` | Registrasi, login, hashing |
| `WisataService` | Pengelolaan destinasi dan tiket |
| `PemesananService` | Pesan, batalkan, riwayat |
| `PembayaranService` | Bayar dan konfirmasi |
| `AplikasiError` dan turunannya | Jenis kesalahan aplikasi |

Fungsi di `repositories/pabrik.py` mengubah objek menjadi baris CSV dan sebaliknya.

## Interaksi Objek: Contoh Pemesanan

1. `menu_pengguna` meminta ID wisata, jumlah, dan metode.
2. `PemesananService.pesan()` memanggil `akun.wajib_punya(Izin.PESAN_TIKET)`.
3. `Tiket.kurangi_kuota()` menolak jumlah yang melebihi kuota.
4. `CsvRepository` menyimpan tiket, lalu objek `Pemesanan`.
5. `PembayaranService.buat()` menyimpan `Pembayaran` dengan total dari pesanan.

## Penerapan Empat Pilar OOP

- **Encapsulation:** `Tiket.__harga`, `Tiket.__kuota`, `Pembayaran.__status`, dan `Akun.__password_hash` diakses lewat property atau method yang menjaga aturan.
- **Inheritance:** `Pengguna` dan `Admin` mewarisi identitas dan `wajib_punya()` dari `Akun`.
- **Polymorphism:** `akun.hak_akses()` dan `metode.instruksi()` memberi hasil berbeda sesuai class objeknya.
- **Abstraction:** `Akun`, `MetodePembayaran`, dan `Repository` memakai `ABC` dan `abstractmethod`.

## SOLID

- **Single Responsibility:** model, service, repository, dan tampilan dipisah.
- **Open/Closed:** metode bayar baru cukup berupa class baru yang didaftarkan di `rakit_service()`.
- **Dependency Inversion:** service menerima `Repository` lewat constructor; class konkret dirakit di `main.py`.

## Keamanan dan Batasan

- Password disimpan sebagai salt dan hash PBKDF2-SHA256.
- Hanya untuk satu aplikasi yang berjalan pada satu waktu; tidak ada penguncian file.
- Satu pesanan menulis beberapa file. Jika aplikasi mati di tengah proses, data bisa tidak lengkap.
- Pesanan MENUNGGU menahan kuota sampai dibayar atau dibatalkan.
- File CSV bisa diedit langsung oleh siapa pun yang punya akses ke folder.
- Kredensial admin awal tertulis di kode dan belum ada fitur ganti password.
- Pembayaran hanya simulasi.

