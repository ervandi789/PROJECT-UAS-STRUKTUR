"Node dasar yang dipakai Linked List, Stack, dan Queue."

class Node:

    __slots__ = ("data", "next")

    def __init__(self, data, next_node=None):
        self.data = data
        self.next = next_node
