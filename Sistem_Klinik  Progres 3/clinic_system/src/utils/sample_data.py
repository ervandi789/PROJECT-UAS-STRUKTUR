"""Pembuat data simulasi (bukan data asli). Hasilnya selalu sama (seed tetap)."""
import random

NAMA_DEPAN = ["Andi", "Budi", "Citra", "Dewi", "Eko", "Fitri", "Galih", "Hana", "Irfan", "Jihan",
              "Kevin", "Lina", "Maya", "Nanda", "Oki", "Putri", "Rizky", "Sari", "Tono", "Wulan"]
NAMA_BELAKANG = ["Pratama", "Saputra", "Wijaya", "Lestari", "Hidayat", "Kurniawan", "Utami",
                 "Nugroho", "Rahmawati", "Siregar", "Harahap", "Nasution", "Putra", "Ananda"]
SPESIALISASI = ["Umum", "Anak", "Penyakit Dalam", "Gigi", "Mata", "THT", "Kulit", "Saraf"]
KELUHAN = ["Demam", "Batuk pilek", "Sakit kepala", "Nyeri perut", "Sakit gigi",
           "Mata merah", "Gatal kulit", "Nyeri sendi"]


def generate_sample_data(service, n_patients=100, n_doctors=10, seed=42):
    """Isi service dengan data simulasi. ID yang sudah ada dilewati."""
    rng = random.Random(seed)
    added_p = added_d = 0

    for i in range(1, n_doctors + 1):
        try:
            service.add_doctor(f"D{i:03d}",
                               f"dr. {rng.choice(NAMA_DEPAN)} {rng.choice(NAMA_BELAKANG)}",
                               rng.choice(SPESIALISASI), record_action=False)
            added_d += 1
        except ValueError:
            pass

    patient_numbers = list(range(1, n_patients + 1))
    rng.shuffle(patient_numbers)  # acak urutan insert agar BST tidak selalu miring
    for i in patient_numbers:
        try:
            service.add_patient(f"P{i:03d}",
                                f"{rng.choice(NAMA_DEPAN)} {rng.choice(NAMA_BELAKANG)}",
                                rng.randint(1, 90),
                                f"Jl. Simulasi No. {rng.randint(1, 99)}",
                                "08" + "".join(str(rng.randint(0, 9)) for _ in range(9)),
                                record_action=False)   # data awal tidak masuk stack undo
            added_p += 1
        except ValueError:
            pass

    return added_p, added_d
