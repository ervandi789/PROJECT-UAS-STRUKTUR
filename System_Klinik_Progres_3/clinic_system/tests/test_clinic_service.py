import unittest

from src.services.clinic_service import ClinicService
from src.utils.sample_data import generate_sample_data
from src.utils.validator import ValidationError


class TestClinicService(unittest.TestCase):
    def setUp(self):
        self.s = ClinicService()
        self.s.add_doctor("D001", "dr. Ani Putri", "Umum")
        self.s.add_patient("P001", "Budi Santoso", 30, "Jl. Mawar 1", "081234567890")
        self.s.add_patient("P002", "Citra Dewi", 25, "Jl. Melati 2", "081298765432")

    def test_validation(self):
        with self.assertRaises(ValidationError):
            self.s.add_patient("X1", "Nama", 20, "Alamat", "081234567890")
        with self.assertRaises(ValidationError):
            self.s.add_patient("P003", "Nama", 200, "Alamat", "081234567890")
        with self.assertRaises(ValueError):                    # duplikat
            self.s.add_patient("P001", "Lain", 20, "Alamat", "081234567890")

    def test_queue_flow_fifo(self):
        self.s.enqueue_patient("P001", "Demam")
        self.s.enqueue_patient("P002", "Batuk")
        with self.assertRaises(ValueError):                    # duplikat antrean
            self.s.enqueue_patient("P001", "Demam")
        _, patient, _, exam = self.s.serve_next("D001")
        self.assertEqual(patient.id_pasien, "P001")           # FIFO
        self.assertEqual(len(patient.riwayat), 1)
        self.assertEqual(exam.id_pemeriksaan, "E001")

    def test_cannot_delete_patient_in_queue(self):
        self.s.enqueue_patient("P001", "Demam")
        with self.assertRaises(ValueError):
            self.s.delete_patient("P001")

    def test_cannot_delete_doctor_referenced_by_examination(self):
        self.s.enqueue_patient("P001", "Demam")
        self.s.serve_next("D001")
        action_count = len(self.s.actions)
        with self.assertRaises(ValueError):
            self.s.delete_doctor("D001")
        self.assertIsNotNone(self.s.find_doctor("D001"))
        self.assertEqual(len(self.s.actions), action_count)

    def test_undo_lifo(self):
        self.s.delete_patient("P002")                          # aksi terakhir
        self.assertIsNone(self.s.find_patient("P002"))
        self.s.undo_last_action()                              # batalkan hapus
        self.assertIsNotNone(self.s.find_patient("P002"))
        self.s.undo_last_action()                              # batalkan tambah P002
        self.assertIsNone(self.s.find_patient("P002"))

    def test_undo_examination(self):
        self.s.enqueue_patient("P001", "Demam")
        self.s.serve_next("D001")
        self.s.undo_last_action()
        self.assertEqual(len(self.s.find_patient("P001").riwayat), 0)

    def test_delete_examination(self):
        self.s.enqueue_patient("P001", "Demam")
        self.s.serve_next("D001")
        self.s.delete_examination("P001", "E001")
        self.assertIsNone(self.s.find_examination("P001", "E001"))
        with self.assertRaises(ValueError):
            self.s.delete_examination("P001", "E001")

    def test_undo_served_patient_restores_queue_front(self):
        self.s.enqueue_patient("P001", "Demam")
        self.s.enqueue_patient("P002", "Batuk")
        served_ticket, _, _, _ = self.s.serve_next("D001")
        self.assertEqual([ticket.id_pasien for ticket in self.s.queue], ["P002"])

        self.s.undo_last_action()
        self.assertEqual(len(self.s.find_patient("P001").riwayat), 0)
        self.assertEqual([ticket.id_pasien for ticket in self.s.queue], ["P001", "P002"])
        self.assertEqual(self.s.queue.front().nomor, served_ticket.nomor)

    def test_undo_enqueue_removes_ticket(self):
        self.s.enqueue_patient("P001", "Demam")
        self.assertEqual(len(self.s.queue), 1)
        self.s.undo_last_action()
        self.assertEqual(len(self.s.queue), 0)

    def test_undo_patient_update_restores_previous_data(self):
        self.s.update_patient("P001", nama="Budi Baru", umur=31)
        self.assertEqual(self.s.find_patient("P001").nama, "Budi Baru")
        self.s.undo_last_action()
        patient = self.s.find_patient("P001")
        self.assertEqual((patient.nama, patient.umur), ("Budi Santoso", 30))

    def test_undo_doctor_update_restores_previous_data(self):
        self.s.update_doctor("D001", nama="dr. Dokter Baru", spesialisasi="Anak")
        self.assertEqual(self.s.find_doctor("D001").nama, "dr. Dokter Baru")
        self.s.undo_last_action()
        doctor = self.s.find_doctor("D001")
        self.assertEqual((doctor.nama, doctor.spesialisasi), ("dr. Ani Putri", "Umum"))

    def test_invalid_patient_update_is_atomic(self):
        patient = self.s.find_patient("P001")
        before = (patient.nama, patient.umur, len(self.s.actions))
        with self.assertRaises(ValueError):
            self.s.update_patient("P001", nama="Nama Baru", umur=200)
        self.assertEqual((patient.nama, patient.umur, len(self.s.actions)), before)

    def test_invalid_doctor_update_is_atomic(self):
        doctor = self.s.find_doctor("D001")
        before = (doctor.nama, doctor.spesialisasi, len(self.s.actions))
        with self.assertRaises(ValueError):
            self.s.update_doctor("D001", nama="dr. Baru", spesialisasi="X")
        self.assertEqual((doctor.nama, doctor.spesialisasi, len(self.s.actions)), before)

    def test_invalid_queue_complaint_is_rejected_before_enqueue(self):
        with self.assertRaises(ValueError):
            self.s.enqueue_patient("P001", "")
        self.assertEqual(len(self.s.queue), 0)

    def test_undo_doctor_add_and_delete(self):
        self.s.add_doctor("D002", "dr. Bima Putra", "Anak")
        self.s.undo_last_action()
        self.assertIsNone(self.s.find_doctor("D002"))

        self.s.delete_doctor("D001")
        self.assertIsNone(self.s.find_doctor("D001"))
        self.s.undo_last_action()
        self.assertIsNotNone(self.s.find_doctor("D001"))

    def test_undo_delete_examination_restores_original_position(self):
        self.s.enqueue_patient("P001", "Demam")
        self.s.serve_next("D001")
        self.s.enqueue_patient("P001", "Kontrol")
        self.s.serve_next("D001")
        history = self.s.find_patient("P001").riwayat
        self.assertEqual([exam.id_pemeriksaan for exam in history], ["E001", "E002"])

        self.s.delete_examination("P001", "E001")
        self.assertEqual([exam.id_pemeriksaan for exam in history], ["E002"])
        self.s.undo_last_action()
        self.assertEqual([exam.id_pemeriksaan for exam in history], ["E001", "E002"])

    def test_sample_data(self):
        s = ClinicService()
        p, d = generate_sample_data(s, 100, 10)
        self.assertEqual((p, d, len(s.patients), len(s.doctors)), (100, 10, 100, 10))
        self.assertTrue(s.actions.is_empty())
        self.assertEqual(generate_sample_data(s, 100, 10), (0, 0))   # tidak dobel


if __name__ == "__main__":
    unittest.main()
