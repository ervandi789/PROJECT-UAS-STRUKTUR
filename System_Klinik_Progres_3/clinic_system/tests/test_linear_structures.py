import unittest

from src.structures.dynamic_array import DynamicArray
from src.structures.linked_list import SinglyLinkedList
from src.structures.queue_ds import Queue
from src.structures.stack import Stack


class TestDynamicArray(unittest.TestCase):
    def test_append_and_resize(self):
        a = DynamicArray()
        for i in range(10):
            a.append(i)
        self.assertEqual(len(a), 10)
        self.assertEqual(a.capacity, 16)          # 4 -> 8 -> 16
        self.assertEqual(list(a), list(range(10)))

    def test_insert_get_set(self):
        a = DynamicArray()
        for x in (1, 2, 4):
            a.append(x)
        a.insert(2, 3)
        a.set(0, 10)
        self.assertEqual(list(a), [10, 2, 3, 4])
        self.assertEqual(a.get(2), 3)

    def test_remove_and_shrink(self):
        a = DynamicArray()
        for i in range(20):
            a.append(i)
        self.assertEqual(a.remove_at(0), 0)
        while len(a) > 3:
            a.remove_at(len(a) - 1)
        self.assertEqual(list(a), [1, 2, 3])
        self.assertLess(a.capacity, 32)

    def test_find_and_errors(self):
        a = DynamicArray()
        a.append("x"); a.append("y")
        self.assertEqual(a.find(lambda s: s == "y"), "y")
        self.assertIsNone(a.find(lambda s: s == "z"))
        self.assertEqual(a.index_of(lambda s: s == "z"), -1)
        with self.assertRaises(IndexError):
            a.get(5)
        with self.assertRaises(IndexError):
            a.insert(9, "q")


class TestLinkedList(unittest.TestCase):
    def make(self):
        ll = SinglyLinkedList()
        for x in (1, 2, 3):
            ll.insert_last(x)
        return ll

    def test_insert_and_traverse(self):
        ll = self.make()
        ll.insert_first(0)
        self.assertEqual(list(ll), [0, 1, 2, 3])
        self.assertEqual(len(ll), 4)

    def test_search(self):
        ll = self.make()
        self.assertEqual(ll.search(lambda x: x == 2), 2)
        self.assertIsNone(ll.search(lambda x: x == 9))

    def test_delete_head_middle_tail(self):
        ll = self.make()
        self.assertEqual(ll.delete(lambda x: x == 2), 2)      # tengah
        self.assertEqual(ll.delete(lambda x: x == 1), 1)      # head
        self.assertEqual(ll.delete(lambda x: x == 3), 3)      # tail & jadi kosong
        self.assertTrue(ll.is_empty())
        ll.insert_last(7)                                      # tail harus ter-reset
        self.assertEqual(list(ll), [7])
        self.assertIsNone(ll.delete(lambda x: x == 99))


class TestStack(unittest.TestCase):
    def test_lifo(self):
        s = Stack()
        for x in (1, 2, 3):
            s.push(x)
        self.assertEqual(s.peek(), 3)
        self.assertEqual([s.pop(), s.pop(), s.pop()], [3, 2, 1])
        self.assertTrue(s.is_empty())
        with self.assertRaises(IndexError):
            s.pop()


class TestQueue(unittest.TestCase):
    def test_fifo(self):
        q = Queue()
        for x in (1, 2, 3):
            q.enqueue(x)
        self.assertEqual(q.front(), 1)
        self.assertEqual([q.dequeue(), q.dequeue(), q.dequeue()], [1, 2, 3])
        self.assertTrue(q.is_empty())
        with self.assertRaises(IndexError):
            q.dequeue()
        q.enqueue(5)                                           # rear harus ter-reset
        self.assertEqual(list(q), [5])
        q.enqueue_front(4)
        self.assertEqual(list(q), [4, 5])
        self.assertEqual(q.remove(lambda value: value == 4), 4)
        self.assertEqual(list(q), [5])
        self.assertEqual(q.remove(lambda value: value == 99), None)
        self.assertEqual(q.remove(lambda value: value == 5), 5)  # hapus rear
        self.assertTrue(q.is_empty())
        q.enqueue(6)  # front/rear harus pulih setelah queue kosong
        self.assertEqual(list(q), [6])


if __name__ == "__main__":
    unittest.main()
