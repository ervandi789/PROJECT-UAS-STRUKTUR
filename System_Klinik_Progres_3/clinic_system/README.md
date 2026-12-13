# Sistem Manajemen Pelayanan Kesehatan Klinik

**Project UAS Struktur Data - Kelompok 2**  
Program Studi Teknik Informatika, Fakultas Sains dan Teknologi, UIN Sultan Syarif Kasim Riau  
Bahasa pemrograman: Python 3.13.7 | GUI: Tkinter | CLI: terminal  
Seluruh data pasien, dokter, alamat, kontak, dan riwayat yang disediakan aplikasi adalah **data simulasi**.

## Anggota kelompok

| No. | Nama                   | NIM         |
| --- | ---------------------- | ----------- |
| 1   | Ervandi Fatkhur Rokhim | 12550112125 |
| 2   | Salman Ihsan           | 12550112205 |

## 1. Latar belakang dan kebutuhan sistem

Klinik membutuhkan aplikasi untuk mengelola pasien, dokter, pemeriksaan, antrean, riwayat kunjungan, dan hubungan antar-ruang pelayanan. Permasalahan yang ditangani dalam simulasi ini adalah pencarian data yang perlu cepat, antrean yang teratur, dan penelusuran riwayat pemeriksaan.

## 2. Struktur data dan pemanfaatannya

| Struktur data      | Implementasi / lokasi                                                                                                         | Dipakai untuk                                                                                                                          |
| ------------------ | ----------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------- |
| Array Dinamis      | `src/structures/dynamic_array.py`                                                                                             | Koleksi daftar pasien, dokter, dan ruang; resize otomatis                                                                              |
| Singly Linked List | `src/structures/linked_list.py`                                                                                               | Riwayat pemeriksaan pada setiap pasien                                                                                                 |
| Stack              | `src/structures/stack.py`                                                                                                     | Log aksi dan Undo (LIFO)                                                                                                               |
| Queue + Triase     | `src/structures/queue_ds.py` (Queue FIFO murni), `src/structures/triage_queue.py` (TriageQueue), `src/models/queue_ticket.py` | Antrean prioritas DARURAT → SEGERA → REGULER; tiga Queue FIFO murni, satu per tingkat, sehingga FIFO untuk prioritas yang sama terjaga |
| Binary Search Tree | `src/structures/bst.py`                                                                                                       | Indeks pasien menurut ID; insert, search, delete, preorder, inorder, postorder, bentuk pohon                                           |
| Hash Table         | `src/structures/hash_table.py`                                                                                                | Indeks dokter menurut ID; polynomial hash, open addressing, linear probing, tombstone, load factor, resizing                           |
| Graph              | `src/structures/graph.py`                                                                                                     | Keterhubungan ruang, rute terpendek, ruang terjangkau, tambah/hapus ruang, BFS dan DFS dengan Queue/Stack buatan sendiri               |

### ADT: atribut, method, dan tanggung jawab kelas

| Kelas / ADT        | Atribut utama                                                                    | Method / operasi utama                                                                                       | Tanggung jawab                                                                                                                                                                                                  |
| ------------------ | -------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `Patient`          | `id_pasien`, `nama`, `umur`, `alamat`, `kontak`, `riwayat`                       | `update()`                                                                                                   | Menyimpan identitas pasien, memvalidasi perubahan data, dan memiliki Linked List riwayat pemeriksaan.                                                                                                           |
| `Doctor`           | `id_dokter`, `nama`, `spesialisasi`                                              | `update()`                                                                                                   | Menyimpan identitas serta spesialisasi dokter dan memvalidasi perubahan data dokter.                                                                                                                            |
| `Examination`      | `id_pemeriksaan`, `id_pasien`, `id_dokter`, `tanggal`, `keluhan`, `status`       | Konstruktor dan `__str__()`                                                                                  | Mewakili satu pemeriksaan/kunjungan pasien.                                                                                                                                                                     |
| `Room`             | `id_ruang`, `nama`                                                               | Konstruktor dan `__str__()`                                                                                  | Menyimpan identitas ruang yang menjadi simpul pada Graph.                                                                                                                                                       |
| `QueueTicket`      | `nomor`, `id_pasien`, `keluhan`, `prioritas`                                     | `normalize_priority()`, `detail()`, `__str__()`                                                              | Menjadi elemen antrean dan menyimpan kategori triase yang ditetapkan petugas: DARURAT, SEGERA, atau REGULER.                                                                                                    |
| `ActionRecord`     | `jenis`, `payload`, `keterangan`                                                 | `__str__()`                                                                                                  | Menyimpan jenis, data, dan deskripsi aksi yang ditempatkan ke Stack untuk Undo.                                                                                                                                 |
| `ClinicService`    | Koleksi pasien/dokter/ruang, Queue, Stack, BST, Hash Table, Graph, penghitung ID | `add_*()`, `update_*()`, `delete_*()`, `find_*()`, `enqueue_patient()`, `serve_next()`, `undo_last_action()` | Mengatur aturan bisnis, validasi antarobjek, integrasi struktur data, dan sinkronisasi daftar dengan indeks.                                                                                                    |
| `DynamicArray`     | array internal, ukuran, kapasitas                                                | `append()`, `insert()`, `get()`, `set()`, `remove_at()`, `find()`                                            | Menyimpan daftar pasien, dokter, dan ruang dengan kapasitas yang dapat berubah.                                                                                                                                 |
| `SinglyLinkedList` | `head`, `tail`, `size`                                                           | `insert_first()`, `insert_last()`, `insert_at()`, `search()`, `delete()`                                     | Menyimpan dan menelusuri riwayat pemeriksaan secara berurutan.                                                                                                                                                  |
| `Queue`            | `front`, `rear`, `size`                                                          | `enqueue()`, `dequeue()`, `front()`, `is_empty()`, `enqueue_front()`, `insert_at()`, `remove()`              | Linked Queue FIFO murni. Operasi inti `enqueue`/`dequeue`/`front` semuanya O(1); `enqueue_front`, `insert_at`, dan `remove` hanya dipakai untuk Undo dan pembatalan tiket.                                      |
| `TriageQueue`      | tiga `Queue` (DARURAT, SEGERA, REGULER)                                          | `enqueue()`, `dequeue()`, `front()`, `index_of()`, `remove()`, `insert_at()`, `enqueue_front()`              | Menyusun antrean triase dari tiga Queue FIFO: tiket masuk ke belakang Queue tingkatnya dan dipanggil dari tingkat tertinggi yang tidak kosong, sehingga urutan kedatangan pada prioritas sama otomatis terjaga. |
| `Stack`            | `top`, `size`                                                                    | `push()`, `pop()`, `peek()`                                                                                  | Menyimpan riwayat aksi dengan prinsip LIFO.                                                                                                                                                                     |
| `BinarySearchTree` | root dan node key-value                                                          | `insert()`, `search()`, `delete()`, `preorder()`, `inorder()`, `postorder()`, `height()`, `tree_lines()`     | Mengindeks pasien; seluruh traversal dan gambar pohon dibuat iteratif agar aman untuk pohon miring.                                                                                                             |
| `HashTable`        | slots, kapasitas, jumlah elemen, tombstone                                       | `insert()`, `search()`, `delete()`, `hash_index()`, `load_factor`, `occupied_load_factor`, resize            | Mengindeks dokter; load factor membedakan data aktif dan slot aktif+tombstone, rehash tidak menambah hitungan collision historis.                                                                               |
| `RoomGraph`        | adjacency list                                                                   | `add_vertex()`, `add_edge()`, `remove_vertex()`, `bfs()`, `dfs()`, `reachable()`, `shortest_path()`          | Menyimpan hubungan ruang klinik, menemukan rute dan ruang terjangkau; BFS memakai Queue dan DFS memakai Stack buatan sendiri.                                                                                   |

### Pencatatan aksi dan Undo (Stack)

Stack mencatat penambahan, perubahan, dan penghapusan data pasien/dokter/ruang; penghubungan dua ruang pada Graph (Undo menghapus sisi tersebut); pendaftaran dan pembatalan antrean; pembuatan, perubahan, dan penghapusan pemeriksaan. Undo membatalkan aksi terakhir sesuai prinsip LIFO. Ketika Undo membatalkan pemeriksaan, catatan pemeriksaan dihapus dari Linked List dan tiket pasien dikembalikan ke **depan Queue** karena tiket tersebut sebelumnya merupakan tiket terdepan. Pendaftaran antrean mengurutkan tiket berdasarkan triase (DARURAT, SEGERA, REGULER), dan FIFO dipertahankan di antara tiket dengan prioritas yang sama. Perubahan prioritas dicatat di Stack sehingga dapat di-Undo ke prioritas dan posisi sebelumnya. Undo pendaftaran antrean menghapus tiket yang sebelumnya ditambahkan. Penghapusan pasien maupun dokter ditolak jika entitas masih terhubung dengan riwayat pemeriksaan; pasien juga tidak dapat dihapus ketika masih berada dalam antrean. Undo penghapusan memulihkan posisi semula pada Array, nomor tiket dan ID pemeriksaan terakhir yang dibatalkan dapat digunakan kembali.

Pemuatan data simulasi massal tidak dicatat satu per satu ke Stack, agar data awal tidak memenuhi riwayat Undo. Aksi pengguna setelah pemuatan data tetap dicatat.

## 3. Cara menjalankan

Tidak ada pustaka tambahan yang perlu dipasang. Pastikan Python 3.10 atau lebih baru sudah terpasang.

```bash
# Masuk ke folder clinic_system
python gui.py

# Atau jalankan versi terminal
python main.py

# Jalankan demonstrasi alur fitur utama tanpa input interaktif
python demo.py
```

### Data simulasi

- Pada GUI: buka tab **Ringkasan**, lalu klik **Muat 100 pasien + 10 dokter**.
- Pada CLI: pilih menu **7. Muat Data Simulasi**.
- Data uji kecil tersedia pada `data/data_uji.json`: 7 pasien (P005, P003, P008, P001, P004, P007, P009 sehingga BST setinggi 3 level), 3 dokter (D001, D002, D012 yang menunjukkan collision), 4 ruang beserta koneksinya, dua tiket antrean, dan satu riwayat pemeriksaan. Untuk memakainya di CLI/GUI, salin file itu menjadi `data/clinic_data.json`, lalu pilih menu **10. Muat data dari JSON**. `demo.py` memuat file ini secara otomatis.
- Data menggunakan seed tetap agar demonstrasi dapat diulang. Data simulasi tidak dimaksudkan sebagai data pasien nyata.
- Menu **Simpan data** dan **Muat data tersimpan** pada CLI/GUI menyimpan data domain ke `data/clinic_data.json`. Riwayat Stack/Undo sengaja tidak disimpan lintas sesi.

## 4. Fitur aplikasi

### CLI

Menu utama memuat: Kelola Pasien (Array + BST), Kelola Dokter (Array + Hash Table), Antrean (Queue + triase, ubah prioritas, batalkan antrean), Riwayat Pemeriksaan (Linked List termasuk edit status), Riwayat Aksi & Undo (Stack), Ruang Pelayanan (Graph), Muat Data Simulasi, Ringkasan, Simpan JSON, dan Muat JSON.

### GUI

| Tab       | Fitur utama                                                                                                                                |
| --------- | ------------------------------------------------------------------------------------------------------------------------------------------ |
| Pasien    | Tambah, ubah, cari dengan BST, hapus, traversal/bentuk BST, informasi kapasitas Array                                                      |
| Dokter    | Tambah, ubah, cari dengan Hash Table, hapus, fungsi hash, slot, collision, load factor                                                     |
| Antrean   | Enqueue dengan triase petugas, DARURAT/SEGERA/REGULER, FIFO dalam prioritas sama, ubah prioritas, lihat front, panggil, batalkan, dan Undo |
| Riwayat   | Lihat riwayat per pasien, cari, edit tanggal/keluhan/status (Menunggu/Selesai/Batal), dan hapus pemeriksaan                                |
| Aksi      | Stack menandai baris TOP, peek, Undo dengan konfirmasi                                                                                     |
| Ruang     | Canvas Graph, tambah/hapus ruang, hubungkan ruang, rute Pendaftaran ke Farmasi, ruang terjangkau, BFS/DFS dengan sorotan                   |
| Ringkasan | Jumlah pasien/dokter/antrean, kapasitas, BST/Hash, Graph, tombol muat/simpan JSON                                                          |

### Aturan antrean triase

1. Petugas memilih tingkat triase saat mendaftarkan pasien ke antrean: `DARURAT`, `SEGERA`, atau `REGULER`.
2. Urutan antrean disusun berdasarkan tingkat tersebut: DARURAT lebih dahulu, kemudian SEGERA, lalu REGULER.
3. Pasien pada tingkat triase yang sama tetap mengikuti urutan kedatangan (FIFO).
4. Petugas dapat memilih **Ubah prioritas** jika hasil penilaian ulang mengharuskan perubahan tingkat triase. Perubahan dicatat oleh Stack dan dapat di-Undo.
5. Warna di GUI: merah = DARURAT, kuning = SEGERA, hijau = REGULER.
6. Implementasi: `TriageQueue` memegang tiga Queue FIFO murni. Pendaftaran antrean hanya `enqueue` ke Queue tingkatnya (O(1)), dan pemanggilan mengambil dari tingkat tertinggi yang tidak kosong (O(1)). Tidak ada penyisipan di tengah Queue pada alur normal; operasi O(n) hanya terjadi pada ubah prioritas, pembatalan tiket, dan Undo.

**Batasan simulasi:** aplikasi tidak menentukan diagnosis atau tingkat triase secara otomatis. Tingkat triase hanya contoh kategori untuk tugas struktur data dan harus ditetapkan oleh petugas berdasarkan prosedur klinis yang berlaku. Aplikasi ini bukan alat triase klinis untuk penggunaan nyata.

## 5. Detail implementasi algoritma

### BST pasien

Key yang digunakan adalah ID pasien. Insert, search, dan delete memiliki kompleksitas `O(h)`, dengan `h` tinggi pohon. Pada pohon yang relatif seimbang, rata-rata mendekati `O(log n)`; pada pohon miring, kasus terburuk `O(n)`. Implementasi ini tidak menggunakan balancing otomatis. Traversal preorder, inorder, dan postorder tersedia, dan bentuk BST ditampilkan pada CLI serta GUI.

### Hash Table dokter

Fungsi hash memakai polynomial rolling hash: `h = (h * 31 + kode_ASCII_karakter) mod kapasitas`. Collision ditangani menggunakan open addressing dengan linear probing. Slot yang dihapus ditandai tombstone agar pencarian elemen berikutnya tidak terputus. Resizing dilakukan ketika penambahan akan melewati batas load factor `0,70`, dan kapasitas dapat diperkecil ketika tabel terlalu renggang. Kompleksitas rata-rata insert/search/delete `O(1)` dan kasus terburuk `O(n)`.

**Contoh collision yang dapat didemonstrasikan:** pada data uji dengan Hash Table berkapasitas 8, key `D001`, `D002`, dan `D012` berindeks hash awal 5, 6, dan 5. `D001` mengisi slot 5 dan `D002` mengisi slot 6. `D012` bertabrakan dengan `D001` di slot 5, lalu linear probing melewati slot 5 dan 6 dan menempatkannya di slot 7. Contoh yang sama ditampilkan oleh `demo.py` serta menu informasi Hash Table pada CLI dan GUI.

### Graph ruang pelayanan

Graph utama adalah **tak berarah dan tidak berbobot**. Jika ruang R001 terhubung ke R002, hubungan tersebut juga tercatat dari R002 ke R001. Bobot tidak disimpan karena simulasi hanya merepresentasikan keterhubungan, bukan jarak atau waktu tempuh.

Contoh adjacency list:

```text
R001 (Pendaftaran)       -> R002, R003
R002 (Pemeriksaan Umum)  -> R001, R004
R003 (Laboratorium)     -> R001
R004 (Farmasi)          -> R002
```

Contoh variasi graph:

- Tak berarah, tidak berbobot (graph utama): `R001 -- R002`; kedua arah hubungan tersedia dan tidak ada nilai bobot.
- Berarah, tidak berbobot: `R001 -> R002 -> R003`; hubungan dapat satu arah, misalnya alur layanan yang hanya boleh dilanjutkan ke ruang berikutnya.
- Tak berarah, berbobot: `R001 --(20 meter)-- R002`; kedua arah sama, bobot berupa jarak.
- Berarah, berbobot: `R001 --(3 menit)--> R002`; arah dan biaya perpindahan ditentukan.

BFS menggunakan kelas `Queue` buatan sendiri, sedangkan DFS iteratif menggunakan kelas `Stack` buatan sendiri (tidak memakai `collections.deque` atau rekursi). Keduanya memiliki kompleksitas `O(V + E)` pada adjacency list. Rute terpendek pada graph tak berbobot juga dicari dengan BFS. Fitur GUI menampilkan simpul dan sisi pada Canvas serta memberi sorotan pada urutan BFS/DFS atau rute terpilih. Menu CLI/GUI menyediakan penghapusan ruang melalui `remove_vertex()`.

## 6. Kompleksitas Big-O

| Struktur / operasi                                              | Kompleksitas teoretis                                               |
| --------------------------------------------------------------- | ------------------------------------------------------------------- |
| Array: akses/ubah indeks                                        | `O(1)`                                                              |
| Array: append                                                   | `O(1)` amortized; `O(n)` saat resize                                |
| Array: search                                                   | `O(n)`                                                              |
| Array: insert/delete indeks                                     | `O(n)`                                                              |
| Linked List: insert depan/belakang                              | `O(1)` dengan head/tail                                             |
| Linked List: search/delete/insert pada indeks tertentu          | `O(n)`                                                              |
| Stack: push/pop/peek                                            | `O(1)`                                                              |
| Queue: enqueue/dequeue/front/enqueue di depan                   | `O(1)`                                                              |
| TriageQueue: enqueue/dequeue/front (maksimal 3 Queue diperiksa) | `O(1)`                                                              |
| Queue: ubah prioritas tiket                                     | `O(n)`                                                              |
| Queue: remove tiket tertentu                                    | `O(n)`                                                              |
| BST: insert/search/delete                                       | `O(h)`; rata-rata `O(log n)` bila relatif seimbang, terburuk `O(n)` |
| Hash Table: insert/search/delete                                | rata-rata `O(1)`, terburuk `O(n)`                                   |
| Graph: BFS/DFS                                                  | `O(V + E)`                                                          |

## 7. Pengujian otomatis

```bash
python -m unittest discover -s tests -t . -v
```

Pengujian meliputi triase antrean (prioritas, FIFO per tingkat, ubah prioritas, Undo, kompatibilitas JSON lama), operasi Array, Linked List, Stack, Queue, BST (termasuk pohon miring lebih dari 1.500 node), Hash Table (collision, tombstone, rehash), Graph (rute, keterjangkauan, remove_vertex, BFS/DFS pada rantai lebih dari 1.500 simpul), validasi, pembatalan antrean, Undo, konsistensi data, dan simpan/muat JSON. Jumlah tes aktual dicatat pada `docs/test_results.txt`.

## 8. Pengukuran waktu

```bash
python benchmarks/run_benchmark.py
```

Perintah tersebut menguji ukuran data 100, 1.000, dan 10.000 untuk insert, search, serta delete pada Array, Linked List, BST, dan Hash Table. Selain itu, BST diuji terpisah menggunakan key terurut pada 100, 500, dan 1.000 node. Dataset terurut menghasilkan tinggi BST 100, 500, dan 1.000 (rantai), sehingga kasus terburuk `O(n)` dapat diamati secara langsung. Hasil nyata disimpan ke:

- `docs/benchmark_results.csv`
- `docs/benchmark_results.md`

Waktu dipengaruhi perangkat dan proses lain yang sedang berjalan. Gunakan tren pengukuran dan teori Big-O secara bersamaan.

### Perbandingan hasil pengukuran dengan teori

Faktor terukur (hasil satu kali eksekusi; angka bergeser sedikit tiap dijalankan) adalah waktu pada 10.000 data dibagi waktu pada 100 data (data naik 100 kali), diambil dari `docs/benchmark_results.csv`. O(n) diharapkan naik mendekati 100 kali, O(log n) sekitar 2 kali, dan O(1) hampir datar. Tabel lengkap beserta analisis kasus terburuk BST dibuat otomatis oleh `run_benchmark.py` ke `docs/benchmark_results.md`.

| Struktur    | Operasi | Teori    | Faktor harapan | Faktor terukur |
| ----------- | ------- | -------- | -------------- | -------------- |
| Array       | Search  | O(n)     | 100x           | 97,2x          |
| Array       | Delete  | O(n)     | 100x           | 62,9x          |
| Linked List | Search  | O(n)     | 100x           | 91,9x          |
| Linked List | Delete  | O(n)     | 100x           | 85,3x          |
| BST (acak)  | Search  | O(log n) | 2x             | 2,0x           |
| BST (acak)  | Delete  | O(log n) | 2x             | 2,3x           |
| Hash Table  | Search  | O(1)     | 1x             | 4,1x           |
| Hash Table  | Delete  | O(1)     | 1x             | 1,1x           |

Kesimpulan: Array dan Linked List tumbuh hampir linear, BST acak tumbuh sangat lambat (logaritmik), dan Hash Table jauh lebih landai daripada keduanya (naik beberapa kali, bukan sekitar 100 kali), sesuai O(1) rata-rata; selisih dari 1x muncul akibat cache dan resizing. Pada BST dengan key terurut (kasus terburuk), data 10 kali lebih banyak (100 ke 1.000 node) membuat search naik 8,8 kali dan delete naik 8,6 kali karena pohon menjadi rantai (tinggi = jumlah node).

## 9. Dokumentasi dan pengumpulan GitHub

File `demo.py` adalah demonstrasi program yang dapat dijalankan tanpa input dan output contohnya tersedia pada `docs/demo_output.txt`. Hasil pengujian otomatis terbaru disimpan pada `docs/test_results.txt`, hasil benchmark pada `docs/benchmark_results.csv` dan `docs/benchmark_results.md`.

Untuk mengunggah ke GitHub setelah membuat repository kosong:

```bash
git init
git add .
git commit -m "Progres minggu 3 sistem manajemen klinik"
git branch -M main
git remote add origin https://github.com/USERNAME/NAMA-REPOSITORY.git
git push -u origin main
```

## 10. Penyimpanan data

Data pasien, dokter, riwayat pemeriksaan, ruang, sisi Graph, antrean termasuk prioritas triase, serta penghitung nomor disimpan dalam JSON. File JSON lama yang belum memiliki atribut `prioritas` tetap dapat dimuat dan tiketnya dianggap `REGULER`. Gunakan menu Simpan/Muat pada CLI atau GUI; file default berada di `data/clinic_data.json`. Pemuatan dilakukan secara atomik: data saat ini baru diganti setelah seluruh file berhasil dibaca dan divalidasi. Untuk alasan konsistensi sesi, Stack Undo tidak disimpan; Stack dimulai kosong setelah data dimuat kembali.

## 11. Demonstrasi program

Jalankan `python demo.py` untuk demonstrasi BST (traversal, bentuk pohon, hapus node dua anak), Hash Table (collision, linear probing, resizing), rute Pendaftaran ke Farmasi, ruang terjangkau, BFS, DFS, pembatalan antrean, Undo pembatalan, perubahan status pemeriksaan, Undo perubahan, serta simpan/muat JSON. Output contoh yang dihasilkan berada di `docs/demo_output.txt`.

## 12. Struktur folder

```text
clinic_system/
├── main.py
├── gui.py
├── demo.py
├── README.md
├── src/
│   ├── cli/
│   ├── models/
│   ├── services/
│   ├── structures/
│   └── utils/
├── tests/
├── benchmarks/
├── docs/
└── data/
    └── clinic_data.json  (dibuat saat pengguna menyimpan data)
```
