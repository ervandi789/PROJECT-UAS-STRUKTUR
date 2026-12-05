import json
import tempfile
import unittest
from pathlib import Path

from src.services.clinic_service import ClinicService
from src.structures.bst import BinarySearchTree
from src.structures.graph import RoomGraph
from src.structures.hash_table import HashTable


class TestRequestedGraphFeatures(unittest.TestCase):
    def setUp(self):
        self.service = ClinicService()
        for rid, name in (("R001", "Pendaftaran"), ("R002", "Pemeriksaan Umum"),
                          ("R003", "Laboratorium"), ("R004", "Farmasi")):
            self.service.add_room(rid, name)
        self.service.connect_rooms("R001", "R002")
        self.service.connect_rooms("R001", "R003")
        self.service.connect_rooms("R002", "R004")

    def test_route_and_reachable_rooms(self):
        self.assertEqual(self.service.get_room_route("R001", "R004"),
                         ["R001", "R002", "R004"])
        self.assertCountEqual(self.service.get_reachable_rooms("R001"),
                              ["R002", "R003", "R004"])
        self.assertEqual(self.service.get_room_route("R004", "R003"),
                         ["R004", "R002", "R001", "R003"])

    def test_remove_vertex_and_undo_restores_edges(self):
        self.service.remove_room("R002")
        self.assertNotIn("R002", self.service.room_graph.adj)
        self.assertNotIn("R002", self.service.room_graph.adj["R001"])
        self.service.undo_last_action()
        self.assertIn("R002", self.service.room_graph.adj)
        self.assertIn("R001", self.service.room_graph.adj["R002"])
        self.assertIn("R004", self.service.room_graph.adj["R002"])

    def test_bfs_dfs_handle_large_chain_iteratively(self):
        graph = RoomGraph()
        for index in range(1, 1601):
            graph.add_vertex(f"R{index:04d}")
            if index > 1:
                graph.add_edge(f"R{index-1:04d}", f"R{index:04d}")
        self.assertEqual(len(graph.bfs("R0001")), 1600)
        self.assertEqual(len(graph.dfs("R0001")), 1600)


class TestQueueUndoAndCancellation(unittest.TestCase):
    def setUp(self):
        self.service = ClinicService()
        self.service.add_doctor("D001", "dr Ani Putri", "Umum")
        for pid, name in (("P001", "Budi Santoso"), ("P002", "Citra Dewi"), ("P003", "Dewi Lestari")):
            self.service.add_patient(pid, name, 25, "Jl Mawar 1", "081234567890")

    def test_user_can_cancel_middle_ticket_and_undo_order(self):
        for pid in ("P001", "P002", "P003"):
            self.service.enqueue_patient(pid, "Kontrol rutin")
        removed = self.service.cancel_queue("P002")
        self.assertEqual(removed.id_pasien, "P002")
        self.assertEqual([t.id_pasien for t in self.service.queue], ["P001", "P003"])
        self.service.undo_last_action()
        self.assertEqual([t.id_pasien for t in self.service.queue], ["P001", "P002", "P003"])

    def test_undo_enqueue_reuses_last_ticket_number(self):
        first = self.service.enqueue_patient("P001", "Demam")
        self.service.undo_last_action()
        second = self.service.enqueue_patient("P002", "Batuk")
        self.assertEqual(first.nomor, second.nomor)

    def test_undo_exam_restores_ticket_and_reuses_exam_id(self):
        self.service.enqueue_patient("P001", "Demam")
        self.service.serve_next("D001")
        self.service.undo_last_action()
        self.assertEqual([t.id_pasien for t in self.service.queue], ["P001"])
        _, _, _, exam = self.service.serve_next("D001")
        self.assertEqual(exam.id_pemeriksaan, "E001")


class TestDataConsistencyAndUndo(unittest.TestCase):
    def setUp(self):
        self.service = ClinicService()
        self.service.add_doctor("D001", "dr Ani Putri", "Umum")
        self.service.add_patient("P001", "Budi Santoso", 25, "Jl Mawar 1", "081234567890")

    def _create_exam(self):
        self.service.enqueue_patient("P001", "Demam")
        return self.service.serve_next("D001")[3]

    def test_patient_with_history_cannot_be_deleted(self):
        self._create_exam()
        with self.assertRaisesRegex(ValueError, "riwayat pemeriksaan"):
            self.service.delete_patient("P001")
        self.assertIsNotNone(self.service.find_patient("P001"))

    def test_examination_status_and_fields_can_be_updated_and_undone(self):
        exam = self._create_exam()
        self.service.update_examination("P001", exam.id_pemeriksaan,
                                        keluhan="Kontrol lanjutan", status="Menunggu")
        self.assertEqual((exam.keluhan, exam.status), ("Kontrol lanjutan", "Menunggu"))
        self.service.undo_last_action()
        self.assertEqual((exam.keluhan, exam.status), ("Demam", "Selesai"))
        self.service.update_examination("P001", exam.id_pemeriksaan, status="Batal")
        self.assertEqual(exam.status, "Batal")

    def test_deleted_patient_and_doctor_restore_original_array_positions(self):
        self.service.add_patient("P002", "Citra Dewi", 26, "Jl Melati 2", "081234567891")
        patient_order = [p.id_pasien for p in self.service.patients]
        self.service.delete_patient("P001")
        self.service.undo_last_action()
        self.assertEqual([p.id_pasien for p in self.service.patients], patient_order)

        self.service.add_doctor("D002", "dr Bima Putra", "Anak")
        doctor_order = [d.id_dokter for d in self.service.doctors]
        self.service.delete_doctor("D001")
        self.service.undo_last_action()
        self.assertEqual([d.id_dokter for d in self.service.doctors], doctor_order)


class TestRobustStructures(unittest.TestCase):
    def test_bst_chain_traversal_is_iterative(self):
        tree = BinarySearchTree()
        for index in range(1, 1701):
            key = f"P{index:04d}"
            tree.insert(key, key)
        self.assertEqual(tree.height(), 1700)
        self.assertEqual(len(tree.preorder()), 1700)
        self.assertEqual(len(tree.inorder()), 1700)
        self.assertEqual(len(tree.postorder()), 1700)
        self.assertEqual(len(tree.tree_lines()), 1700)
        self.assertEqual(tree.search("P1700"), "P1700")

    def test_hash_tombstones_and_rehash_metrics(self):
        table = HashTable(capacity=16, max_load=0.90)
        table.insert("D001", "A")
        table.insert("D012", "B")
        table.insert("D003", "C")
        table.insert("D004", "D")
        table.insert("D005", "E")
        self.assertEqual(table.collisions, 1)
        table.delete("D001")
        self.assertEqual(table.tombstones, 1)
        self.assertAlmostEqual(table.load_factor, 4 / 16)
        self.assertAlmostEqual(table.occupied_load_factor, 5 / 16)
        collisions_before = table.collisions
        table._resize(32)
        self.assertEqual(table.collisions, collisions_before)
        self.assertEqual(table.tombstones, 0)
        self.assertEqual(table.search("D012"), "B")

    def test_save_and_load_preserves_domain_data_queue_and_graph(self):
        service = ClinicService()
        service.add_doctor("D001", "dr Ani Putri", "Umum")
        service.add_patient("P001", "Budi Santoso", 25, "Jl Mawar 1", "081234567890")
        service.add_room("R001", "Pendaftaran")
        service.add_room("R002", "Farmasi")
        service.connect_rooms("R001", "R002")
        service.enqueue_patient("P001", "Kontrol")
        service.serve_next("D001")
        service.enqueue_patient("P001", "Kontrol kedua")

        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "clinic_data.json"
            service.save_to_file(path)
            restored = ClinicService()
            result = restored.load_from_file(path)

        self.assertEqual(result, {"patients": 1, "doctors": 1, "rooms": 2, "queue": 1})
        self.assertEqual(restored.find_patient("P001").riwayat.search(lambda e: True).status, "Selesai")
        self.assertEqual([t.keluhan for t in restored.queue], ["Kontrol kedua"])
        self.assertEqual(restored.get_room_route("R001", "R002"), ["R001", "R002"])
        self.assertTrue(restored.actions.is_empty())


class TestSampleRoomsNotInUndoStack(unittest.TestCase):
    def test_sample_rooms_are_not_recorded_for_undo(self):
        from src.cli.menu import ClinicApp
        app = ClinicApp()
        app._setup_sample_rooms()
        self.assertEqual(len(app.svc.rooms), 4)
        self.assertEqual(app.svc.room_graph.bfs("R001"), ["R001", "R002", "R003", "R004"])
        self.assertTrue(app.svc.actions.is_empty())


class TestConnectRoomsUndo(unittest.TestCase):
    def setUp(self):
        self.service = ClinicService()
        for rid, name in (("R001", "Pendaftaran"), ("R002", "Pemeriksaan Umum"),
                          ("R003", "Laboratorium")):
            self.service.add_room(rid, name, record_action=False)

    def test_connect_is_recorded_and_undo_removes_edge(self):
        self.service.connect_rooms("R001", "R002")
        self.assertEqual(self.service.room_graph.adj["R001"], ["R002"])
        self.assertEqual(len(self.service.actions), 1)
        self.service.undo_last_action()
        self.assertEqual(self.service.room_graph.adj["R001"], [])
        self.assertEqual(self.service.room_graph.adj["R002"], [])
        self.assertTrue(self.service.actions.is_empty())

    def test_connecting_existing_edge_is_not_recorded_again(self):
        self.service.connect_rooms("R001", "R002")
        self.service.connect_rooms("R002", "R001")
        self.assertEqual(len(self.service.actions), 1)

    def test_undo_follows_lifo_with_other_room_actions(self):
        self.service.connect_rooms("R001", "R002")
        self.service.connect_rooms("R002", "R003")
        self.service.remove_room("R002")
        self.service.undo_last_action()          # pulihkan R002 beserta koneksinya
        self.assertEqual(self.service.get_room_route("R001", "R003"),
                         ["R001", "R002", "R003"])
        self.service.undo_last_action()          # batalkan R002-R003
        self.assertEqual(self.service.get_room_route("R001", "R003"), [])
        self.assertEqual(self.service.get_room_route("R001", "R002"), ["R001", "R002"])

    def test_record_action_false_skips_stack(self):
        self.service.connect_rooms("R001", "R002", record_action=False)
        self.assertTrue(self.service.actions.is_empty())


if __name__ == "__main__":
    unittest.main()
