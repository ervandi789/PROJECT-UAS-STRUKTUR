"""Tiket antrean dengan prioritas triase yang ditetapkan petugas."""


class QueueTicket:
    PRIORITY_RANK = {"DARURAT": 0, "SEGERA": 1, "REGULER": 2}

    def __init__(self, nomor, id_pasien, keluhan, prioritas="REGULER"):
        self.nomor = int(nomor)
        self.id_pasien = str(id_pasien).strip().upper()
        self.keluhan = str(keluhan).strip()
        self.prioritas = self.normalize_priority(prioritas)

    @classmethod
    def normalize_priority(cls, value):
        """Validasi dan normalkan kategori triase; default tetap REGULER."""
        key = str(value or "REGULER").strip().upper()
        aliases = {
            "1": "DARURAT", "URGENT": "DARURAT", "EMERGENCY": "DARURAT",
            "2": "SEGERA", "URGENT-NON-DARURAT": "SEGERA",
            "3": "REGULER", "NORMAL": "REGULER", "BIASA": "REGULER",
        }
        key = aliases.get(key, key)
        if key not in cls.PRIORITY_RANK:
            raise ValueError("Prioritas harus DARURAT, SEGERA, atau REGULER.")
        return key

    @property
    def priority_rank(self):
        return self.PRIORITY_RANK[self.prioritas]

    def __str__(self):
        return f"#{self.nomor:03d}({self.id_pasien})[{self.prioritas}]"

    def detail(self):
        return (f"Antrean #{self.nomor:03d} | Pasien {self.id_pasien} | "
                f"Prioritas: {self.prioritas} | Keluhan: {self.keluhan}")
