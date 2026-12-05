"""Stack (LIFO) berbasis linked list: top = simpul paling atas."""
from src.structures.node import Node


class Stack:
    def __init__(self):
        self._top = None
        self._size = 0

    def __len__(self):
        return self._size

    def is_empty(self):
        return self._size == 0

    def push(self, item):
        """Taruh di atas tumpukan. O(1)."""
        self._top = Node(item, self._top)
        self._size += 1

    def pop(self):
        """Ambil dan hapus elemen teratas. O(1)."""
        if self.is_empty():
            raise IndexError("Stack kosong.")
        node = self._top
        self._top = node.next
        self._size -= 1
        return node.data

    def peek(self):
        """Lihat elemen teratas tanpa menghapus. O(1)."""
        if self.is_empty():
            raise IndexError("Stack kosong.")
        return self._top.data

    def __iter__(self):
        """Dari top ke bottom."""
        current = self._top
        while current is not None:
            yield current.data
            current = current.next

    def display(self, formatter=str):
        if self.is_empty():
            print("  (stack kosong)")
            return
        print("  TOP")
        for item in self:
            print(f"   | {formatter(item)}")
        print("  BOTTOM")
