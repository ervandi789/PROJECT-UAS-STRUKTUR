"""Node dasar yang dipakai Linked List, Stack, dan Queue."""


class Node:
    """Satu simpul: menyimpan data dan penunjuk ke simpul berikutnya."""

    __slots__ = ("data", "next")

    def __init__(self, data, next_node=None):
        self.data = data
        self.next = next_node
