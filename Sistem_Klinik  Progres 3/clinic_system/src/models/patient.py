"""ADT Pasien. Setiap pasien membawa linked list riwayat pemeriksaannya."""
from src.structures.linked_list import SinglyLinkedList
from src.utils import validator as v


class Patient:
    ID_PREFIX = "P"

    def __init__(self, id_pasien, nama, umur, alamat, kontak):
        self.id_pasien = v.validate_id(id_pasien, self.ID_PREFIX, "ID Pasien")
        self.nama = v.validate_name(nama, "Nama pasien")
        self.umur = v.validate_age(umur)
        self.alamat = v.validate_text(alamat, "Alamat", min_len=3, max_len=100)
        self.kontak = v.validate_phone(kontak)
        self.riwayat = SinglyLinkedList()      # Linked List: riwayat pemeriksaan

    def update(self, nama=None, umur=None, alamat=None, kontak=None):
        """Ubah field yang diberikan secara atomik (None = tidak diubah)."""
        # Validasi semua nilai lebih dahulu agar error tidak meninggalkan perubahan parsial.
        new_nama = v.validate_name(nama, "Nama pasien") if nama is not None else self.nama
        new_umur = v.validate_age(umur) if umur is not None else self.umur
        new_alamat = (v.validate_text(alamat, "Alamat", min_len=3, max_len=100)
                      if alamat is not None else self.alamat)
        new_kontak = v.validate_phone(kontak) if kontak is not None else self.kontak
        self.nama, self.umur = new_nama, new_umur
        self.alamat, self.kontak = new_alamat, new_kontak

    def __str__(self):
        return (f"{self.id_pasien} | {self.nama} | {self.umur} th | "
                f"{self.alamat} | {self.kontak}")
