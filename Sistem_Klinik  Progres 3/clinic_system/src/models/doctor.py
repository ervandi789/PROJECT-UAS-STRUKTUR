"""ADT Dokter."""
from src.utils import validator as v


class Doctor:
    ID_PREFIX = "D"

    def __init__(self, id_dokter, nama, spesialisasi):
        self.id_dokter = v.validate_id(id_dokter, self.ID_PREFIX, "ID Dokter")
        self.nama = v.validate_name(nama, "Nama dokter")
        self.spesialisasi = v.validate_text(spesialisasi, "Spesialisasi", min_len=3, max_len=40)

    def update(self, nama=None, spesialisasi=None):
        """Ubah data dokter secara atomik setelah seluruh nilai lolos validasi."""
        new_nama = v.validate_name(nama, "Nama dokter") if nama is not None else self.nama
        new_spesialisasi = (
            v.validate_text(spesialisasi, "Spesialisasi", min_len=3, max_len=40)
            if spesialisasi is not None else self.spesialisasi
        )
        self.nama, self.spesialisasi = new_nama, new_spesialisasi

    def __str__(self):
        return f"{self.id_dokter} | {self.nama} | {self.spesialisasi}"
