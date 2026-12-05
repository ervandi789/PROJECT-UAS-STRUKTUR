"""Logika bisnis klinik dan integrasi seluruh struktur data.

Pemetaan: DynamicArray (daftar), Linked List (riwayat), Stack (Undo),
Queue (antrean), BST (indeks pasien), Hash Table (indeks dokter), Graph (ruang).
"""
from datetime import date
import json
from pathlib import Path

from src.models.action_record import ActionRecord
from src.models.doctor import Doctor
from src.models.examination import Examination
from src.models.patient import Patient
from src.models.queue_ticket import QueueTicket
from src.models.room import Room
from src.structures.dynamic_array import DynamicArray
from src.structures.triage_queue import TriageQueue
from src.structures.stack import Stack
from src.structures.bst import BinarySearchTree
from src.structures.hash_table import HashTable
from src.structures.graph import RoomGraph
from src.utils import validator as v


class ClinicService:
    def __init__(self):
        self.patients = DynamicArray()
        self.doctors = DynamicArray()
        self.rooms = DynamicArray()
        self.queue = TriageQueue()   # tiga Queue FIFO: DARURAT, SEGERA, REGULER
        self.actions = Stack()
        self.patient_bst = BinarySearchTree()
        self.doctor_hash = HashTable()
        self.room_graph = RoomGraph()
        self._ticket_counter = 0
        self._exam_counter = 0

    # ---------------- PASIEN (DynamicArray + BST) ----------------
    def find_patient(self, id_pasien):
        return self.patient_bst.search(str(id_pasien).strip().upper())

    def add_patient(self, id_pasien, nama, umur, alamat, kontak, record_action=True):
        patient = Patient(id_pasien, nama, umur, alamat, kontak)
        if self.find_patient(patient.id_pasien) is not None:
            raise ValueError(f"ID Pasien {patient.id_pasien} sudah terdaftar.")
        self.patients.append(patient)
        self.patient_bst.insert(patient.id_pasien, patient)
        if record_action:
            self.actions.push(ActionRecord(ActionRecord.TAMBAH_PASIEN, patient,
                                           f"Tambah pasien {patient.id_pasien} ({patient.nama})"))
        return patient

    def update_patient(self, id_pasien, nama=None, umur=None, alamat=None, kontak=None):
        patient = self.find_patient(id_pasien)
        if patient is None:
            raise ValueError(f"Pasien {id_pasien} tidak ditemukan.")
        before = {"nama": patient.nama, "umur": patient.umur,
                  "alamat": patient.alamat, "kontak": patient.kontak}
        patient.update(nama, umur, alamat, kontak)
        after = (patient.nama, patient.umur, patient.alamat, patient.kontak)
        if after != (before["nama"], before["umur"], before["alamat"], before["kontak"]):
            self.actions.push(ActionRecord(ActionRecord.UBAH_PASIEN,
                                           {"patient": patient, "before": before},
                                           f"Ubah data pasien {patient.id_pasien}"))
        return patient

    def delete_patient(self, id_pasien):
        patient = self.find_patient(id_pasien)
        if patient is None:
            raise ValueError(f"Pasien {id_pasien} tidak ditemukan.")
        if self._in_queue(patient.id_pasien):
            raise ValueError("Pasien masih berada dalam antrean dan tidak dapat dihapus.")
        if len(patient.riwayat) > 0:
            raise ValueError("Pasien memiliki riwayat pemeriksaan; data tidak dapat dihapus.")
        index = self.patients.index_of(lambda item: item.id_pasien == patient.id_pasien)
        self.patients.remove_at(index)
        self.patient_bst.delete(patient.id_pasien)
        self.actions.push(ActionRecord(ActionRecord.HAPUS_PASIEN,
                                       {"patient": patient, "index": index},
                                       f"Hapus pasien {patient.id_pasien} ({patient.nama})"))
        return patient

    # ---------------- DOKTER (DynamicArray + Hash Table) ----------------
    def find_doctor(self, id_dokter):
        return self.doctor_hash.search(str(id_dokter).strip().upper())

    def add_doctor(self, id_dokter, nama, spesialisasi, record_action=True):
        doctor = Doctor(id_dokter, nama, spesialisasi)
        if self.find_doctor(doctor.id_dokter) is not None:
            raise ValueError(f"ID Dokter {doctor.id_dokter} sudah terdaftar.")
        self.doctors.append(doctor)
        self.doctor_hash.insert(doctor.id_dokter, doctor)
        if record_action:
            self.actions.push(ActionRecord(ActionRecord.TAMBAH_DOKTER, doctor,
                                           f"Tambah dokter {doctor.id_dokter} ({doctor.nama})"))
        return doctor

    def update_doctor(self, id_dokter, nama=None, spesialisasi=None):
        doctor = self.find_doctor(id_dokter)
        if doctor is None:
            raise ValueError(f"Dokter {id_dokter} tidak ditemukan.")
        before = {"nama": doctor.nama, "spesialisasi": doctor.spesialisasi}
        doctor.update(nama, spesialisasi)
        if (doctor.nama, doctor.spesialisasi) != (before["nama"], before["spesialisasi"]):
            self.actions.push(ActionRecord(ActionRecord.UBAH_DOKTER,
                                           {"doctor": doctor, "before": before},
                                           f"Ubah data dokter {doctor.id_dokter}"))
        return doctor

    def delete_doctor(self, id_dokter):
        doctor = self.find_doctor(id_dokter)
        if doctor is None:
            raise ValueError(f"Dokter {id_dokter} tidak ditemukan.")
        if self._doctor_has_history(doctor.id_dokter):
            raise ValueError("Dokter memiliki riwayat pemeriksaan; data tidak dapat dihapus.")
        index = self.doctors.index_of(lambda item: item.id_dokter == doctor.id_dokter)
        self.doctors.remove_at(index)
        self.doctor_hash.delete(doctor.id_dokter)
        self.actions.push(ActionRecord(ActionRecord.HAPUS_DOKTER,
                                       {"doctor": doctor, "index": index},
                                       f"Hapus dokter {doctor.id_dokter} ({doctor.nama})"))
        return doctor

    def _doctor_has_history(self, doctor_id):
        return any(patient.riwayat.search(lambda exam: exam.id_dokter == doctor_id)
                   for patient in self.patients)

    # ---------------- RUANG (DynamicArray + Graph) ----------------
    def add_room(self, id_ruang, nama, record_action=True):
        room = Room(id_ruang, nama)
        if self.rooms.find(lambda item: item.id_ruang == room.id_ruang) is not None:
            raise ValueError(f"ID Ruang {room.id_ruang} sudah terdaftar.")
        self.rooms.append(room)
        self.room_graph.add_vertex(room.id_ruang)
        if record_action:
            self.actions.push(ActionRecord(ActionRecord.TAMBAH_RUANG, room,
                                           f"Tambah ruang {room.id_ruang} ({room.nama})"))
        return room

    def remove_room(self, id_ruang):
        key = str(id_ruang).strip().upper()
        room = self.rooms.find(lambda item: item.id_ruang == key)
        if room is None:
            raise ValueError(f"Ruang {key} tidak ditemukan.")
        index = self.rooms.index_of(lambda item: item.id_ruang == key)
        neighbors = list(self.room_graph.adj.get(key, []))
        self.rooms.remove_at(index)
        self.room_graph.remove_vertex(key)
        self.actions.push(ActionRecord(ActionRecord.HAPUS_RUANG,
                                       {"room": room, "index": index, "neighbors": neighbors},
                                       f"Hapus ruang {key} dan koneksinya"))
        return room

    def connect_rooms(self, id_a, id_b, record_action=True):
        a, b = str(id_a).strip().upper(), str(id_b).strip().upper()
        if self.rooms.find(lambda room: room.id_ruang == a) is None or \
                self.rooms.find(lambda room: room.id_ruang == b) is None:
            raise ValueError("Kedua ruang harus terdaftar terlebih dahulu.")
        already_connected = b in self.room_graph.adj.get(a, [])
        self.room_graph.add_edge(a, b)
        # Hanya koneksi baru yang dicatat, agar Undo benar-benar mengubah Graph.
        if record_action and not already_connected:
            self.actions.push(ActionRecord(ActionRecord.HUBUNG_RUANG, {"a": a, "b": b},
                                           f"Hubungkan ruang {a} <-> {b}"))

    def get_room_route(self, start, destination):
        return self.room_graph.shortest_path(start, destination)

    def get_reachable_rooms(self, start):
        key = str(start).strip().upper()
        if self.rooms.find(lambda room: room.id_ruang == key) is None:
            raise ValueError(f"Ruang {key} tidak ditemukan.")
        return self.room_graph.reachable(key)

    # ---------------- ANTREAN (Triase + Queue FIFO per prioritas) ----------------
    def _in_queue(self, id_pasien):
        return any(ticket.id_pasien == id_pasien for ticket in self.queue)

    def _insert_ticket_by_priority(self, ticket):
        """Masukkan ke Queue FIFO tingkat triasenya (O(1)); urutan kedatangan terjaga."""
        return self.queue.enqueue(ticket)

    def enqueue_patient(self, id_pasien, keluhan, prioritas="REGULER"):
        patient = self.find_patient(id_pasien)
        if patient is None:
            raise ValueError(f"Pasien {id_pasien} tidak ditemukan.")
        if self._in_queue(patient.id_pasien):
            raise ValueError("Pasien sudah ada di antrean.")
        complaint = v.validate_text(keluhan, "Keluhan", min_len=3, max_len=100)
        # Validasi prioritas sebelum menaikkan nomor tiket agar operasi tetap atomik.
        normalized_priority = QueueTicket.normalize_priority(prioritas)
        self._ticket_counter += 1
        ticket = QueueTicket(self._ticket_counter, patient.id_pasien, complaint,
                             normalized_priority)
        self._insert_ticket_by_priority(ticket)
        self.actions.push(ActionRecord(ActionRecord.TAMBAH_ANTREAN, ticket,
                                       f"Masukkan pasien {patient.id_pasien} ke antrean "
                                       f"#{ticket.nomor:03d} ({ticket.prioritas})"))
        return ticket

    def set_queue_priority(self, id_pasien, prioritas):
        """Ubah tingkat triase tiket yang masih menunggu; perubahan dapat di-Undo."""
        key = str(id_pasien).strip().upper()
        index = self.queue.index_of(lambda ticket: ticket.id_pasien == key)
        if index < 0:
            raise ValueError(f"Pasien {key} tidak ditemukan dalam antrean.")
        ticket = next(item for item in self.queue if item.id_pasien == key)
        new_priority = QueueTicket.normalize_priority(prioritas)
        old_priority = ticket.prioritas
        if new_priority == old_priority:
            return ticket

        self.queue.remove(lambda item: item.id_pasien == key)
        ticket.prioritas = new_priority
        new_index = self._insert_ticket_by_priority(ticket)
        self.actions.push(ActionRecord(
            ActionRecord.UBAH_PRIORITAS_ANTREAN,
            {"ticket": ticket, "old_priority": old_priority, "old_index": index},
            f"Ubah prioritas antrean pasien {key}: {old_priority} → {new_priority} "
            f"(posisi {index + 1} → {new_index + 1})"))
        return ticket

    def cancel_queue(self, id_pasien):
        """Batalkan tiket pasien dan simpan indeks agar Undo memulihkan urutan FIFO."""
        key = str(id_pasien).strip().upper()
        index = self.queue.index_of(lambda ticket: ticket.id_pasien == key)
        if index < 0:
            raise ValueError(f"Pasien {key} tidak ditemukan dalam antrean.")
        ticket = self.queue.remove(lambda item: item.id_pasien == key)
        self.actions.push(ActionRecord(ActionRecord.BATAL_ANTREAN,
                                       {"ticket": ticket, "index": index},
                                       f"Batalkan antrean pasien {key} (#{ticket.nomor:03d})"))
        return ticket

    def serve_next(self, id_dokter):
        if self.queue.is_empty():
            raise ValueError("Antrean kosong.")
        doctor = self.find_doctor(id_dokter)
        if doctor is None:
            raise ValueError(f"Dokter {id_dokter} tidak ditemukan.")
        ticket = self.queue.front()
        patient = self.find_patient(ticket.id_pasien)
        if patient is None:
            raise ValueError(f"Pasien {ticket.id_pasien} sudah tidak ada; tiket perlu dibersihkan.")
        self.queue.dequeue()
        self._exam_counter += 1
        exam = Examination(f"E{self._exam_counter:03d}", patient.id_pasien,
                           doctor.id_dokter, date.today().isoformat(), ticket.keluhan, "Selesai")
        patient.riwayat.insert_last(exam)
        self.actions.push(ActionRecord(ActionRecord.TAMBAH_PEMERIKSAAN,
                                       {"examination": exam, "ticket": ticket},
                                       f"Pemeriksaan {exam.id_pemeriksaan}: {patient.nama} oleh {doctor.nama}"))
        return ticket, patient, doctor, exam

    # ---------------- RIWAYAT PEMERIKSAAN (Linked List) ----------------
    def get_history(self, id_pasien):
        patient = self.find_patient(id_pasien)
        if patient is None:
            raise ValueError(f"Pasien {id_pasien} tidak ditemukan.")
        return patient, patient.riwayat

    def find_examination(self, id_pasien, id_pemeriksaan):
        _, history = self.get_history(id_pasien)
        key = str(id_pemeriksaan).strip().upper()
        return history.search(lambda exam: exam.id_pemeriksaan == key)

    def update_examination(self, id_pasien, id_pemeriksaan, tanggal=None, keluhan=None, status=None):
        exam = self.find_examination(id_pasien, id_pemeriksaan)
        if exam is None:
            raise ValueError(f"Pemeriksaan {id_pemeriksaan} tidak ditemukan.")
        before = {"tanggal": exam.tanggal, "keluhan": exam.keluhan, "status": exam.status}
        exam.update(tanggal, keluhan, status)
        after = (exam.tanggal, exam.keluhan, exam.status)
        if after != (before["tanggal"], before["keluhan"], before["status"]):
            self.actions.push(ActionRecord(ActionRecord.UBAH_PEMERIKSAAN,
                                           {"examination": exam, "before": before},
                                           f"Ubah pemeriksaan {exam.id_pemeriksaan}"))
        return exam

    def delete_examination(self, id_pasien, id_pemeriksaan):
        patient, history = self.get_history(id_pasien)
        key = str(id_pemeriksaan).strip().upper()
        position = -1
        for index, exam in enumerate(history):
            if exam.id_pemeriksaan == key:
                position = index
                break
        if position < 0:
            raise ValueError(f"Pemeriksaan {id_pemeriksaan} tidak ditemukan pada riwayat pasien.")
        removed = history.delete(lambda item: item.id_pemeriksaan == key)
        self.actions.push(ActionRecord(ActionRecord.HAPUS_PEMERIKSAAN,
                                       {"patient_id": patient.id_pasien,
                                        "examination": removed, "index": position},
                                       f"Hapus pemeriksaan {removed.id_pemeriksaan} dari pasien {patient.id_pasien}"))
        return removed

    # ---------------- UNDO (Stack LIFO) ----------------
    def undo_last_action(self):
        if self.actions.is_empty():
            raise ValueError("Tidak ada aksi yang bisa dibatalkan.")
        action = self.actions.peek()
        kind, payload = action.jenis, action.payload

        if kind == ActionRecord.TAMBAH_PASIEN:
            patient = payload
            if self._in_queue(patient.id_pasien) or len(patient.riwayat):
                raise ValueError("Tidak bisa Undo: pasien masih memiliki antrean atau riwayat pemeriksaan.")
            self.patients.remove_where(lambda item: item.id_pasien == patient.id_pasien)
            self.patient_bst.delete(patient.id_pasien)

        elif kind == ActionRecord.HAPUS_PASIEN:
            patient, index = payload["patient"], payload["index"]
            if self.find_patient(patient.id_pasien) is not None:
                raise ValueError("Tidak bisa Undo: ID pasien sudah dipakai lagi.")
            self.patients.insert(min(index, len(self.patients)), patient)
            self.patient_bst.insert(patient.id_pasien, patient)

        elif kind == ActionRecord.UBAH_PASIEN:
            patient, before = payload["patient"], payload["before"]
            if self.find_patient(patient.id_pasien) is None:
                raise ValueError("Tidak bisa Undo: data pasien sudah tidak tersedia.")
            patient.update(before["nama"], before["umur"], before["alamat"], before["kontak"])

        elif kind == ActionRecord.TAMBAH_DOKTER:
            doctor = payload
            if self._doctor_has_history(doctor.id_dokter):
                raise ValueError("Tidak bisa Undo: dokter sudah digunakan dalam riwayat pemeriksaan.")
            self.doctors.remove_where(lambda item: item.id_dokter == doctor.id_dokter)
            self.doctor_hash.delete(doctor.id_dokter)

        elif kind == ActionRecord.HAPUS_DOKTER:
            doctor, index = payload["doctor"], payload["index"]
            if self.find_doctor(doctor.id_dokter) is not None:
                raise ValueError("Tidak bisa Undo: ID dokter sudah dipakai lagi.")
            self.doctors.insert(min(index, len(self.doctors)), doctor)
            self.doctor_hash.insert(doctor.id_dokter, doctor)

        elif kind == ActionRecord.UBAH_DOKTER:
            doctor, before = payload["doctor"], payload["before"]
            if self.find_doctor(doctor.id_dokter) is None:
                raise ValueError("Tidak bisa Undo: data dokter sudah tidak tersedia.")
            doctor.update(before["nama"], before["spesialisasi"])

        elif kind == ActionRecord.TAMBAH_ANTREAN:
            ticket = payload
            removed = self.queue.remove(lambda item: item.nomor == ticket.nomor)
            if removed is None:
                raise ValueError("Tidak bisa Undo: tiket tidak ditemukan dalam antrean.")
            if ticket.nomor == self._ticket_counter:
                self._ticket_counter -= 1

        elif kind == ActionRecord.BATAL_ANTREAN:
            ticket, index = payload["ticket"], payload["index"]
            if self._in_queue(ticket.id_pasien):
                raise ValueError("Tidak bisa Undo: pasien sudah memiliki tiket antrean lain.")
            self.queue.insert_at(min(index, len(self.queue)), ticket)

        elif kind == ActionRecord.UBAH_PRIORITAS_ANTREAN:
            ticket = payload["ticket"]
            current_index = self.queue.index_of(
                lambda item: item.nomor == ticket.nomor)
            if current_index < 0:
                raise ValueError("Tidak bisa Undo: tiket antrean tidak ditemukan.")
            self.queue.remove(lambda item: item.nomor == ticket.nomor)
            ticket.prioritas = payload["old_priority"]
            self.queue.insert_at(min(payload["old_index"], len(self.queue)), ticket)

        elif kind == ActionRecord.TAMBAH_PEMERIKSAAN:
            exam, ticket = payload["examination"], payload["ticket"]
            patient = self.find_patient(exam.id_pasien)
            if patient is None:
                raise ValueError("Tidak bisa Undo: data pasien tidak ditemukan.")
            if self._in_queue(ticket.id_pasien):
                raise ValueError("Tidak bisa Undo: pasien sudah memiliki tiket antrean lain.")
            removed = patient.riwayat.delete(lambda item: item.id_pemeriksaan == exam.id_pemeriksaan)
            if removed is None:
                raise ValueError("Tidak bisa Undo: catatan pemeriksaan sudah tidak ada.")
            self.queue.enqueue_front(ticket)
            suffix = int(exam.id_pemeriksaan[1:])
            if suffix == self._exam_counter:
                self._exam_counter -= 1

        elif kind == ActionRecord.HAPUS_PEMERIKSAAN:
            patient = self.find_patient(payload["patient_id"])
            if patient is None:
                raise ValueError("Tidak bisa Undo: data pasien tidak ditemukan.")
            exam = payload["examination"]
            if patient.riwayat.search(lambda item: item.id_pemeriksaan == exam.id_pemeriksaan):
                raise ValueError("Tidak bisa Undo: ID pemeriksaan sudah ada dalam riwayat.")
            patient.riwayat.insert_at(payload["index"], exam)

        elif kind == ActionRecord.UBAH_PEMERIKSAAN:
            exam, before = payload["examination"], payload["before"]
            exam.update(before["tanggal"], before["keluhan"], before["status"])

        elif kind == ActionRecord.TAMBAH_RUANG:
            room = payload
            self.rooms.remove_where(lambda item: item.id_ruang == room.id_ruang)
            self.room_graph.remove_vertex(room.id_ruang)

        elif kind == ActionRecord.HUBUNG_RUANG:
            if not self.room_graph.remove_edge(payload["a"], payload["b"]):
                raise ValueError("Tidak bisa Undo: koneksi ruang sudah tidak ada.")

        elif kind == ActionRecord.HAPUS_RUANG:
            room, index = payload["room"], payload["index"]
            self.rooms.insert(min(index, len(self.rooms)), room)
            self.room_graph.add_vertex(room.id_ruang)
            for neighbor in payload["neighbors"]:
                self.room_graph.add_edge(room.id_ruang, neighbor)

        else:
            raise ValueError(f"Jenis aksi {kind} belum didukung untuk Undo.")
        return self.actions.pop()

    # ---------------- PERSISTENSI JSON ----------------
    def save_to_file(self, path="data/clinic_data.json"):
        """Simpan data domain ke JSON. Stack Undo tidak disimpan lintas sesi."""
        destination = Path(path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "schema_version": 1,
            "ticket_counter": self._ticket_counter,
            "exam_counter": self._exam_counter,
            "patients": [
                {"id": p.id_pasien, "nama": p.nama, "umur": p.umur,
                 "alamat": p.alamat, "kontak": p.kontak,
                 "examinations": [
                     {"id": e.id_pemeriksaan, "id_dokter": e.id_dokter,
                      "tanggal": e.tanggal, "keluhan": e.keluhan, "status": e.status}
                     for e in p.riwayat]
                } for p in self.patients],
            "doctors": [{"id": d.id_dokter, "nama": d.nama,
                         "spesialisasi": d.spesialisasi} for d in self.doctors],
            "rooms": [{"id": r.id_ruang, "nama": r.nama} for r in self.rooms],
            "edges": [[a, b] for a, neighbors in self.room_graph.adj.items()
                      for b in neighbors if a < b],
            "queue": [{"nomor": t.nomor, "id_pasien": t.id_pasien,
                       "keluhan": t.keluhan, "prioritas": t.prioritas}
                      for t in self.queue],
        }
        with destination.open("w", encoding="utf-8") as handle:
            json.dump(payload, handle, ensure_ascii=False, indent=2)
        return destination

    def load_from_file(self, path="data/clinic_data.json"):
        """Muat JSON secara atomik; Stack Undo dikosongkan setelah pemuatan."""
        source = Path(path)
        if not source.exists():
            raise FileNotFoundError(f"File data tidak ditemukan: {source}")
        with source.open("r", encoding="utf-8") as handle:
            data = json.load(handle)
        if data.get("schema_version") != 1:
            raise ValueError("Versi format file data tidak didukung.")

        candidate = ClinicService()
        for item in data.get("doctors", []):
            candidate.add_doctor(item["id"], item["nama"], item["spesialisasi"], record_action=False)
        for item in data.get("patients", []):
            patient = candidate.add_patient(item["id"], item["nama"], item["umur"],
                                            item["alamat"], item["kontak"], record_action=False)
            for exam_data in item.get("examinations", []):
                exam = Examination(exam_data["id"], patient.id_pasien,
                                   exam_data["id_dokter"], exam_data["tanggal"],
                                   exam_data["keluhan"], exam_data["status"])
                if candidate.find_doctor(exam.id_dokter) is None:
                    raise ValueError(f"Dokter {exam.id_dokter} pada riwayat tidak ditemukan.")
                patient.riwayat.insert_last(exam)
        for item in data.get("rooms", []):
            candidate.add_room(item["id"], item["nama"], record_action=False)
        for edge in data.get("edges", []):
            candidate.connect_rooms(edge[0], edge[1], record_action=False)
        for item in data.get("queue", []):
            if candidate.find_patient(item["id_pasien"]) is None:
                raise ValueError(f"Pasien {item['id_pasien']} pada antrean tidak ditemukan.")
            if candidate._in_queue(item["id_pasien"]):
                raise ValueError(f"Pasien {item['id_pasien']} memiliki tiket antrean ganda.")
            # File lama tanpa atribut prioritas dianggap REGULER (kompatibel).
            ticket = QueueTicket(item["nomor"], item["id_pasien"], item["keluhan"],
                                 item.get("prioritas", "REGULER"))
            candidate._insert_ticket_by_priority(ticket)
        candidate._ticket_counter = max(int(data.get("ticket_counter", 0)),
                                        max((t.nomor for t in candidate.queue), default=0))
        exam_ids = [int(exam.id_pemeriksaan[1:]) for patient in candidate.patients
                    for exam in patient.riwayat]
        candidate._exam_counter = max(int(data.get("exam_counter", 0)), max(exam_ids, default=0))

        # Ganti keadaan hanya setelah seluruh data berhasil divalidasi.
        self.__dict__.update(candidate.__dict__)
        return {"patients": len(self.patients), "doctors": len(self.doctors),
                "rooms": len(self.rooms), "queue": len(self.queue)}
