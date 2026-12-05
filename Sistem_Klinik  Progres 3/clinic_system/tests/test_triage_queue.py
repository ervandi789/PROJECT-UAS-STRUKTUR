import json
import tempfile
import unittest
from pathlib import Path

from src.services.clinic_service import ClinicService


class TestTriageQueue(unittest.TestCase):
    def setUp(self):
        self.service = ClinicService()
        self.service.add_doctor("D001", "dr. Ani Putri", "Umum")
        patient_names = {
            "P001": "Andi", "P002": "Budi", "P003": "Citra", "P004": "Dewi"
        }
        for pid, name in patient_names.items():
            self.service.add_patient(pid, name, 25, "Alamat Simulasi", "081234567890")

    def patient_order(self):
        return [ticket.id_pasien for ticket in self.service.queue]

    def test_priority_order_and_fifo_within_same_priority(self):
        self.service.enqueue_patient("P001", "Kontrol ringan", "REGULER")
        self.service.enqueue_patient("P002", "Perlu pemeriksaan segera", "SEGERA")
        self.service.enqueue_patient("P003", "Kondisi darurat simulasi", "DARURAT")
        self.service.enqueue_patient("P004", "Darurat berikutnya", "DARURAT")
        self.assertEqual(self.patient_order(), ["P003", "P004", "P002", "P001"])
        self.assertEqual(self.service.queue.front().prioritas, "DARURAT")

    def test_priority_change_reorders_and_undo_restores_exact_order(self):
        self.service.enqueue_patient("P001", "Keluhan satu", "REGULER")
        self.service.enqueue_patient("P002", "Keluhan dua", "SEGERA")
        self.service.enqueue_patient("P003", "Keluhan tiga", "DARURAT")
        self.assertEqual(self.patient_order(), ["P003", "P002", "P001"])

        self.service.set_queue_priority("P001", "DARURAT")
        self.assertEqual(self.patient_order(), ["P003", "P001", "P002"])
        self.assertEqual(self.service.find_patient("P001").id_pasien, "P001")

        self.service.undo_last_action()
        self.assertEqual(self.patient_order(), ["P003", "P002", "P001"])
        ticket = next(item for item in self.service.queue if item.id_pasien == "P001")
        self.assertEqual(ticket.prioritas, "REGULER")

    def test_invalid_priority_does_not_consume_ticket_number(self):
        with self.assertRaises(ValueError):
            self.service.enqueue_patient("P001", "Keluhan cukup panjang", "KRITIS")
        self.assertEqual(len(self.service.queue), 0)
        ticket = self.service.enqueue_patient("P001", "Keluhan cukup panjang")
        self.assertEqual(ticket.nomor, 1)

    def test_save_load_preserves_priority_order(self):
        self.service.enqueue_patient("P001", "Keluhan satu", "REGULER")
        self.service.enqueue_patient("P002", "Keluhan dua", "SEGERA")
        self.service.enqueue_patient("P003", "Keluhan tiga", "DARURAT")
        with tempfile.TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "clinic_data.json"
            self.service.save_to_file(file_path)
            restored = ClinicService()
            restored.load_from_file(file_path)
        self.assertEqual([ticket.id_pasien for ticket in restored.queue],
                         ["P003", "P002", "P001"])
        self.assertEqual([ticket.prioritas for ticket in restored.queue],
                         ["DARURAT", "SEGERA", "REGULER"])

    def test_legacy_json_without_priority_loads_as_regular(self):
        self.service.enqueue_patient("P001", "Keluhan satu")
        self.service.enqueue_patient("P002", "Keluhan dua")
        with tempfile.TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "clinic_data.json"
            self.service.save_to_file(file_path)
            data = json.loads(file_path.read_text(encoding="utf-8"))
            for ticket in data["queue"]:
                ticket.pop("prioritas", None)
            file_path.write_text(json.dumps(data), encoding="utf-8")
            restored = ClinicService()
            restored.load_from_file(file_path)
        self.assertEqual([ticket.id_pasien for ticket in restored.queue], ["P001", "P002"])
        self.assertTrue(all(ticket.prioritas == "REGULER" for ticket in restored.queue))

    def test_serving_dequeues_highest_priority_first(self):
        self.service.enqueue_patient("P001", "Keluhan reguler", "REGULER")
        self.service.enqueue_patient("P002", "Keluhan darurat", "DARURAT")
        ticket, patient, _, _ = self.service.serve_next("D001")
        self.assertEqual(ticket.prioritas, "DARURAT")
        self.assertEqual(patient.id_pasien, "P002")
        self.assertEqual(self.patient_order(), ["P001"])


class TestTriageQueueStructure(unittest.TestCase):
    """TriageQueue harus tersusun dari Queue FIFO murni per tingkat triase."""

    @staticmethod
    def _ticket(nomor, prioritas):
        from src.models.queue_ticket import QueueTicket
        return QueueTicket(nomor, f"P{nomor:03d}", "Demam", prioritas)

    def setUp(self):
        from src.structures.triage_queue import TriageQueue
        self.q = TriageQueue()

    def test_levels_are_plain_fifo_queues(self):
        from src.structures.queue_ds import Queue
        self.assertTrue(all(type(level) is Queue for level in self.q._levels.values()))
        self.assertEqual(list(self.q._levels), ["DARURAT", "SEGERA", "REGULER"])

    def test_order_priority_then_arrival(self):
        for nomor, prio in ((1, "REGULER"), (2, "SEGERA"), (3, "REGULER"),
                            (4, "DARURAT"), (5, "SEGERA"), (6, "DARURAT")):
            self.q.enqueue(self._ticket(nomor, prio))
        self.assertEqual([t.nomor for t in self.q], [4, 6, 2, 5, 1, 3])
        self.assertEqual(self.q.front().nomor, 4)
        self.assertEqual([self.q.dequeue().nomor for _ in range(len(self.q))], [4, 6, 2, 5, 1, 3])
        with self.assertRaises(IndexError):
            self.q.dequeue()

    def test_enqueue_returns_global_position(self):
        self.assertEqual(self.q.enqueue(self._ticket(1, "REGULER")), 0)
        self.assertEqual(self.q.enqueue(self._ticket(2, "REGULER")), 1)
        self.assertEqual(self.q.enqueue(self._ticket(3, "DARURAT")), 0)
        self.assertEqual(self.q.enqueue(self._ticket(4, "SEGERA")), 1)

    def test_remove_insert_at_and_enqueue_front_restore_order(self):
        for nomor, prio in ((1, "DARURAT"), (2, "SEGERA"), (3, "SEGERA"), (4, "REGULER")):
            self.q.enqueue(self._ticket(nomor, prio))
        before = [t.nomor for t in self.q]
        index = self.q.index_of(lambda t: t.nomor == 3)
        ticket = self.q.remove(lambda t: t.nomor == 3)
        self.assertEqual([t.nomor for t in self.q], [1, 2, 4])
        self.q.insert_at(index, ticket)
        self.assertEqual([t.nomor for t in self.q], before)
        served = self.q.dequeue()
        self.q.enqueue_front(served)
        self.assertEqual([t.nomor for t in self.q], before)
        self.assertIsNone(self.q.remove(lambda t: t.nomor == 99))


if __name__ == "__main__":
    unittest.main()
