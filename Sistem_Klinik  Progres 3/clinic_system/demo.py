from pathlib import Path
from tempfile import TemporaryDirectory

from src.services.clinic_service import ClinicService


def run_demo():
    service = ClinicService()
    print("=" * 68)
    print("DEMONSTRASI SISTEM MANAJEMEN PELAYANAN KESEHATAN KLINIK")
    print("Data simulasi - bukan data pasien sebenarnya")
    print("=" * 68)

    service.add_doctor("D001", "dr Ani Putri", "Umum")
    service.add_patient("P001", "Budi Santoso", 30, "Jl Mawar 1", "081234567890")
    service.add_patient("P002", "Citra Dewi", 25, "Jl Melati 2", "081234567891")

    for rid, name in (("R001", "Pendaftaran"), ("R002", "Pemeriksaan Umum"),
                      ("R003", "Laboratorium"), ("R004", "Farmasi")):
        service.add_room(rid, name)
    service.connect_rooms("R001", "R002")
    service.connect_rooms("R001", "R003")
    service.connect_rooms("R002", "R004")

    print("\n[1] GRAPH RUANG PELAYANAN")
    print("Rute terpendek Pendaftaran -> Farmasi:",
          " -> ".join(service.get_room_route("R001", "R004")))
    print("Ruang yang dapat dicapai dari R001:",
          ", ".join(service.get_reachable_rooms("R001")))
    print("BFS:", " -> ".join(service.room_graph.bfs("R001")))
    print("DFS:", " -> ".join(service.room_graph.dfs("R001")))

    print("\n[2] QUEUE DAN PEMBATALAN ANTREAN")
    first = service.enqueue_patient("P001", "Demam", "REGULER")
    second = service.enqueue_patient("P002", "Batuk pilek", "REGULER")
    print("Antrean awal (prioritas sama, FIFO):", " -> ".join(t.id_pasien for t in service.queue))
    service.set_queue_priority("P002", "DARURAT")
    print("Setelah hasil triase P002 menjadi DARURAT:",
          " -> ".join(f"{t.id_pasien}[{t.prioritas}]" for t in service.queue))
    service.undo_last_action()
    print("Setelah Undo perubahan prioritas:",
          " -> ".join(f"{t.id_pasien}[{t.prioritas}]" for t in service.queue))
    service.cancel_queue("P002")
    print("Setelah P002 membatalkan antrean:", " -> ".join(t.id_pasien for t in service.queue))
    service.undo_last_action()
    print("Setelah Undo pembatalan:", " -> ".join(t.id_pasien for t in service.queue))

    print("\n[3] PEMERIKSAAN DAN STATUS")
    _, patient, doctor, exam = service.serve_next("D001")
    print(f"{patient.nama} diperiksa oleh {doctor.nama}; ID pemeriksaan {exam.id_pemeriksaan}.")
    service.update_examination("P001", exam.id_pemeriksaan, status="Batal")
    print("Status setelah diedit:", exam.status)
    service.undo_last_action()
    print("Status setelah Undo:", exam.status)
    print("Riwayat pemeriksaan P001:")
    for record in patient.riwayat:
        print(" -", record)

    print("\n[4] SIMPAN DAN MUAT DATA JSON")
    with TemporaryDirectory() as folder:
        path = Path(folder) / "clinic_data.json"
        service.save_to_file(path)
        restored = ClinicService()
        summary = restored.load_from_file(path)
        print("Data tersimpan dan dimuat kembali:", summary)
        print("Rute setelah pemuatan:", " -> ".join(restored.get_room_route("R001", "R004")))
        print("Status Undo setelah pemuatan:", "kosong" if restored.actions.is_empty() else "berisi")

    print("\n[5] RINGKASAN STRUKTUR DATA")
    print(f"Array pasien: {len(service.patients)} data")
    print(f"Linked List riwayat P001: {len(patient.riwayat)} catatan")
    print(f"Stack aksi: {len(service.actions)} aksi")
    print(f"Queue tersisa: {len(service.queue)} tiket")
    print(f"BST pasien: {len(service.patient_bst)} node, tinggi {service.patient_bst.height()}")
    print(f"Hash Table dokter: {service.doctor_hash.size} data")
    print(f"Graph ruang: {len(service.room_graph.adj)} simpul")
    print("\nDemonstrasi selesai.")


if __name__ == "__main__":
    run_demo()
