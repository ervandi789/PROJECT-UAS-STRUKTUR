"""ADT Ruang pelayanan (akan menjadi simpul Graph pada minggu berikutnya)."""
from src.utils import validator as v


class Room:
    ID_PREFIX = "R"

    def __init__(self, id_ruang, nama):
        self.id_ruang = v.validate_id(id_ruang, self.ID_PREFIX, "ID Ruang")
        self.nama = v.validate_text(nama, "Nama ruang", min_len=3, max_len=40)

    def __str__(self):
        return f"{self.id_ruang} | {self.nama}"
