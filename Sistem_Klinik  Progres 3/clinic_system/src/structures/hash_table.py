"""Hash Table open addressing + linear probing + tombstone-aware resizing."""


class HashTable:
    _DELETED = object()

    def __init__(self, capacity=8, max_load=0.70):
        if not 0 < max_load < 1:
            raise ValueError("max_load harus di antara 0 dan 1.")
        self.capacity = max(8, int(capacity))
        self.max_load = float(max_load)
        self.slots = [None] * self.capacity
        self.size = 0
        self.tombstones = 0
        self.collisions = 0

    def _hash(self, key):
        text = str(key).strip().upper()
        value = 0
        for char in text:
            value = (value * 31 + ord(char)) % self.capacity
        return value

    def hash_index(self, key):
        return self._hash(key)

    @property
    def load_factor(self):
        """Proporsi slot yang berisi data aktif (tidak termasuk tombstone)."""
        return self.size / self.capacity

    @property
    def occupied_load_factor(self):
        """Proporsi slot aktif + tombstone; dipakai menentukan kapan rehash."""
        return (self.size + self.tombstones) / self.capacity

    def _find_slot(self, key):
        key = str(key).strip().upper()
        start = self._hash(key)
        first_deleted = None
        blocked = 0
        for step in range(self.capacity):
            index = (start + step) % self.capacity
            item = self.slots[index]
            if item is None:
                return (first_deleted if first_deleted is not None else index), False, blocked
            if item is self._DELETED:
                blocked += 1
                if first_deleted is None:
                    first_deleted = index
            elif item[0] == key:
                return index, True, blocked
            else:
                blocked += 1
        return first_deleted, False, blocked

    def _insert_without_metrics(self, key, value):
        """Rehash internal: tidak menambah collision counter."""
        start = self._hash(key)
        for step in range(self.capacity):
            index = (start + step) % self.capacity
            if self.slots[index] is None:
                self.slots[index] = (key, value)
                self.size += 1
                return
        raise RuntimeError("Tidak ada slot kosong saat rehash.")

    def insert(self, key, value):
        key = str(key).strip().upper()
        if not key:
            raise ValueError("Key Hash Table tidak boleh kosong.")
        index, found, blocked = self._find_slot(key)
        if found:
            self.slots[index] = (key, value)
            return False
        # Pertimbangkan tombstone ketika menentukan kebutuhan rehash.
        if index is None or self.occupied_load_factor + (1 / self.capacity) > self.max_load:
            self._resize(self.capacity * 2)
            index, found, blocked = self._find_slot(key)
        if index is None:
            raise RuntimeError("Hash Table penuh.")
        self.collisions += blocked
        if self.slots[index] is self._DELETED:
            self.tombstones -= 1
        self.slots[index] = (key, value)
        self.size += 1
        return True

    def search(self, key):
        index, found, _ = self._find_slot(key)
        return self.slots[index][1] if found else None

    def delete(self, key):
        index, found, _ = self._find_slot(key)
        if not found:
            return None
        value = self.slots[index][1]
        self.slots[index] = self._DELETED
        self.size -= 1
        self.tombstones += 1
        if self.capacity > 8 and self.load_factor < 0.20:
            self._resize(max(8, self.capacity // 2))
        elif self.tombstones > max(2, self.capacity // 5) and self.tombstones > self.size:
            # Rehash pada kapasitas sama untuk membersihkan tombstone yang menumpuk.
            self._resize(self.capacity)
        return value

    def _resize(self, new_capacity):
        old_items = [item for item in self.slots
                     if item is not None and item is not self._DELETED]
        old_collisions = self.collisions
        self.capacity = max(8, int(new_capacity))
        self.slots = [None] * self.capacity
        self.size = 0
        self.tombstones = 0
        for key, value in old_items:
            self._insert_without_metrics(key, value)
        # Jumlah collision historis tidak berubah akibat proses rehash.
        self.collisions = old_collisions

    def items(self):
        return [(item[0], item[1]) for item in self.slots
                if item is not None and item is not self._DELETED]

    def snapshot(self):
        result = []
        for index, item in enumerate(self.slots):
            if item is None:
                value = "(kosong)"
            elif item is self._DELETED:
                value = "(dihapus/tombstone)"
            else:
                value = item[0]
            result.append((index, value))
        return result
