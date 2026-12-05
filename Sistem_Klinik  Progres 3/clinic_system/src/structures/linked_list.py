"""Singly Linked List dengan penunjuk head dan tail."""
from src.structures.node import Node


class SinglyLinkedList:
    def __init__(self):
        self._head = None
        self._tail = None
        self._size = 0

    def __len__(self):
        return self._size

    def is_empty(self):
        return self._size == 0

    # ---------- insert ----------
    def insert_first(self, data):
        """Sisip di depan. O(1)."""
        self._head = Node(data, self._head)
        if self._tail is None:
            self._tail = self._head
        self._size += 1

    def insert_last(self, data):
        """Sisip di belakang (berkat tail). O(1)."""
        node = Node(data)
        if self._tail is None:
            self._head = self._tail = node
        else:
            self._tail.next = node
            self._tail = node
        self._size += 1

    def insert_at(self, index, data):
        """Sisipkan pada posisi index (0..size). Kompleksitas O(n)."""
        if index < 0 or index > self._size:
            raise IndexError("Indeks Linked List di luar batas.")
        if index == 0:
            self.insert_first(data)
            return
        if index == self._size:
            self.insert_last(data)
            return

        previous = self._head
        for _ in range(index - 1):
            previous = previous.next
        previous.next = Node(data, previous.next)
        self._size += 1

    # ---------- search ----------
    def search(self, predicate):
        """Telusuri dari head; kembalikan data pertama yang cocok atau None. O(n)."""
        current = self._head
        while current is not None:
            if predicate(current.data):
                return current.data
            current = current.next
        return None

    # ---------- delete ----------
    def delete(self, predicate):
        """Hapus simpul pertama yang cocok; kembalikan datanya atau None. O(n)."""
        prev = None
        current = self._head
        while current is not None:
            if predicate(current.data):
                if prev is None:            # hapus head
                    self._head = current.next
                else:
                    prev.next = current.next
                if current is self._tail:   # hapus tail
                    self._tail = prev
                self._size -= 1
                return current.data
            prev = current
            current = current.next
        return None

    # ---------- traversal ----------
    def __iter__(self):
        current = self._head
        while current is not None:
            yield current.data
            current = current.next

    def display(self, formatter=str):
        if self.is_empty():
            print("  (linked list kosong)")
            return
        for i, data in enumerate(self, start=1):
            print(f"  {i}. {formatter(data)}")
        print(f"  -- jumlah simpul={self._size}")
