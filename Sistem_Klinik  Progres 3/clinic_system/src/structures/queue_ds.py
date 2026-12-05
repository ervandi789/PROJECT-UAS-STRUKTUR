"""Queue (FIFO) berbasis linked list: front = depan, rear = belakang."""
from src.structures.node import Node


class Queue:
    def __init__(self):
        self._front = None
        self._rear = None
        self._size = 0

    def __len__(self):
        return self._size

    def is_empty(self):
        return self._size == 0

    def enqueue(self, item):
        node = Node(item)
        if self._rear is None:
            self._front = self._rear = node
        else:
            self._rear.next = node
            self._rear = node
        self._size += 1

    def enqueue_front(self, item):
        node = Node(item, self._front)
        self._front = node
        if self._rear is None:
            self._rear = node
        self._size += 1

    def insert_at(self, index, item):
        """Sisipkan tiket pada indeks 0..size; dipakai untuk Undo pembatalan."""
        if not 0 <= index <= self._size:
            raise IndexError("Indeks sisip Queue di luar batas.")
        if index == 0:
            self.enqueue_front(item)
            return
        if index == self._size:
            self.enqueue(item)
            return
        previous = self._front
        for _ in range(index - 1):
            previous = previous.next
        previous.next = Node(item, previous.next)
        self._size += 1

    def index_of(self, predicate):
        current = self._front
        index = 0
        while current is not None:
            if predicate(current.data):
                return index
            current = current.next
            index += 1
        return -1

    def remove(self, predicate):
        previous = None
        current = self._front
        while current is not None:
            if predicate(current.data):
                if previous is None:
                    self._front = current.next
                else:
                    previous.next = current.next
                if current is self._rear:
                    self._rear = previous
                self._size -= 1
                if self._size == 0:
                    self._front = self._rear = None
                return current.data
            previous = current
            current = current.next
        return None

    def dequeue(self):
        if self.is_empty():
            raise IndexError("Queue kosong.")
        node = self._front
        self._front = node.next
        if self._front is None:
            self._rear = None
        self._size -= 1
        return node.data

    def front(self):
        if self.is_empty():
            raise IndexError("Queue kosong.")
        return self._front.data

    def __iter__(self):
        current = self._front
        while current is not None:
            yield current.data
            current = current.next

    def display(self, formatter=str):
        if self.is_empty():
            print("  (antrean kosong)")
            return
        print("  FRONT -> " + " -> ".join(formatter(x) for x in self) + " <- REAR")
