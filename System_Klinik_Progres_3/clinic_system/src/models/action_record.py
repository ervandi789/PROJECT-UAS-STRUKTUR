"Catatan aksi yang disimpan di Stack untuk fitur undo."


class ActionRecord:
    TAMBAH_PASIEN = "TAMBAH PASIEN"
    HAPUS_PASIEN = "HAPUS PASIEN"
    UBAH_PASIEN = "UBAH PASIEN"
    TAMBAH_DOKTER = "TAMBAH DOKTER"
    HAPUS_DOKTER = "HAPUS DOKTER"
    UBAH_DOKTER = "UBAH DOKTER"
    TAMBAH_ANTREAN = "TAMBAH ANTREAN"
    BATAL_ANTREAN = "BATAL ANTREAN"
    UBAH_PRIORITAS_ANTREAN = "UBAH_PRIORITAS ANTREAN"
    TAMBAH_PEMERIKSAAN = "TAMBAH PEMERIKSAAN"
    HAPUS_PEMERIKSAAN = "HAPUS PEMERIKSAAN"
    UBAH_PEMERIKSAAN = "UBAH PEMERIKSAAN"
    TAMBAH_RUANG = "TAMBAH RUANG"
    HAPUS_RUANG = "HAPUS RUANG"
    HUBUNG_RUANG = "HUBUNG RUANG"

    def __init__(self, jenis, payload, keterangan):
        self.jenis = jenis
        self.payload = payload
        self.keterangan = keterangan

    def __str__(self):
        return f"[{self.jenis}] {self.keterangan}"
