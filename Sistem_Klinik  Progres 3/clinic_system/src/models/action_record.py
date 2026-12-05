"""Catatan aksi yang disimpan di Stack untuk fitur undo."""


class ActionRecord:
    TAMBAH_PASIEN = "TAMBAH_PASIEN"
    HAPUS_PASIEN = "HAPUS_PASIEN"
    UBAH_PASIEN = "UBAH_PASIEN"
    TAMBAH_DOKTER = "TAMBAH_DOKTER"
    HAPUS_DOKTER = "HAPUS_DOKTER"
    UBAH_DOKTER = "UBAH_DOKTER"
    TAMBAH_ANTREAN = "TAMBAH_ANTREAN"
    BATAL_ANTREAN = "BATAL_ANTREAN"
    UBAH_PRIORITAS_ANTREAN = "UBAH_PRIORITAS_ANTREAN"
    TAMBAH_PEMERIKSAAN = "TAMBAH_PEMERIKSAAN"
    HAPUS_PEMERIKSAAN = "HAPUS_PEMERIKSAAN"
    UBAH_PEMERIKSAAN = "UBAH_PEMERIKSAAN"
    TAMBAH_RUANG = "TAMBAH_RUANG"
    HAPUS_RUANG = "HAPUS_RUANG"
    HUBUNG_RUANG = "HUBUNG_RUANG"

    def __init__(self, jenis, payload, keterangan):
        self.jenis = jenis
        self.payload = payload
        self.keterangan = keterangan

    def __str__(self):
        return f"[{self.jenis}] {self.keterangan}"
