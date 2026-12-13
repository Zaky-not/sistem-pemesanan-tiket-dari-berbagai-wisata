"""Data pemesanan."""


class Pemesanan:
    """Pemesan, tiket, jumlah, harga satuan saat dipesan, tanggal. Hanya bisa dibaca."""

    def __init__(self, id_pemesanan: str, id_pengguna: str, id_tiket: str,
                 jumlah: int, harga_satuan: int, tanggal: str):
        self._id = id_pemesanan
        self._id_pengguna = id_pengguna
        self._id_tiket = id_tiket
        self._jumlah = jumlah
        self._harga_satuan = harga_satuan
        self._tanggal = tanggal

    @property
    def id(self) -> str:
        return self._id

    @property
    def id_pengguna(self) -> str:
        return self._id_pengguna

    @property
    def id_tiket(self) -> str:
        return self._id_tiket

    @property
    def jumlah(self) -> int:
        return self._jumlah

    @property
    def harga_satuan(self) -> int:
        return self._harga_satuan

    @property
    def tanggal(self) -> str:
        return self._tanggal

    @property
    def total(self) -> int:
        return self._jumlah * self._harga_satuan
