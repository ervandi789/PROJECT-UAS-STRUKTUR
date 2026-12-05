"""Menu CLI Sistem Manajemen Pelayanan Kesehatan Klinik (Progres Minggu 1-3)."""
from src.cli import helpers as h
from src.services.clinic_service import ClinicService
from src.utils import validator as v
from src.utils.sample_data import generate_sample_data
from src.structures.hash_table import HashTable
from pathlib import Path

PID = lambda s: v.validate_id(s, "P", "ID Pasien")
DID = lambda s: v.validate_id(s, "D", "ID Dokter")
RID = lambda s: v.validate_id(s, "R", "ID Ruang")
EID = lambda s: v.validate_id(s, "E", "ID Pemeriksaan")
NAMA = lambda s: v.validate_name(s, "Nama")
ALAMAT = lambda s: v.validate_text(s, "Alamat", 3, 100)
SPESIALISASI = lambda s: v.validate_text(s, "Spesialisasi", 3, 40)
KELUHAN = lambda s: v.validate_text(s, "Keluhan", 3, 100)
NAMA_RUANG = lambda s: v.validate_text(s, "Nama ruang", 3, 40)


class ClinicApp:
    def __init__(self):
        self.svc = ClinicService()
        self.data_file = Path("data/clinic_data.json")

    def _run_menu(self, title, options):
        while True:
            h.header(title)
            for i, (label, _) in enumerate(options, start=1):
                print(f"  {i}. {label}")
            print("  0. Kembali")
            choice = input("Pilih menu: ").strip()
            if choice == "0":
                return
            if not choice.isdigit() or not 1 <= int(choice) <= len(options):
                print("  ! Pilihan tidak valid.")
                continue
            try:
                options[int(choice) - 1][1]()
            except (ValueError, IndexError, OSError) as err:
                print(f"  ! {err}")

    def run(self):
        while True:
            h.header("SISTEM MANAJEMEN PELAYANAN KESEHATAN KLINIK")
            print("  1. Kelola Pasien       [Array Dinamis + indeks BST]")
            print("  2. Kelola Dokter       [Array Dinamis + Hash Table]")
            print("  3. Antrean Pasien      [Triase + FIFO per prioritas]")
            print("  4. Riwayat Pemeriksaan [Linked List]")
            print("  5. Riwayat Aksi & Undo [Stack - LIFO]")
            print("  6. Ruang Pelayanan     [Graph - adjacency list, BFS, DFS]")
            print("  7. Muat Data Simulasi  [100 pasien + 10 dokter + ruang]")
            print("  8. Ringkasan Struktur Data")
            print("  9. Simpan data ke JSON")
            print(" 10. Muat data dari JSON")
            print("  0. Keluar")
            choice = input("Pilih menu: ").strip()
            actions = {
                "1": self._menu_pasien,
                "2": self._menu_dokter,
                "3": self._menu_antrean,
                "4": self._menu_riwayat,
                "5": self._menu_aksi,
                "6": self._menu_ruang,
                "7": self._load_sample,
                "8": self._ringkasan_struktur,
                "9": self._simpan_data,
                "10": self._muat_data,
            }
            if choice == "0":
                print("Terima kasih.")
                return
            action = actions.get(choice)
            if action is None:
                print("  ! Pilihan tidak valid.")
                continue
            try:
                action()
            except (ValueError, IndexError, OSError) as err:
                print(f"  ! {err}")

    # ---------------- DATA SIMULASI & RINGKASAN ----------------
    def _setup_sample_rooms(self):
        defaults = [
            ("R001", "Pendaftaran"),
            ("R002", "Pemeriksaan Umum"),
            ("R003", "Laboratorium"),
            ("R004", "Farmasi"),
        ]
        for rid, name in defaults:
            if self.svc.rooms.find(lambda room: room.id_ruang == rid) is None:
                # Data simulasi tidak dicatat ke Stack Undo (konsisten dengan README).
                self.svc.add_room(rid, name, record_action=False)
        self.svc.connect_rooms("R001", "R002", record_action=False)
        self.svc.connect_rooms("R001", "R003", record_action=False)
        self.svc.connect_rooms("R002", "R004", record_action=False)

    def _load_sample(self):
        p, d = generate_sample_data(self.svc)
        self._setup_sample_rooms()
        print(f"  Data simulasi dimuat: {p} pasien baru, {d} dokter baru.")
        print(f"  Ruang terdaftar: {len(self.svc.room_graph.adj)} simpul Graph.")
        print("  Seluruh data adalah data simulasi, bukan data pasien sebenarnya.")

    def _ringkasan_struktur(self):
        h.header("RINGKASAN PENERAPAN STRUKTUR DATA")
        s = self.svc
        edge_count = sum(len(neighbors) for neighbors in s.room_graph.adj.values()) // 2
        print(f"  Array Dinamis : pasien {len(s.patients)}/{s.patients.capacity}, dokter {len(s.doctors)}/{s.doctors.capacity}, ruang {len(s.rooms)}/{s.rooms.capacity}")
        print(f"  BST           : indeks pasien, {len(s.patient_bst)} node")
        print(f"  Hash Table    : indeks dokter, {s.doctor_hash.size}/{s.doctor_hash.capacity} data, load factor aktif {s.doctor_hash.load_factor:.2f}, occupied {s.doctor_hash.occupied_load_factor:.2f}, tombstone {s.doctor_hash.tombstones}, collision {s.doctor_hash.collisions}")
        print(f"  Linked List   : riwayat pemeriksaan pada setiap pasien")
        print(f"  Stack         : {len(s.actions)} aksi tersimpan untuk undo")
        print(f"  Queue         : {len(s.queue)} pasien dalam antrean")
        print(f"  Graph         : {len(s.room_graph.adj)} simpul dan {edge_count} sisi (tak berarah)")
        input("\nTekan Enter untuk kembali...")

    # ---------------- PASIEN: ARRAY + BST ----------------
    def _menu_pasien(self):
        self._run_menu("KELOLA PASIEN (Array Dinamis + indeks BST)", [
            ("Tambah pasien", self._tambah_pasien),
            ("Lihat semua pasien", self._lihat_pasien),
            ("Cari pasien berdasarkan ID (BST)", self._cari_pasien),
            ("Ubah data pasien", self._ubah_pasien),
            ("Hapus pasien (BST)", self._hapus_pasien),
            ("Info Array Dinamis (ukuran & kapasitas)", self._info_array_pasien),
            ("Tampilkan traversal BST (pre/in/postorder)", self._traversal_bst),
        ])

    def _tambah_pasien(self):
        pid = h.ask("ID Pasien (mis. P101): ", PID)
        nama = h.ask("Nama: ", NAMA)
        umur = h.ask("Umur: ", v.validate_age)
        alamat = h.ask("Alamat (simulasi): ", ALAMAT)
        kontak = h.ask("Kontak (simulasi): ", v.validate_phone)
        p = self.svc.add_patient(pid, nama, umur, alamat, kontak)
        print(f"  Berhasil menambah: {p}")

    def _lihat_pasien(self):
        rows = [[p.id_pasien, p.nama, p.umur, p.alamat, p.kontak] for p in self.svc.patients]
        h.print_paged(["ID", "Nama", "Umur", "Alamat", "Kontak"], rows)

    def _cari_pasien(self):
        p = self.svc.find_patient(h.ask("ID Pasien: "))
        print(f"  Ditemukan melalui BST: {p}" if p else "  Pasien tidak ditemukan.")

    def _ubah_pasien(self):
        pid = h.ask("ID Pasien yang diubah: ", PID)
        if self.svc.find_patient(pid) is None:
            raise ValueError(f"Pasien {pid} tidak ditemukan.")
        print("  (kosongkan lalu Enter untuk tidak mengubah)")
        nama = h.ask("Nama baru: ", NAMA, allow_empty=True)
        umur = h.ask("Umur baru: ", v.validate_age, allow_empty=True)
        alamat = h.ask("Alamat baru: ", ALAMAT, allow_empty=True)
        kontak = h.ask("Kontak baru: ", v.validate_phone, allow_empty=True)
        print(f"  Data terbaru: {self.svc.update_patient(pid, nama, umur, alamat, kontak)}")

    def _hapus_pasien(self):
        pid = h.ask("ID Pasien yang dihapus: ", PID)
        p = self.svc.find_patient(pid)
        if p is None:
            raise ValueError(f"Pasien {pid} tidak ditemukan.")
        if h.confirm(f"Hapus {p.nama}?"):
            self.svc.delete_patient(pid)
            print("  Pasien dihapus dari Array dan indeks BST (dapat di-undo).")

    def _info_array_pasien(self):
        print(f"  Array pasien: ukuran = {len(self.svc.patients)}, kapasitas = {self.svc.patients.capacity}")
        print(f"  BST pasien : jumlah node = {len(self.svc.patient_bst)}")

    def _traversal_bst(self):
        tree = self.svc.patient_bst
        if len(tree) == 0:
            print("  BST masih kosong. Tambahkan pasien atau muat data simulasi terlebih dahulu.")
            return
        print("  Preorder  :", " -> ".join(tree.preorder()))
        print("  Inorder   :", " -> ".join(tree.inorder()))
        print("  Postorder :", " -> ".join(tree.postorder()))
        print(f"  Tinggi BST: {tree.height()} level")
        print("  Bentuk BST (kanan berada di atas):")
        for line in tree.tree_lines():
            print("   " + line)
        print("  Catatan: traversal inorder menampilkan ID dalam urutan menaik.")

    # ---------------- DOKTER: ARRAY + HASH TABLE ----------------
    def _menu_dokter(self):
        self._run_menu("KELOLA DOKTER (Array Dinamis + Hash Table)", [
            ("Tambah dokter", self._tambah_dokter),
            ("Lihat semua dokter", self._lihat_dokter),
            ("Cari dokter berdasarkan ID (Hash Table)", self._cari_dokter),
            ("Ubah data dokter", self._ubah_dokter),
            ("Hapus dokter (Hash Table)", self._hapus_dokter),
            ("Info Hash Table (kapasitas, load factor, collision)", self._info_hash),
        ])

    def _tambah_dokter(self):
        did = h.ask("ID Dokter (mis. D011): ", DID)
        nama = h.ask("Nama dokter: ", NAMA)
        spes = h.ask("Spesialisasi: ", SPESIALISASI)
        print(f"  Berhasil menambah: {self.svc.add_doctor(did, nama, spes)}")

    def _lihat_dokter(self):
        rows = [[d.id_dokter, d.nama, d.spesialisasi] for d in self.svc.doctors]
        h.print_paged(["ID", "Nama", "Spesialisasi"], rows)

    def _cari_dokter(self):
        d = self.svc.find_doctor(h.ask("ID Dokter: "))
        print(f"  Ditemukan melalui Hash Table: {d}" if d else "  Dokter tidak ditemukan.")

    def _ubah_dokter(self):
        did = h.ask("ID Dokter yang diubah: ", DID)
        if self.svc.find_doctor(did) is None:
            raise ValueError(f"Dokter {did} tidak ditemukan.")
        print("  (kosongkan lalu Enter untuk tidak mengubah)")
        nama = h.ask("Nama baru: ", NAMA, allow_empty=True)
        spes = h.ask("Spesialisasi baru: ", SPESIALISASI, allow_empty=True)
        print(f"  Data terbaru: {self.svc.update_doctor(did, nama, spes)}")

    def _hapus_dokter(self):
        did = h.ask("ID Dokter yang dihapus: ", DID)
        d = self.svc.find_doctor(did)
        if d is None:
            raise ValueError(f"Dokter {did} tidak ditemukan.")
        if h.confirm(f"Hapus {d.nama}?"):
            self.svc.delete_doctor(did)
            print("  Dokter dihapus dari Array dan Hash Table.")

    def _info_hash(self):
        table = self.svc.doctor_hash
        print(f"  Kapasitas       : {table.capacity}")
        print(f"  Jumlah data     : {table.size}")
        print(f"  Load factor aktif: {table.load_factor:.3f} (batas {table.max_load:.2f})")
        print(f"  Occupied factor : {table.occupied_load_factor:.3f} (termasuk tombstone)")
        print(f"  Tombstone       : {table.tombstones}")
        print(f"  Collision count : {table.collisions} (tidak menghitung ulang proses rehash)")
        print("  Collision handling: open addressing dengan linear probing; hash memakai polynomial rolling (basis 31).")
        sample_key = h.ask("Coba fungsi hash untuk ID (Enter untuk lewati): ", allow_empty=True)
        if sample_key:
            print(f"  hash({sample_key}) = {table.hash_index(sample_key)} (kapasitas {table.capacity})")
        print("  Slot Hash Table:")
        for index, value in table.snapshot():
            print(f"   [{index:>3}] {value}")
        demo = HashTable(capacity=16)
        demo.insert("D001", "Dokter contoh A")
        demo.insert("D012", "Dokter contoh B")
        print("  Demonstrasi collision (tabel terpisah, kapasitas 16):")
        print(f"   hash(D001) = {demo.hash_index('D001')}")
        print(f"   hash(D012) = {demo.hash_index('D012')} (indeks awal sama)")
        print("   D012 ditempatkan pada slot berikutnya dengan linear probing:")
        print("   " + ", ".join(f"{idx}:{value}" for idx, value in demo.snapshot() if value != "(kosong)"))
        resize_demo = HashTable(capacity=8)
        for number in range(1, 11):
            resize_demo.insert(f"D{number:03d}", f"Dokter {number}")
        print("  Demonstrasi resizing (tabel contoh terpisah):")
        print(f"   Kapasitas awal 8 -> kapasitas akhir {resize_demo.capacity} setelah 10 data.")
        print(f"   Load factor akhir = {resize_demo.load_factor:.3f} (ambang {resize_demo.max_load:.2f}).")

    # ---------------- ANTREAN: QUEUE ----------------
    def _menu_antrean(self):
        self._run_menu("ANTREAN PASIEN (Triase + FIFO per prioritas)", [
            ("Daftarkan pasien ke antrean (enqueue)", self._enqueue),
            ("Ubah prioritas triase pasien", self._ubah_prioritas_antrean),
            ("Panggil pasien berikutnya & periksa (dequeue)", self._dequeue),
            ("Lihat pasien terdepan (front)", self._front),
            ("Tampilkan seluruh antrean", self._tampil_antrean),
            ("Batalkan antrean pasien", self._batalkan_antrean),
        ])

    def _enqueue(self):
        pid = h.ask("ID Pasien: ", PID)
        keluhan = h.ask("Keluhan: ", KELUHAN)
        print("  Prioritas ditetapkan petugas setelah triase:")
        print("  1. DARURAT | 2. SEGERA | 3. REGULER")
        choice = input("  Pilih prioritas [3]: ").strip() or "3"
        print("  Masuk antrean:", self.svc.enqueue_patient(pid, keluhan, choice).detail())

    def _ubah_prioritas_antrean(self):
        pid = h.ask("ID Pasien: ", PID)
        current = next((ticket for ticket in self.svc.queue
                        if ticket.id_pasien == pid), None)
        if current is None:
            raise ValueError(f"Pasien {pid} tidak ditemukan dalam antrean.")
        print(f"  Prioritas saat ini: {current.prioritas}")
        print("  Pilihan: 1. DARURAT | 2. SEGERA | 3. REGULER")
        choice = input("  Prioritas baru: ").strip()
        ticket = self.svc.set_queue_priority(pid, choice)
        print("  Prioritas diperbarui:", ticket.detail())
        print("  Perubahan dapat di-Undo melalui menu Riwayat Aksi.")

    def _dequeue(self):
        if self.svc.queue.is_empty():
            raise ValueError("Antrean kosong.")
        print("  Terdepan:", self.svc.queue.front().detail())
        did = h.ask("ID Dokter yang memeriksa: ", DID)
        ticket, patient, doctor, exam = self.svc.serve_next(did)
        print(f"  {patient.nama} diperiksa oleh {doctor.nama}.")
        print(f"  Tercatat: {exam}")

    def _front(self):
        print("  " + self.svc.queue.front().detail())

    def _batalkan_antrean(self):
        pid = h.ask("ID Pasien yang membatalkan antrean: ", PID)
        ticket = self.svc.cancel_queue(pid)
        print("  Antrean dibatalkan:", ticket.detail())
        print("  Aksi dapat dipulihkan melalui menu Undo.")

    def _tampil_antrean(self):
        if self.svc.queue.is_empty():
            print("  Antrean masih kosong.")
            return
        for ticket in self.svc.queue:
            print("   -", ticket.detail())
        print(f"  Jumlah antrean: {len(self.svc.queue)}")

    # ---------------- RIWAYAT: LINKED LIST ----------------
    def _menu_riwayat(self):
        self._run_menu("RIWAYAT PEMERIKSAAN (Singly Linked List)", [
            ("Lihat riwayat pasien (traversal)", self._lihat_riwayat),
            ("Cari pemeriksaan berdasarkan ID", self._cari_pemeriksaan),
            ("Ubah tanggal/keluhan/status pemeriksaan", self._ubah_pemeriksaan),
            ("Hapus catatan pemeriksaan", self._hapus_pemeriksaan),
        ])

    def _lihat_riwayat(self):
        pid = h.ask("ID Pasien: ", PID)
        patient, history = self.svc.get_history(pid)
        print(f"  Riwayat {patient.nama}:")
        history.display()

    def _cari_pemeriksaan(self):
        pid = h.ask("ID Pasien: ", PID)
        eid = h.ask("ID Pemeriksaan (mis. E001): ", EID)
        exam = self.svc.find_examination(pid, eid)
        print(f"  {exam}" if exam else "  Pemeriksaan tidak ditemukan.")

    def _ubah_pemeriksaan(self):
        pid = h.ask("ID Pasien: ", PID)
        eid = h.ask("ID Pemeriksaan: ", EID)
        exam = self.svc.find_examination(pid, eid)
        if exam is None:
            raise ValueError(f"Pemeriksaan {eid} tidak ditemukan.")
        print("  Kosongkan lalu Enter untuk mempertahankan nilai lama.")
        tanggal = h.ask(f"Tanggal [{exam.tanggal}]: ", v.validate_date, allow_empty=True)
        keluhan = h.ask(f"Keluhan [{exam.keluhan}]: ", KELUHAN, allow_empty=True)
        status = h.ask(f"Status [{exam.status}] (Menunggu/Selesai/Batal): ", v.validate_status, allow_empty=True)
        updated = self.svc.update_examination(pid, eid, tanggal, keluhan, status)
        print("  Pemeriksaan diperbarui:", updated)

    def _hapus_pemeriksaan(self):
        pid = h.ask("ID Pasien: ", PID)
        eid = h.ask("ID Pemeriksaan: ", EID)
        if h.confirm(f"Hapus {eid} dari riwayat {pid}?"):
            self.svc.delete_examination(pid, eid)
            print("  Catatan dihapus.")

    # ---------------- AKSI: STACK ----------------
    def _menu_aksi(self):
        self._run_menu("RIWAYAT AKSI & UNDO (Stack - LIFO)", [
            ("Lihat aksi terakhir (peek)", self._peek_aksi),
            ("Tampilkan semua aksi (top -> bottom)", self._tampil_aksi),
            ("Batalkan aksi terakhir (pop / undo)", self._undo),
        ])

    def _peek_aksi(self):
        print(f"  Aksi terakhir: {self.svc.actions.peek()}")

    def _tampil_aksi(self):
        self.svc.actions.display()

    def _undo(self):
        print("  Dibatalkan:", self.svc.undo_last_action())

    # ---------------- RUANG: GRAPH ----------------
    def _menu_ruang(self):
        self._run_menu("RUANG PELAYANAN (Graph - adjacency list)", [
            ("Tambah simpul/ruang", self._tambah_ruang),
            ("Lihat adjacency list", self._lihat_graph),
            ("Hubungkan dua ruang (edge)", self._hubungkan_ruang),
            ("Jalankan BFS dari ruang awal", self._bfs),
            ("Jalankan DFS dari ruang awal", self._dfs),
            ("Cari rute antar-ruang (rute terpendek)", self._rute_ruang),
            ("Lihat ruang yang dapat dicapai", self._ruang_terjangkau),
            ("Hapus ruang (remove_vertex)", self._hapus_ruang),
            ("Muat konfigurasi ruang simulasi", self._muat_ruang_default),
        ])

    def _tambah_ruang(self):
        rid = h.ask("ID Ruang (mis. R005): ", RID)
        name = h.ask("Nama ruang: ", NAMA_RUANG)
        print("  Ruang ditambahkan:", self.svc.add_room(rid, name))

    def _lihat_graph(self):
        graph = self.svc.room_graph
        if not graph.adj:
            print("  Graph kosong. Tambahkan ruang atau muat konfigurasi simulasi.")
            return
        print("  Graph tak berarah dan tidak berbobot (edge tercatat pada kedua simpul):")
        for vertex, neighbors in graph.adj.items():
            print(f"  {vertex} -> {', '.join(neighbors) if neighbors else '(tidak terhubung)'}")

    def _hubungkan_ruang(self):
        a = h.ask("ID Ruang pertama: ", RID)
        b = h.ask("ID Ruang kedua: ", RID)
        self.svc.connect_rooms(a, b)
        print(f"  Koneksi dua arah berhasil dibuat: {a} <-> {b}")

    def _rute_ruang(self):
        start = h.ask("ID ruang asal: ", RID)
        destination = h.ask("ID ruang tujuan: ", RID)
        route = self.svc.get_room_route(start, destination)
        if route:
            print("  Rute terpendek:", " -> ".join(route))
        else:
            print("  Tidak ditemukan rute; periksa ID atau koneksi ruang.")

    def _ruang_terjangkau(self):
        start = h.ask("ID ruang awal: ", RID)
        reachable = self.svc.get_reachable_rooms(start)
        print(f"  Ruang yang dapat dicapai dari {start}: ")
        print("  " + (", ".join(reachable) if reachable else "Tidak ada ruang lain yang terhubung."))

    def _hapus_ruang(self):
        rid = h.ask("ID ruang yang dihapus: ", RID)
        if h.confirm(f"Hapus ruang {rid} dan seluruh koneksinya?"):
            room = self.svc.remove_room(rid)
            print("  Ruang dihapus:", room, "(dapat di-undo).")

    def _bfs(self):
        self._traverse_graph("BFS")

    def _dfs(self):
        self._traverse_graph("DFS")

    def _traverse_graph(self, mode):
        if not self.svc.room_graph.adj:
            raise ValueError("Graph masih kosong. Muat konfigurasi ruang terlebih dahulu.")
        start = h.ask("ID Ruang awal: ", RID)
        result = self.svc.room_graph.bfs(start) if mode == "BFS" else self.svc.room_graph.dfs(start)
        if not result:
            print(f"  Simpul {start} tidak ditemukan dalam Graph.")
        else:
            print(f"  Hasil {mode}:", " -> ".join(result))
            print("  Kompleksitas traversal: O(V + E)")

    def _simpan_data(self):
        path = self.svc.save_to_file(self.data_file)
        print(f"  Data berhasil disimpan ke: {path}")
        print("  Catatan: riwayat Stack/Undo tidak disimpan lintas sesi.")

    def _muat_data(self):
        result = self.svc.load_from_file(self.data_file)
        print(f"  Data berhasil dimuat: {result['patients']} pasien, {result['doctors']} dokter, "
              f"{result['rooms']} ruang, {result['queue']} tiket antrean.")
        print("  Stack Undo dimulai kosong setelah pemuatan.")

    def _muat_ruang_default(self):
        self._setup_sample_rooms()
        print("  Ruang simulasi R001-R004 dan koneksinya berhasil disiapkan.")
