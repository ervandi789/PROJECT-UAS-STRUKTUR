import unittest
from src.structures.bst import BinarySearchTree
from src.structures.hash_table import HashTable
from src.structures.graph import RoomGraph
from src.services.clinic_service import ClinicService
class TestBST(unittest.TestCase):
 def test_insert_search_traversal_delete(self):
  t=BinarySearchTree()
  for k in ['P050','P020','P070','P010','P030','P060','P080']:t.insert(k,k)
  self.assertEqual(t.search('p030'),'P030');self.assertEqual(t.inorder(),sorted(t.inorder()))
  self.assertEqual(t.delete('P050'),'P050');self.assertIsNone(t.search('P050'));self.assertEqual(len(t),6)
class TestHash(unittest.TestCase):
 def test_collision_resize_delete(self):
  h=HashTable(8)
  for i in range(30):h.insert(f'D{i:03}',i)
  self.assertGreater(h.capacity,8);self.assertEqual(h.search('D015'),15);self.assertEqual(h.delete('D015'),15);self.assertIsNone(h.search('D015'))
  self.assertGreaterEqual(h.load_factor,0)
class TestGraph(unittest.TestCase):
 def test_bfs_dfs_undirected(self):
  g=RoomGraph();g.add_edge('R1','R2');g.add_edge('R2','R3');g.add_edge('R2','R4')
  self.assertEqual(g.bfs('R1'),['R1','R2','R3','R4']);self.assertEqual(g.dfs('R1'),['R1','R2','R3','R4'])
  self.assertIn('R1',g.adj['R2'])
class TestServiceIndex(unittest.TestCase):
 def test_indexes_follow_add_delete_undo(self):
  s=ClinicService();p=s.add_patient('P001','Budi Santoso',30,'Jl Mawar','081234567890');d=s.add_doctor('D001','dr Ani Putri','Umum')
  self.assertIs(s.find_patient('P001'),p);self.assertIs(s.find_doctor('D001'),d)
  s.delete_patient('P001');self.assertIsNone(s.find_patient('P001'));s.undo_last_action();self.assertIs(s.find_patient('P001'),p)

class TestStructureDisplays(unittest.TestCase):
    def test_bst_shape_and_height(self):
        tree = BinarySearchTree()
        for key in ("P020", "P010", "P030", "P025"):
            tree.insert(key, key)
        self.assertEqual(tree.height(), 3)
        lines = tree.tree_lines()
        self.assertTrue(any("P020" in line for line in lines))
        self.assertEqual(tree.inorder(), ["P010", "P020", "P025", "P030"])

    def test_hash_index_and_snapshot(self):
        table = HashTable(capacity=8)
        table.insert("D001", "Dokter 1")
        table.insert("D009", "Dokter 2")
        self.assertGreaterEqual(table.hash_index("D001"), 0)
        self.assertEqual(len(table.snapshot()), table.capacity)
        self.assertEqual(table.search("D001"), "Dokter 1")

    def test_collision_uses_linear_probing(self):
        table = HashTable(capacity=16)
        self.assertEqual(table.hash_index("D001"), table.hash_index("D012"))
        table.insert("D001", "A")
        table.insert("D012", "B")
        start = table.hash_index("D001")
        self.assertEqual(table.slots[start][0], "D001")
        self.assertEqual(table.slots[(start + 1) % table.capacity][0], "D012")
        self.assertEqual(table.collisions, 1)
        self.assertEqual(table.delete("D001"), "A")
        self.assertEqual(table.search("D012"), "B")
