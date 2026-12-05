"""Array dinamis buatan sendiri (tanpa memakai list.append/insert/pop bawaan).

Kapasitas digandakan saat penuh dan dikecilkan setengah saat terlalu longgar,
sehingga operasi append memiliki biaya amortized O(1).
"""


class DynamicArray:
    DEFAULT_CAPACITY = 4

    def __init__(self, capacity=DEFAULT_CAPACITY):
        if capacity < 1:
            raise ValueError("Kapasitas awal minimal 1.")
        self._capacity = capacity
        self._size = 0
        self._data = [None] * capacity   # blok memori tetap

    # ---------- informasi ----------
    def __len__(self):
        return self._size

    @property
    def capacity(self):
        return self._capacity

    def is_empty(self):
        return self._size == 0

    # ---------- internal ----------
    def _resize(self, new_capacity):
        """Salin seluruh elemen ke blok baru. O(n)."""
        new_data = [None] * new_capacity
        for i in range(self._size):
            new_data[i] = self._data[i]
        self._data = new_data
        self._capacity = new_capacity

    def _check_index(self, index):
        if not 0 <= index < self._size:
            raise IndexError(f"Indeks {index} di luar jangkauan (ukuran {self._size}).")

    # ---------- operasi dasar ----------
    def append(self, item):
        """Tambah di akhir. O(1) amortized, O(n) saat resize."""
        if self._size == self._capacity:
            self._resize(self._capacity * 2)
        self._data[self._size] = item
        self._size += 1

    def insert(self, index, item):
        """Sisipkan di posisi tertentu. O(n) karena elemen digeser."""
        if not 0 <= index <= self._size:
            raise IndexError(f"Indeks sisip {index} tidak valid (ukuran {self._size}).")
        if self._size == self._capacity:
            self._resize(self._capacity * 2)
        for i in range(self._size, index, -1):
            self._data[i] = self._data[i - 1]
        self._data[index] = item
        self._size += 1

    def get(self, index):
        """Akses berdasarkan indeks. O(1)."""
        self._check_index(index)
        return self._data[index]

    def set(self, index, item):
        """Ubah elemen pada indeks. O(1)."""
        self._check_index(index)
        self._data[index] = item

    def remove_at(self, index):
        """Hapus elemen pada indeks lalu kembalikan nilainya. O(n)."""
        self._check_index(index)
        item = self._data[index]
        for i in range(index, self._size - 1):
            self._data[i] = self._data[i + 1]
        self._data[self._size - 1] = None
        self._size -= 1
        # kecilkan kapasitas jika terlalu longgar (hemat memori)
        if self._capacity // 2 >= self.DEFAULT_CAPACITY and self._size <= self._capacity // 4:
            self._resize(self._capacity // 2)
        return item

    # ---------- pencarian ----------
    def index_of(self, predicate):
        """Linear search: indeks elemen pertama yang cocok, atau -1. O(n)."""
        for i in range(self._size):
            if predicate(self._data[i]):
                return i
        return -1

    def find(self, predicate):
        """Kembalikan elemen pertama yang cocok, atau None. O(n)."""
        index = self.index_of(predicate)
        return None if index == -1 else self._data[index]

    def remove_where(self, predicate):
        """Hapus elemen pertama yang cocok; kembalikan elemen itu atau None."""
        index = self.index_of(predicate)
        return None if index == -1 else self.remove_at(index)

    # ---------- utilitas ----------
    def __getitem__(self, index):
        return self.get(index)

    def __setitem__(self, index, item):
        self.set(index, item)

    def __iter__(self):
        for i in range(self._size):
            yield self._data[i]

    def display(self, formatter=str):
        if self.is_empty():
            print("  (array kosong)")
            return
        for i, item in enumerate(self):
            print(f"  [{i}] {formatter(item)}")
        print(f"  -- ukuran={self._size}, kapasitas={self._capacity}")
