import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from pathlib import Path

from src.services.clinic_service import ClinicService
from src.utils.sample_data import generate_sample_data
from src.structures.hash_table import HashTable


class ClinicGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistem Manajemen Pelayanan Kesehatan Klinik")
        self.root.geometry("1180x790")
        self.root.minsize(960, 650)
        self.service = ClinicService()
        self.data_file = Path("data/clinic_data.json")
        self.graph_highlight = []
        self._configure_style()
        self._build_header()
        self.tabs = ttk.Notebook(self.root)
        self.tabs.pack(fill="both", expand=True, padx=16, pady=(10, 16))
        self._build_patient_tab()
        self._build_doctor_tab()
        self._build_queue_tab()
        self._build_history_tab()
        self._build_action_tab()
        self._build_room_tab()
        self._build_dashboard_tab()
        self.refresh_all()
        self._fill(self.history_tree, [], "Pilih pasien untuk melihat riwayat")

    def _configure_style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TNotebook.Tab", padding=(15, 10), font=("Segoe UI", 9, "bold"))
        style.map("TNotebook.Tab", padding=[("selected", (15, 10)), ("!selected", (15, 10))],
                  background=[("selected", "#EAF2F7"), ("!selected", "#D7E4EB")])
        style.configure("Treeview", rowheight=26, font=("Segoe UI", 9))
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))
        style.configure("Accent.TButton", padding=(9, 6), font=("Segoe UI", 9, "bold"))
        style.configure("Title.TLabel", font=("Segoe UI", 15, "bold"))

    def _build_header(self):
        header = tk.Frame(self.root, bg="#123B52", height=88)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="KLINIK SEHAT", font=("Segoe UI", 22, "bold"),
                 fg="white", bg="#123B52").pack(anchor="w", padx=22, pady=(12, 0))
        tk.Label(header, text="Sistem Manajemen Pelayanan Kesehatan | Proyek Struktur Data",
                 font=("Segoe UI", 10), fg="#D7E8EF", bg="#123B52").pack(anchor="w", padx=24)

    def _tab(self, title):
        frame = ttk.Frame(self.tabs, padding=14)
        self.tabs.add(frame, text=title)
        return frame

    def _tree(self, parent, columns, widths=None):
        wrap = ttk.Frame(parent)
        wrap.pack(fill="both", expand=True, pady=8)
        tree = ttk.Treeview(wrap, columns=columns, show="headings")
        widths = widths or {}
        heading_names = {
            "id": "ID", "id_pasien": "ID Pasien", "id_dokter": "ID Dokter",
            "id_pemeriksaan": "ID Pemeriksaan", "id_ruang": "ID Ruang",
        }
        for col in columns:
            heading = heading_names.get(col, col.replace("_", " ").title())
            tree.heading(col, text=heading)
            tree.column(col, width=widths.get(col, 145), minwidth=70, anchor="w", stretch=True)
        ybar = ttk.Scrollbar(wrap, orient="vertical", command=tree.yview)
        xbar = ttk.Scrollbar(wrap, orient="horizontal", command=tree.xview)

        def sync_xscroll(first, last):
            xbar.set(first, last)
            if float(first) <= 0.001 and float(last) >= 0.999:
                xbar.grid_remove()
            else:
                xbar.grid(row=1, column=0, sticky="ew")

        tree.configure(yscrollcommand=ybar.set, xscrollcommand=sync_xscroll)
        tree.grid(row=0, column=0, sticky="nsew")
        ybar.grid(row=0, column=1, sticky="ns")
        xbar.grid(row=1, column=0, sticky="ew")
        sync_xscroll(*tree.xview())
        tree.tag_configure("placeholder", foreground="#78858C")
        tree.tag_configure("top", background="#E5F3E8", foreground="#14532D")
        wrap.rowconfigure(0, weight=1)
        wrap.columnconfigure(0, weight=1)
        return tree

    def _buttons(self, parent, items):
        bar = ttk.Frame(parent)
        bar.pack(fill="x", pady=(4, 2))
        columns = 4
        for index, (label, callback) in enumerate(items):
            button = ttk.Button(bar, text=label, command=callback, style="Accent.TButton")
            button.grid(row=index // columns, column=index % columns,
                        sticky="ew", padx=(0, 7), pady=3)
        for column in range(columns):
            bar.columnconfigure(column, weight=1)

    def _build_patient_tab(self):
        frame = self._tab("Pasien | BST + Array")
        ttk.Label(frame, text="Pengelolaan Data Pasien", style="Title.TLabel").pack(anchor="w")
        ttk.Label(frame, text="Daftar disimpan pada Array Dinamis; pencarian berdasarkan ID memakai BST.").pack(anchor="w", pady=(2, 4))
        self.patient_tree = self._tree(frame, ("id", "nama", "umur", "alamat", "kontak"),
                                       {"id": 90, "nama": 180, "umur": 70, "alamat": 300, "kontak": 140})
        self._buttons(frame, [
            ("Tambah pasien", self.add_patient), ("Ubah pasien", self.update_patient),
            ("Cari ID (BST)", self.search_patient), ("Hapus pasien", self.delete_patient),
            ("Traversal + bentuk BST", self.show_bst), ("Info Array", self.show_array_info),
        ])

    def _build_doctor_tab(self):
        frame = self._tab("Dokter | Hash Table")
        ttk.Label(frame, text="Pengelolaan Data Dokter", style="Title.TLabel").pack(anchor="w")
        ttk.Label(frame, text="Daftar dokter tersimpan pada Array; indeks pencarian ID memakai Hash Table.").pack(anchor="w", pady=(2, 4))
        self.doctor_tree = self._tree(frame, ("id", "nama", "spesialisasi"),
                                      {"id": 100, "nama": 240, "spesialisasi": 220})
        self._buttons(frame, [
            ("Tambah dokter", self.add_doctor), ("Ubah dokter", self.update_doctor),
            ("Cari ID (Hash)", self.search_doctor), ("Hapus dokter", self.delete_doctor),
            ("Info / slot Hash Table", self.show_hash_info),
        ])

    def _build_queue_tab(self):
        frame = self._tab("Antrean | Queue + Triase")
        ttk.Label(frame, text="Antrean Pasien berdasarkan Triase + FIFO", style="Title.TLabel").pack(anchor="w")
        ttk.Label(frame, text=(
            "Prioritas ditetapkan petugas setelah triase. DARURAT didahulukan, "
            "SEGERA berikutnya, REGULER setelahnya; dalam prioritas sama berlaku FIFO."
        ), wraplength=1080).pack(anchor="w", pady=(2, 4))
        self.queue_tree = self._tree(
            frame, ("nomor", "id_pasien", "keluhan", "prioritas"),
            {"nomor": 75, "id_pasien": 105, "keluhan": 430, "prioritas": 135})
        self.queue_tree.tag_configure("triage_darurat", background="#FCE8E6", foreground="#A61B1B")
        self.queue_tree.tag_configure("triage_segera", background="#FFF4D6", foreground="#805500")
        self.queue_tree.tag_configure("triage_reguler", background="#E7F5EA", foreground="#245C35")
        legend = ttk.Frame(frame)
        legend.pack(fill="x", pady=(0, 4))
        ttk.Label(legend, text="MERAH: Darurat", foreground="#A61B1B").pack(side="left", padx=(0, 18))
        ttk.Label(legend, text="KUNING: Segera", foreground="#805500").pack(side="left", padx=(0, 18))
        ttk.Label(legend, text="HIJAU: Reguler", foreground="#245C35").pack(side="left")
        self._buttons(frame, [
            ("Daftarkan antrean", self.enqueue_patient), ("Ubah prioritas", self.change_queue_priority),
            ("Lihat pasien terdepan", self.show_front), ("Panggil & periksa", self.serve_next),
            ("Batalkan antrean", self.cancel_queue), ("Refresh", self.refresh_all),
        ])

    def _build_history_tab(self):
        frame = self._tab("Riwayat | Linked List")
        ttk.Label(frame, text="Riwayat Pemeriksaan Pasien", style="Title.TLabel").pack(anchor="w")
        ttk.Label(frame, text="Masukkan ID pasien untuk menampilkan, mencari, atau menghapus catatan pemeriksaan.").pack(anchor="w", pady=(2, 4))
        self.history_tree = self._tree(frame, ("id_pemeriksaan", "id_pasien", "id_dokter", "tanggal", "keluhan", "status"),
                                       {"id_pemeriksaan": 130, "id_pasien": 100, "id_dokter": 100, "tanggal": 110, "keluhan": 240, "status": 100})
        self._buttons(frame, [
            ("Tampilkan riwayat pasien", self.show_history), ("Cari pemeriksaan", self.search_examination),
            ("Ubah pemeriksaan/status", self.update_examination), ("Hapus pemeriksaan", self.delete_examination),
        ])

    def _build_action_tab(self):
        frame = self._tab("Aksi | Stack + Undo")
        ttk.Label(frame, text="Riwayat Aksi (Stack - LIFO)", style="Title.TLabel").pack(anchor="w")
        ttk.Label(frame, text="Aksi terbaru berada di posisi paling atas (TOP).").pack(anchor="w", pady=(2, 4))
        self.action_tree = self._tree(frame, ("posisi", "jenis", "keterangan"),
                                      {"posisi": 90, "jenis": 190, "keterangan": 560})
        self.action_status = ttk.Label(frame, text="Stack kosong.")
        self.action_status.pack(anchor="w", pady=(0, 5))
        self._buttons(frame, [
            ("Peek (lihat TOP)", self.peek_action), ("Undo (Pop)", self.undo_action),
        ])

    def _build_room_tab(self):
        frame = self._tab("Ruang | Graph")
        ttk.Label(frame, text="Keterhubungan Ruang Pelayanan", style="Title.TLabel").pack(anchor="w")
        ttk.Label(frame, text="Graph utama tak berarah dan tidak berbobot; BFS memakai Queue dan DFS memakai Stack buatan sendiri.").pack(anchor="w", pady=(2, 4))
        self._buttons(frame, [
            ("Tambah ruang", self.add_room), ("Muat ruang simulasi", self.setup_rooms),
            ("Hubungkan ruang", self.connect_rooms), ("Hapus ruang", self.delete_room),
            ("Rute Pendaftaran → Farmasi", self.show_clinic_route),
            ("Ruang terjangkau", self.show_reachable),
            ("BFS", lambda: self.traverse_graph("BFS")),
            ("DFS", lambda: self.traverse_graph("DFS")),
        ])
        self.graph_canvas = tk.Canvas(frame, height=220, bg="#F6FAFC", highlightthickness=1,
                                      highlightbackground="#C8D7DF")
        self.graph_canvas.pack(fill="x", expand=False, pady=(4, 2))
        ttk.Label(frame, text="Adjacency list ruang:").pack(anchor="w", pady=(4, 0))
        self.room_tree = self._tree(frame, ("ruang", "terhubung"), {"ruang": 130, "terhubung": 650})
        self.room_tree.configure(height=4)

    def _build_dashboard_tab(self):
        frame = self._tab("Ringkasan")
        ttk.Label(frame, text="Ringkasan Sistem Klinik", style="Title.TLabel").pack(anchor="w")
        self.summary = tk.Label(frame, text="", justify="left", anchor="w", font=("Consolas", 11),
                                bg="#EDF4F7", fg="#123B52", padx=22, pady=20)
        self.summary.pack(fill="x", pady=10)
        ttk.Label(frame, text="Seluruh data merupakan data simulasi, bukan data pasien atau dokter sebenarnya.",
                  font=("Segoe UI", 9, "italic")).pack(anchor="w", pady=8)
        self._buttons(frame, [("Muat 100 pasien + 10 dokter", self.load_sample),
                              ("Simpan data", self.save_data), ("Muat data tersimpan", self.load_data),
                              ("Refresh tampilan", self.refresh_all)])

    # ---------- utilities ----------
    def _ask(self, title, prompt, initialvalue=None):
        return simpledialog.askstring(title, prompt, parent=self.root, initialvalue=initialvalue)

    def _error(self, error):
        messagebox.showerror("Perhatian", str(error), parent=self.root)

    def _fill(self, tree, rows, empty_message="Belum ada data"):
        tree.delete(*tree.get_children())
        if not rows:
            columns = tree["columns"]
            values = ["—"] * len(columns)
            if len(values) > 1:
                values[1] = empty_message
            elif values:
                values[0] = empty_message
            tree.insert("", "end", values=values, tags=("placeholder",))
            return
        for row in rows:
            tree.insert("", "end", values=row)

    def _show_text(self, title, content, width=760, height=520):
        window = tk.Toplevel(self.root)
        window.title(title)
        window.geometry(f"{width}x{height}")
        text = tk.Text(window, wrap="none", font=("Consolas", 10), padx=10, pady=10)
        ybar = ttk.Scrollbar(window, orient="vertical", command=text.yview)
        xbar = ttk.Scrollbar(window, orient="horizontal", command=text.xview)
        text.configure(yscrollcommand=ybar.set, xscrollcommand=xbar.set)
        text.grid(row=0, column=0, sticky="nsew")
        ybar.grid(row=0, column=1, sticky="ns")
        xbar.grid(row=1, column=0, sticky="ew")
        window.rowconfigure(0, weight=1)
        window.columnconfigure(0, weight=1)
        text.insert("1.0", content)
        text.configure(state="disabled")

    # ---------- refresh ----------
    def refresh_all(self):
        s = self.service
        self._fill(self.patient_tree, [(p.id_pasien, p.nama, p.umur, p.alamat, p.kontak) for p in s.patients],
                   "Belum ada pasien")
        self._fill(self.doctor_tree, [(d.id_dokter, d.nama, d.spesialisasi) for d in s.doctors],
                   "Belum ada dokter")
        self.queue_tree.delete(*self.queue_tree.get_children())
        if not len(s.queue):
            self._fill(self.queue_tree, [], "Antrean masih kosong")
        else:
            for ticket in s.queue:
                tag = {
                    "DARURAT": "triage_darurat",
                    "SEGERA": "triage_segera",
                    "REGULER": "triage_reguler",
                }[ticket.prioritas]
                self.queue_tree.insert(
                    "", "end",
                    values=(ticket.nomor, ticket.id_pasien, ticket.keluhan, ticket.prioritas),
                    tags=(tag,))
        self._fill(self.room_tree, [(vertex, ", ".join(neighbors) or "-",) for vertex, neighbors in s.room_graph.adj.items()],
                   "Belum ada ruang")
        self._refresh_actions()
        if not self.history_tree.get_children():
            self._fill(self.history_tree, [], "Pilih pasien untuk melihat riwayat")
        self._draw_graph()
        edges = sum(len(neighbors) for neighbors in s.room_graph.adj.values()) // 2
        self.summary.config(text=(
            f"Pasien              : {len(s.patients):>5}  | Array kapasitas {s.patients.capacity:<5} | BST {len(s.patient_bst):>5} node (tinggi {s.patient_bst.height()})\n"
            f"Dokter              : {len(s.doctors):>5}  | Array kapasitas {s.doctors.capacity:<5} | Hash {s.doctor_hash.size}/{s.doctor_hash.capacity} (LF {s.doctor_hash.load_factor:.2f}; occupied {s.doctor_hash.occupied_load_factor:.2f})\n"
            f"Antrean aktif       : {len(s.queue):>5}  | Triase + FIFO per prioritas\n"
            f"Riwayat aksi        : {len(s.actions):>5}  | Stack LIFO\n"
            f"Ruang pelayanan     : {len(s.room_graph.adj):>5}  | Graph: {edges} sisi, tak berarah\n"
            f"Riwayat pemeriksaan : Linked List pada setiap data pasien"
        ))

    def _refresh_actions(self):
        self.action_tree.delete(*self.action_tree.get_children())
        actions = list(self.service.actions)
        if not actions:
            self._fill(self.action_tree, [], "Belum ada aksi")
        else:
            for index, action in enumerate(actions, start=1):
                tags = ("top",) if index == 1 else ()
                marker = "TOP → " if index == 1 else ""
                self.action_tree.insert("", "end", values=(index, action.jenis, marker + action.keterangan), tags=tags)
        top = actions[0] if actions else None
        self.action_status.config(text=f"Jumlah aksi: {len(actions)} | TOP: {top or '-'}")

    # ---------- patients: Array + BST ----------
    def add_patient(self):
        try:
            pid = self._ask("Tambah pasien", "ID pasien (contoh P101):")
            if pid is None: return
            name = self._ask("Tambah pasien", "Nama:")
            age = self._ask("Tambah pasien", "Umur:")
            address = self._ask("Tambah pasien", "Alamat simulasi:")
            contact = self._ask("Tambah pasien", "Kontak simulasi:")
            if None in (name, age, address, contact): return
            self.service.add_patient(pid, name, int(age), address, contact)
            self.refresh_all()
            messagebox.showinfo("Pasien", "Data pasien berhasil ditambahkan.", parent=self.root)
        except Exception as error:
            self._error(error)

    def update_patient(self):
        pid = self._ask("Ubah pasien", "ID pasien yang akan diubah:")
        if not pid: return
        patient = self.service.find_patient(pid)
        if patient is None:
            self._error(f"Pasien {pid} tidak ditemukan.")
            return
        name = self._ask("Ubah pasien", "Nama baru (kosong = tetap):", patient.nama)
        if name is None: return
        age = self._ask("Ubah pasien", "Umur baru (kosong = tetap):", str(patient.umur))
        if age is None: return
        address = self._ask("Ubah pasien", "Alamat baru (kosong = tetap):", patient.alamat)
        if address is None: return
        contact = self._ask("Ubah pasien", "Kontak baru (kosong = tetap):", patient.kontak)
        if contact is None: return
        try:
            self.service.update_patient(pid, name or None, int(age) if age.strip() else None,
                                        address or None, contact or None)
            self.refresh_all()
            messagebox.showinfo("Pasien", "Data pasien berhasil diperbarui.", parent=self.root)
        except Exception as error:
            self._error(error)

    def search_patient(self):
        pid = self._ask("Cari pasien (BST)", "Masukkan ID pasien:")
        if pid:
            patient = self.service.find_patient(pid)
            messagebox.showinfo("Hasil pencarian BST", str(patient) if patient else "Pasien tidak ditemukan.", parent=self.root)

    def delete_patient(self):
        pid = self._ask("Hapus pasien", "ID pasien:")
        if not pid: return
        patient = self.service.find_patient(pid)
        if patient is None:
            self._error(f"Pasien {pid} tidak ditemukan.")
            return
        if messagebox.askyesno("Konfirmasi", f"Hapus pasien {patient.nama} ({patient.id_pasien})?", parent=self.root):
            try:
                self.service.delete_patient(pid)
                self.refresh_all()
                messagebox.showinfo("Pasien", "Pasien dihapus. Aksi dapat dibatalkan melalui Stack/Undo.", parent=self.root)
            except Exception as error:
                self._error(error)

    def show_bst(self):
        tree = self.service.patient_bst
        content = ("BENTUK BST (diputar 90 derajat; cabang kanan di atas)\n"
                   + "\n".join(tree.tree_lines()) + "\n\n"
                   + "PREORDER : " + " -> ".join(tree.preorder()) + "\n"
                   + "INORDER  : " + " -> ".join(tree.inorder()) + "\n"
                   + "POSTORDER: " + " -> ".join(tree.postorder()) + "\n"
                   + f"TINGGI BST: {tree.height()} level\n"
                   + "Catatan: inorder menghasilkan key terurut menaik.")
        self._show_text("Traversal dan Bentuk BST", content, 650, 600)

    def show_array_info(self):
        s = self.service
        self._show_text("Informasi Array Dinamis",
            f"Pasien : ukuran {len(s.patients)}, kapasitas {s.patients.capacity}\n"
            f"Dokter : ukuran {len(s.doctors)}, kapasitas {s.doctors.capacity}\n"
            f"Ruang  : ukuran {len(s.rooms)}, kapasitas {s.rooms.capacity}\n\n"
            "Operasi: append, insert(index), get(index), set(index), remove_at(index), index_of(predicate).\n"
            "Kompleksitas: akses O(1); append amortized O(1); sisip/hapus indeks O(n); pencarian O(n).", 650, 300)

    # ---------- doctors: Array + Hash Table ----------
    def add_doctor(self):
        try:
            did = self._ask("Tambah dokter", "ID dokter (contoh D011):")
            if did is None: return
            name = self._ask("Tambah dokter", "Nama dokter:")
            spec = self._ask("Tambah dokter", "Spesialisasi:")
            if None in (name, spec): return
            self.service.add_doctor(did, name, spec)
            self.refresh_all()
            messagebox.showinfo("Dokter", "Data dokter berhasil ditambahkan.", parent=self.root)
        except Exception as error:
            self._error(error)

    def update_doctor(self):
        did = self._ask("Ubah dokter", "ID dokter yang akan diubah:")
        if not did: return
        doctor = self.service.find_doctor(did)
        if doctor is None:
            self._error(f"Dokter {did} tidak ditemukan.")
            return
        name = self._ask("Ubah dokter", "Nama baru (kosong = tetap):", doctor.nama)
        if name is None: return
        spec = self._ask("Ubah dokter", "Spesialisasi baru (kosong = tetap):", doctor.spesialisasi)
        if spec is None: return
        try:
            self.service.update_doctor(did, name or None, spec or None)
            self.refresh_all()
            messagebox.showinfo("Dokter", "Data dokter berhasil diperbarui.", parent=self.root)
        except Exception as error:
            self._error(error)

    def search_doctor(self):
        did = self._ask("Cari dokter (Hash Table)", "Masukkan ID dokter:")
        if did:
            doctor = self.service.find_doctor(did)
            messagebox.showinfo("Hasil pencarian Hash Table", str(doctor) if doctor else "Dokter tidak ditemukan.", parent=self.root)

    def delete_doctor(self):
        did = self._ask("Hapus dokter", "ID dokter:")
        if not did: return
        doctor = self.service.find_doctor(did)
        if doctor is None:
            self._error(f"Dokter {did} tidak ditemukan.")
            return
        if messagebox.askyesno("Konfirmasi", f"Hapus dokter {doctor.nama} ({doctor.id_dokter})?", parent=self.root):
            try:
                self.service.delete_doctor(did)
                self.refresh_all()
                messagebox.showinfo("Dokter", "Dokter dihapus dari Array dan Hash Table.", parent=self.root)
            except Exception as error:
                self._error(error)

    def show_hash_info(self):
        table = self.service.doctor_hash
        lines = ["DEMONSTRASI HASH TABLE", "Fungsi hash: polynomial rolling hash, h = (h x 31 + kode ASCII karakter) modulo kapasitas.",
                 f"Kapasitas: {table.capacity}", f"Jumlah data: {table.size}",
                 f"Load factor: {table.load_factor:.3f} (batas resize {table.max_load:.2f})",
                 f"Collision tercatat: {table.collisions}",
                 f"Tombstone: {table.tombstones} | Occupied load factor: {table.occupied_load_factor:.3f}",
                 "Collision handling: open addressing dengan linear probing.", "", "SLOT TABLE:"]
        lines.extend(f"{index:>3} : {value}" for index, value in table.snapshot())
        lines.append("\nData tersimpan:")
        lines.extend(f"{key} -> {value.nama}" for key, value in table.items())
        demo = HashTable(capacity=16)
        demo.insert("D001", "Dokter contoh A")
        demo.insert("D012", "Dokter contoh B")
        lines += ["", "DEMONSTRASI COLLISION (TABEL CONTOH TERPISAH)",
                  f"hash(D001) = {demo.hash_index('D001')}",
                  f"hash(D012) = {demo.hash_index('D012')} (indeks awal sama)",
                  f"Collision terselesaikan = {demo.collisions}",
                  "Slot terpakai: " + ", ".join(f"{i}:{v}" for i, v in demo.snapshot() if v != "(kosong)"),
                  "D012 menempati slot berikutnya melalui linear probing."]
        resize_demo = HashTable(capacity=8)
        for number in range(1, 11):
            resize_demo.insert(f"D{number:03d}", f"Dokter {number}")
        lines += ["", "DEMONSTRASI RESIZING (TABEL CONTOH TERPISAH)",
                  f"Kapasitas awal 8 -> kapasitas akhir {resize_demo.capacity} setelah 10 data.",
                  f"Load factor akhir {resize_demo.load_factor:.3f}; ambang resize {resize_demo.max_load:.2f}."]
        self._show_text("Informasi Hash Table", "\n".join(lines), 700, 600)

    # ---------- queue ----------
    def enqueue_patient(self):
        try:
            pid = self._ask("Antrean", "ID pasien:")
            if not pid: return
            complaint = self._ask("Antrean", "Keluhan:")
            if complaint is None: return
            priority = self._ask(
                "Triase pasien",
                "Pilih hasil triase yang ditetapkan petugas:\n"
                "DARURAT / SEGERA / REGULER\n\n"
                "Prioritas default: REGULER",
                "REGULER")
            if priority is None: return
            ticket = self.service.enqueue_patient(pid, complaint, priority)
            self.refresh_all()
            messagebox.showinfo("Antrean", ticket.detail() +
                                "\nUrutan antrean diperbarui berdasarkan triase.",
                                parent=self.root)
        except Exception as error:
            self._error(error)

    def change_queue_priority(self):
        try:
            pid = self._ask("Ubah prioritas antrean", "ID pasien yang akan diubah:")
            if not pid: return
            current = next((ticket for ticket in self.service.queue
                            if ticket.id_pasien == pid.strip().upper()), None)
            if current is None:
                raise ValueError(f"Pasien {pid} tidak ditemukan dalam antrean.")
            priority = self._ask(
                "Ubah prioritas antrean",
                f"Prioritas saat ini: {current.prioritas}\n"
                "Masukkan prioritas hasil penilaian ulang petugas:\n"
                "DARURAT / SEGERA / REGULER",
                current.prioritas)
            if priority is None: return
            ticket = self.service.set_queue_priority(pid, priority)
            self.refresh_all()
            messagebox.showinfo(
                "Prioritas diperbarui",
                ticket.detail() + "\nPerubahan dapat dibatalkan melalui menu Aksi + Undo.",
                parent=self.root)
        except Exception as error:
            self._error(error)

    def show_front(self):
        try:
            ticket = self.service.queue.front()
            messagebox.showinfo("Antrean terdepan", ticket.detail(), parent=self.root)
        except Exception as error:
            self._error(error)

    def serve_next(self):
        try:
            if self.service.queue.is_empty():
                raise ValueError("Antrean kosong.")
            did = self._ask("Panggil pasien", "ID dokter yang memeriksa:")
            if not did: return
            _, patient, doctor, exam = self.service.serve_next(did)
            self.refresh_all()
            messagebox.showinfo("Pemeriksaan", f"{patient.nama} diperiksa oleh {doctor.nama}.\nID: {exam.id_pemeriksaan}", parent=self.root)
        except Exception as error:
            self._error(error)

    def cancel_queue(self):
        pid = self._ask("Batalkan antrean", "ID pasien yang membatalkan antrean:")
        if not pid:
            return
        ticket = next((item for item in self.service.queue if item.id_pasien == pid.strip().upper()), None)
        if ticket is None:
            self._error(f"Pasien {pid} tidak ditemukan dalam antrean.")
            return
        if not messagebox.askyesno("Konfirmasi pembatalan", f"Batalkan tiket {ticket.nomor:03d} milik {ticket.id_pasien}?", parent=self.root):
            return
        try:
            self.service.cancel_queue(pid)
            self.refresh_all()
            messagebox.showinfo("Antrean", "Antrean berhasil dibatalkan. Aksi dapat di-Undo.", parent=self.root)
        except Exception as error:
            self._error(error)

    # ---------- history: linked list ----------
    def show_history(self):
        pid = self._ask("Riwayat pemeriksaan", "ID pasien:")
        if not pid: return
        try:
            patient, history = self.service.get_history(pid)
            self._fill(self.history_tree, [(e.id_pemeriksaan, e.id_pasien, e.id_dokter,
                                           e.tanggal, e.keluhan, e.status) for e in history])
            self.tabs.select(3)
            messagebox.showinfo("Riwayat", f"Menampilkan {len(history)} catatan milik {patient.nama}.", parent=self.root)
        except Exception as error:
            self._error(error)

    def search_examination(self):
        pid = self._ask("Cari pemeriksaan", "ID pasien:")
        if not pid: return
        eid = self._ask("Cari pemeriksaan", "ID pemeriksaan (contoh E001):")
        if not eid: return
        try:
            exam = self.service.find_examination(pid, eid)
            messagebox.showinfo("Hasil pencarian", str(exam) if exam else "Pemeriksaan tidak ditemukan.", parent=self.root)
        except Exception as error:
            self._error(error)

    def update_examination(self):
        pid = self._ask("Ubah pemeriksaan", "ID pasien:")
        if not pid: return
        eid = self._ask("Ubah pemeriksaan", "ID pemeriksaan:")
        if not eid: return
        exam = self.service.find_examination(pid, eid)
        if exam is None:
            self._error(f"Pemeriksaan {eid} tidak ditemukan.")
            return
        tanggal = self._ask("Ubah pemeriksaan", "Tanggal YYYY-MM-DD:", exam.tanggal)
        if tanggal is None: return
        keluhan = self._ask("Ubah pemeriksaan", "Keluhan:", exam.keluhan)
        if keluhan is None: return
        status = self._ask("Ubah status", "Status: Menunggu / Selesai / Batal:", exam.status)
        if status is None: return
        try:
            updated = self.service.update_examination(pid, eid, tanggal or None,
                                                      keluhan or None, status or None)
            self.show_history_for(pid)
            messagebox.showinfo("Pemeriksaan", f"Data diperbarui:\n{updated}", parent=self.root)
        except Exception as error:
            self._error(error)

    def delete_examination(self):
        pid = self._ask("Hapus pemeriksaan", "ID pasien:")
        if not pid: return
        eid = self._ask("Hapus pemeriksaan", "ID pemeriksaan:")
        if not eid: return
        if not messagebox.askyesno("Konfirmasi", f"Hapus pemeriksaan {eid} dari pasien {pid}?", parent=self.root): return
        try:
            self.service.delete_examination(pid, eid)
            self.show_history_for(pid)
            messagebox.showinfo("Riwayat", "Catatan pemeriksaan berhasil dihapus.", parent=self.root)
        except Exception as error:
            self._error(error)

    def show_history_for(self, pid):
        patient, history = self.service.get_history(pid)
        self._fill(self.history_tree, [(e.id_pemeriksaan, e.id_pasien, e.id_dokter,
                                       e.tanggal, e.keluhan, e.status) for e in history])
        self.tabs.select(3)

    # ---------- stack ----------
    def peek_action(self):
        try:
            action = self.service.actions.peek()
            messagebox.showinfo("Stack Peek", f"TOP: {action}", parent=self.root)
        except Exception as error:
            self._error(error)

    def show_actions(self):
        content = "STACK (TOP -> BOTTOM)\n" + "\n".join(
            f"{i}. {action}" for i, action in enumerate(self.service.actions, start=1))
        if len(self.service.actions) == 0:
            content += "(Stack kosong)"
        self._show_text("Seluruh Riwayat Aksi", content, 700, 450)

    def undo_action(self):
        if self.service.actions.is_empty():
            self._error("Tidak ada aksi yang bisa dibatalkan.")
            return
        if not messagebox.askyesno("Konfirmasi Undo", f"Batalkan aksi terakhir?\n{self.service.actions.peek()}", parent=self.root):
            return
        try:
            action = self.service.undo_last_action()
            self.refresh_all()
            messagebox.showinfo("Undo", f"Aksi dibatalkan:\n{action}", parent=self.root)
        except Exception as error:
            self._error(error)

    # ---------- graph ----------
    def add_room(self):
        try:
            rid = self._ask("Tambah ruang", "ID ruang (contoh R005):")
            if rid is None: return
            name = self._ask("Tambah ruang", "Nama ruang:")
            if name is None: return
            self.service.add_room(rid, name)
            self.refresh_all()
            messagebox.showinfo("Graph", "Simpul ruang berhasil ditambahkan.", parent=self.root)
        except Exception as error:
            self._error(error)

    def setup_rooms(self, notify=True):
        try:
            defaults = [("R001", "Pendaftaran"), ("R002", "Pemeriksaan Umum"),
                        ("R003", "Laboratorium"), ("R004", "Farmasi")]
            for rid, name in defaults:
                if self.service.rooms.find(lambda room: room.id_ruang == rid) is None:
                    # Data simulasi tidak dicatat ke Stack Undo.
                    self.service.add_room(rid, name, record_action=False)
            self.service.connect_rooms("R001", "R002", record_action=False)
            self.service.connect_rooms("R001", "R003", record_action=False)
            self.service.connect_rooms("R002", "R004", record_action=False)
            self.refresh_all()
            if notify:
                messagebox.showinfo("Graph", "Empat ruang simulasi dan koneksinya sudah disiapkan.", parent=self.root)
        except Exception as error:
            self._error(error)

    def connect_rooms(self):
        try:
            a = self._ask("Hubungkan ruang", "ID ruang pertama:")
            if not a: return
            b = self._ask("Hubungkan ruang", "ID ruang kedua:")
            if not b: return
            self.service.connect_rooms(a, b)
            self.refresh_all()
            messagebox.showinfo("Graph", f"Koneksi dua arah {a} <-> {b} berhasil.", parent=self.root)
        except Exception as error:
            self._error(error)

    def delete_room(self):
        rid = self._ask("Hapus ruang", "ID ruang yang akan dihapus:")
        if not rid: return
        if not messagebox.askyesno("Konfirmasi", f"Hapus ruang {rid} dan semua koneksinya?", parent=self.root):
            return
        try:
            self.service.remove_room(rid)
            self.graph_highlight = []
            self.refresh_all()
            messagebox.showinfo("Graph", "Ruang dihapus dari adjacency list. Aksi dapat di-Undo.", parent=self.root)
        except Exception as error:
            self._error(error)

    def show_clinic_route(self):
        try:
            route = self.service.get_room_route("R001", "R004")
            if not route:
                raise ValueError("Rute Pendaftaran ke Farmasi belum tersedia. Muat ruang simulasi terlebih dahulu.")
            self.graph_highlight = route
            self.refresh_all()
            labels = {room.id_ruang: room.nama for room in self.service.rooms}
            detail = " -> ".join(f"{rid} ({labels.get(rid, rid)})" for rid in route)
            messagebox.showinfo("Rute Klinik", f"Rute terpendek Pendaftaran ke Farmasi:\n{detail}\n\nJumlah perpindahan: {len(route)-1}", parent=self.root)
        except Exception as error:
            self._error(error)

    def show_reachable(self):
        start = self._ask("Ruang yang terjangkau", "ID ruang awal (contoh R001):", "R001")
        if not start: return
        try:
            reachable = self.service.get_reachable_rooms(start)
            self.graph_highlight = [start.strip().upper()] + reachable
            self.refresh_all()
            messagebox.showinfo("Graph", f"Ruang yang dapat dicapai dari {start}:\n" +
                                (", ".join(reachable) if reachable else "Tidak ada ruang lain yang terhubung."), parent=self.root)
        except Exception as error:
            self._error(error)

    def traverse_graph(self, mode):
        start = self._ask(mode, "ID ruang awal:")
        if not start: return
        try:
            result = self.service.room_graph.bfs(start) if mode == "BFS" else self.service.room_graph.dfs(start)
            if not result:
                messagebox.showwarning(mode, "Simpul tidak ditemukan. Muat konfigurasi ruang terlebih dahulu.", parent=self.root)
            else:
                self.graph_highlight = result
                self.refresh_all()
                messagebox.showinfo(mode, f"Urutan kunjungan {mode}:\n" + " -> ".join(result) + "\n\nKompleksitas: O(V + E)", parent=self.root)
        except Exception as error:
            self._error(error)

    def _draw_graph(self):
        canvas = self.graph_canvas
        canvas.delete("all")
        canvas.create_text(12, 10, anchor="nw", text="Hijau = rute/urutan traversal terakhir",
                           fill="#166534", font=("Segoe UI", 8, "italic"))
        vertices = list(self.service.room_graph.adj.keys())
        if not vertices:
            canvas.create_text(20, 34, anchor="nw", text="Graph kosong. Klik 'Muat ruang simulasi' untuk melihat peta ruang.",
                               fill="#617782", font=("Segoe UI", 10))
            return
        canvas.update_idletasks()
        width = max(canvas.winfo_width(), 650)
        height = max(canvas.winfo_height(), 150)
        import math
        count = len(vertices)
        columns = min(5, max(1, math.ceil(math.sqrt(count))))
        rows = math.ceil(count / columns)
        cell_width = width / columns
        cell_height = height / rows
        positions = {}
        node_rx = min(42, max(25, cell_width / 2 - 12))
        node_ry = min(27, max(18, cell_height / 2 - 6))
        for index, vertex in enumerate(vertices):
            row, column = divmod(index, columns)
            positions[vertex] = ((column + 0.5) * cell_width,
                                 row * cell_height + cell_height / 2 + 5)
        highlighted = set(self.graph_highlight)
        path_edges = set(zip(self.graph_highlight, self.graph_highlight[1:]))
        for vertex, neighbors in self.service.room_graph.adj.items():
            for neighbor in neighbors:
                if vertex < neighbor:
                    x1, y1 = positions[vertex]
                    x2, y2 = positions[neighbor]
                    selected = ((vertex, neighbor) in path_edges or
                                (neighbor, vertex) in path_edges)
                    canvas.create_line(x1, y1, x2, y2,
                                       fill="#15803D" if selected else "#9AAEB8",
                                       width=5 if selected else 2)
        room_names = {room.id_ruang: room.nama for room in self.service.rooms}
        for vertex, (x, y) in positions.items():
            fill = "#86EFAC" if vertex in highlighted else "#DCEAF2"
            outline = "#166534" if vertex in highlighted else "#24566D"
            canvas.create_oval(x-node_rx, y-node_ry, x+node_rx, y+node_ry,
                               fill=fill, outline=outline, width=2)
            canvas.create_text(x, y-5, text=vertex, font=("Segoe UI", 9, "bold"), fill="#123B52")
            canvas.create_text(x, y+11, text=room_names.get(vertex, ""),
                               font=("Segoe UI", 7), fill="#385563")

    def save_data(self):
        try:
            path = self.service.save_to_file(self.data_file)
            messagebox.showinfo("Simpan data", f"Data berhasil disimpan ke:\n{path}\n\nStack Undo tidak disimpan lintas sesi.", parent=self.root)
        except Exception as error:
            self._error(error)

    def load_data(self):
        if not self.data_file.exists():
            self._error(f"Belum ada file data: {self.data_file}\nSimpan data terlebih dahulu.")
            return
        if not messagebox.askyesno("Muat data", "Muat data tersimpan dan mengganti data yang sedang terbuka?", parent=self.root):
            return
        try:
            result = self.service.load_from_file(self.data_file)
            self.graph_highlight = []
            self.refresh_all()
            messagebox.showinfo("Muat data", f"Berhasil memuat {result['patients']} pasien, {result['doctors']} dokter, {result['rooms']} ruang, dan {result['queue']} antrean.\nStack Undo dimulai kosong.", parent=self.root)
        except Exception as error:
            self._error(error)

    # ---------- data simulasi ----------
    def load_sample(self):
        try:
            patients, doctors = generate_sample_data(self.service)
            self.setup_rooms(notify=False)
            self.refresh_all()
            messagebox.showinfo("Data simulasi", f"{patients} pasien dan {doctors} dokter baru ditambahkan.\nSemua data bersifat simulasi.", parent=self.root)
        except Exception as error:
            self._error(error)


def main():
    root = tk.Tk()
    ClinicGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()