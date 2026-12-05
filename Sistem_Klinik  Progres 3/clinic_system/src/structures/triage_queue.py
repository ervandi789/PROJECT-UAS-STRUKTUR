"""Antrean triase yang tersusun dari tiga Queue FIFO murni.

Setiap tingkat triase (DARURAT, SEGERA, REGULER) memiliki satu Queue biasa.
Pasien selalu masuk di belakang Queue tingkatnya (O(1)) dan dipanggil dari
Queue tertinggi yang tidak kosong (O(1), maksimal 3 pemeriksaan). Urutan
kedatangan pada tingkat yang sama otomatis terjaga karena tiap tingkat FIFO.
"""
from src.structures.queue_ds import Queue


class TriageQueue:
    LEVELS = ("DARURAT", "SEGERA", "REGULER")      # urut dari prioritas tertinggi

    def __init__(self):
        self._levels = {name: Queue() for name in self.LEVELS}

    # ---------- informasi ----------
    def __len__(self):
        return sum(len(queue) for queue in self._levels.values())

    def is_empty(self):
        return len(self) == 0

    def level_sizes(self):
        return {name: len(queue) for name, queue in self._levels.items()}

    def __iter__(self):
        """Urutan pemanggilan: DARURAT, lalu SEGERA, lalu REGULER (FIFO di tiap tingkat)."""
        for name in self.LEVELS:
            yield from self._levels[name]

    def _offset(self, level):
        """Jumlah tiket pada tingkat yang lebih tinggi daripada `level`."""
        total = 0
        for name in self.LEVELS:
            if name == level:
                break
            total += len(self._levels[name])
        return total

    # ---------- operasi Queue ----------
    def enqueue(self, ticket):
        """Tambah di belakang antrean tingkatnya. O(1). Mengembalikan posisi global (0-based)."""
        queue = self._levels[ticket.prioritas]
        queue.enqueue(ticket)
        return self._offset(ticket.prioritas) + len(queue) - 1

    def front(self):
        for name in self.LEVELS:
            if not self._levels[name].is_empty():
                return self._levels[name].front()
        raise IndexError("Queue kosong.")

    def dequeue(self):
        for name in self.LEVELS:
            if not self._levels[name].is_empty():
                return self._levels[name].dequeue()
        raise IndexError("Queue kosong.")

    # ---------- operasi pendukung Undo/pembatalan (O(n)) ----------
    def enqueue_front(self, ticket):
        """Kembalikan tiket ke depan antrean tingkatnya (Undo pemanggilan). O(1)."""
        self._levels[ticket.prioritas].enqueue_front(ticket)

    def index_of(self, predicate):
        for index, ticket in enumerate(self):
            if predicate(ticket):
                return index
        return -1

    def remove(self, predicate):
        for name in self.LEVELS:
            removed = self._levels[name].remove(predicate)
            if removed is not None:
                return removed
        return None

    def insert_at(self, index, ticket):
        """Pulihkan tiket ke posisi global `index` dalam tingkatnya (Undo pembatalan)."""
        queue = self._levels[ticket.prioritas]
        local = index - self._offset(ticket.prioritas)
        queue.insert_at(max(0, min(local, len(queue))), ticket)

    def display(self, formatter=str):
        if self.is_empty():
            print("  (antrean kosong)")
            return
        for name in self.LEVELS:
            print(f"  {name:<8}: " + " -> ".join(formatter(t) for t in self._levels[name]))
