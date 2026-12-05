"""ADT Pemeriksaan (satu kunjungan pasien ke dokter)."""
from src.utils import validator as v


class Examination:
    ID_PREFIX = "E"

    def __init__(self, id_pemeriksaan, id_pasien, id_dokter, tanggal, keluhan, status="Selesai"):
        self.id_pemeriksaan = v.validate_id(id_pemeriksaan, self.ID_PREFIX, "ID Pemeriksaan")
        self.id_pasien = v.validate_id(id_pasien, "P", "ID Pasien")
        self.id_dokter = v.validate_id(id_dokter, "D", "ID Dokter")
        self.tanggal = v.validate_date(tanggal)
        self.keluhan = v.validate_text(keluhan, "Keluhan", min_len=3, max_len=100)
        self.status = v.validate_status(status)

    def update(self, tanggal=None, keluhan=None, status=None):
        new_tanggal = v.validate_date(tanggal) if tanggal is not None else self.tanggal
        new_keluhan = (v.validate_text(keluhan, "Keluhan", min_len=3, max_len=100)
                       if keluhan is not None else self.keluhan)
        new_status = v.validate_status(status) if status is not None else self.status
        self.tanggal, self.keluhan, self.status = new_tanggal, new_keluhan, new_status

    def __str__(self):
        return (f"{self.id_pemeriksaan} | {self.tanggal} | Dokter {self.id_dokter} | "
                f"{self.keluhan} | {self.status}")
