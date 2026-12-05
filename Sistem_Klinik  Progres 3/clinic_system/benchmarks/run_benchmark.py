"""Benchmark operasi insert/search/delete berbagai struktur data.

Termasuk BST dengan urutan acak dan urutan terurut untuk memperlihatkan
kasus terburuk BST tanpa balancing. Jalankan dari root project.
"""
from __future__ import annotations
import argparse
import csv
import random
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.structures.dynamic_array import DynamicArray
from src.structures.bst import BinarySearchTree
from src.structures.hash_table import HashTable
from src.structures.linked_list import SinglyLinkedList


def make_keys(n: int, seed: int = 2026, ordered=False):
    keys = [f"P{i:05d}" for i in range(1, n + 1)]
    if not ordered:
        random.Random(seed + n).shuffle(keys)
    return keys


def build(kind, keys):
    if kind == "Array":
        ds = DynamicArray()
        for key in keys:
            ds.append((key, key))
    elif kind == "Linked List":
        ds = SinglyLinkedList()
        for key in keys:
            ds.insert_last((key, key))
    elif kind == "BST":
        ds = BinarySearchTree()
        for key in keys:
            ds.insert(key, key)
    else:
        ds = HashTable()
        for key in keys:
            ds.insert(key, key)
    return ds


def insert_batch(kind, keys):
    start = time.perf_counter_ns()
    ds = build(kind, keys)
    elapsed = (time.perf_counter_ns() - start) / 1_000_000
    height = ds.height() if kind == "BST" else ""
    return elapsed, height


def search_batch(kind, ds, probes):
    start = time.perf_counter_ns()
    for key in probes:
        if kind in ("Array", "Linked List"):
            predicate = lambda item, wanted=key: item[0] == wanted
            ds.find(predicate) if kind == "Array" else ds.search(predicate)
        else:
            ds.search(key)
    elapsed = time.perf_counter_ns() - start
    return elapsed / max(1, len(probes)) / 1_000


def delete_one(kind, keys, target):
    ds = build(kind, keys)
    start = time.perf_counter_ns()
    if kind == "Array":
        ds.remove_where(lambda item: item[0] == target)
    elif kind == "Linked List":
        ds.delete(lambda item: item[0] == target)
    else:
        ds.delete(target)
    return (time.perf_counter_ns() - start) / 1_000


def run(sizes, repeats=3, search_probes=300, worst_bst_sizes=None):
    results = []
    for n in sizes:
        keys = make_keys(n)
        rng = random.Random(9000 + n)
        probes = [keys[rng.randrange(n)] for _ in range(min(search_probes, n))]
        target = keys[n // 2]
        for kind in ("Array", "Linked List", "BST", "Hash Table"):
            insert_samples = [insert_batch(kind, keys) for _ in range(repeats)]
            search_ds = build(kind, keys)
            search_samples = [search_batch(kind, search_ds, probes) for _ in range(repeats)]
            delete_samples = [delete_one(kind, keys, target) for _ in range(repeats)]
            results.append({
                "kasus": "acak", "jumlah_data": n, "struktur": kind,
                "insert_total_ms_median": round(statistics.median(x[0] for x in insert_samples), 4),
                "insert_us_per_data": round(statistics.median(x[0] for x in insert_samples) * 1000 / n, 4),
                "search_us_per_operasi": round(statistics.median(search_samples), 4),
                "delete_us_per_operasi": round(statistics.median(delete_samples), 4),
                "tinggi_bst": search_ds.height() if kind == "BST" else "",
                "ulangan": repeats, "jumlah_probe_search": len(probes),
            })

    # Kasus khusus BST: key terurut membuat setiap node menjadi anak kanan.
    selected = worst_bst_sizes if worst_bst_sizes is not None else [100, 500, 1000]
    for n in selected:
        keys = make_keys(n, ordered=True)
        target = keys[-1]  # pencarian/penghapusan pada node terdalam
        insert_samples = [insert_batch("BST", keys) for _ in range(repeats)]
        search_ds = build("BST", keys)
        search_samples = []
        for _ in range(repeats):
            start = time.perf_counter_ns()
            search_ds.search(target)
            search_samples.append((time.perf_counter_ns() - start) / 1_000)
        delete_samples = [delete_one("BST", keys, target) for _ in range(repeats)]
        results.append({
            "kasus": "BST_terurut_terburuk", "jumlah_data": n, "struktur": "BST",
            "insert_total_ms_median": round(statistics.median(x[0] for x in insert_samples), 4),
            "insert_us_per_data": round(statistics.median(x[0] for x in insert_samples) * 1000 / n, 4),
            "search_us_per_operasi": round(statistics.median(search_samples), 4),
            "delete_us_per_operasi": round(statistics.median(delete_samples), 4),
            "tinggi_bst": search_ds.height(),
            "ulangan": repeats, "jumlah_probe_search": 1,
        })
    return results


def analysis_lines(results):
    """Bandingkan faktor kenaikan waktu hasil ukur dengan faktor yang diharapkan teori."""
    import math
    random_rows = [r for r in results if r["kasus"] == "acak"]
    sizes = sorted({r["jumlah_data"] for r in random_rows})
    lines = []
    if len(sizes) >= 2:
        n_small, n_big = sizes[0], sizes[-1]
        by = {(r["struktur"], r["jumlah_data"]): r for r in random_rows}
        linear, log_f = n_big / n_small, math.log2(n_big) / math.log2(n_small)
        theory = {
            "Array": ("O(n)", linear, "O(1) amortized", 1.0),
            "Linked List": ("O(n)", linear, "O(1)", 1.0),
            "BST": ("O(log n)", log_f, "O(log n)", log_f),
            "Hash Table": ("O(1)", 1.0, "O(1) amortized", 1.0),
        }
        lines += [
            "", f"## Perbandingan teori dan hasil ukur (data acak, n = {n_small} -> {n_big}, naik {linear:.0f}x)", "",
            "Faktor terukur = waktu pada n besar dibagi waktu pada n kecil. Operasi O(n) seharusnya naik mendekati "
            f"{linear:.0f}x, O(log n) naik sekitar {log_f:.1f}x, dan O(1) hampir datar (1x). Selisih kecil wajar akibat cache, "
            "garbage collection, dan proses lain.", "",
            "| Struktur | Operasi | Teori | Faktor harapan | Faktor terukur |",
            "|---|---|---|---:|---:|",
        ]
        for kind, (t_search, f_search, t_insert, f_insert) in theory.items():
            small, big = by.get((kind, n_small)), by.get((kind, n_big))
            if not small or not big:
                continue
            def ratio(key):
                return big[key] / small[key] if small[key] else float("nan")
            lines.append(f"| {kind} | Insert (per data) | {t_insert} | {f_insert:.1f}x | {ratio('insert_us_per_data'):.1f}x |")
            lines.append(f"| {kind} | Search | {t_search} | {f_search:.1f}x | {ratio('search_us_per_operasi'):.1f}x |")
            lines.append(f"| {kind} | Delete | {t_search} | {f_search:.1f}x | {ratio('delete_us_per_operasi'):.1f}x |")
    worst = sorted((r for r in results if r["kasus"] == "BST_terurut_terburuk"), key=lambda r: r["jumlah_data"])
    if len(worst) >= 2:
        a, b = worst[0], worst[-1]
        factor = b["jumlah_data"] / a["jumlah_data"]
        lines += [
            "", f"## BST kasus terburuk (key terurut, n = {a['jumlah_data']} -> {b['jumlah_data']}, naik {factor:.0f}x)", "",
            f"Tinggi BST = {a['tinggi_bst']} -> {b['tinggi_bst']} (sama dengan jumlah node, bentuk rantai). "
            f"Search naik {b['search_us_per_operasi'] / a['search_us_per_operasi']:.1f}x dan delete naik "
            f"{b['delete_us_per_operasi'] / a['delete_us_per_operasi']:.1f}x untuk data {factor:.0f}x lebih banyak, sesuai O(n). "
            f"Total waktu insert n data naik {b['insert_total_ms_median'] / a['insert_total_ms_median']:.0f}x, "
            f"mendekati {factor ** 2:.0f}x karena n insert yang masing-masing O(n) berjumlah O(n^2).", "",
        ]
    return lines


def write_outputs(results):
    docs = ROOT / "docs"
    docs.mkdir(exist_ok=True)
    csv_path, md_path = docs / "benchmark_results.csv", docs / "benchmark_results.md"
    fields = list(results[0].keys())
    with csv_path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(results)
    lines = [
        "# Hasil Pengukuran Waktu (Benchmark)", "",
        "Pengukuran menggunakan `time.perf_counter_ns()`; nilai adalah median dari beberapa ulangan.",
        "Kasus acak dipakai untuk perbandingan umum. Kasus `BST_terurut_terburuk` memasukkan key menaik, sehingga BST tanpa balancing menjadi rantai dengan tinggi sama dengan jumlah node.",
        "Waktu absolut bergantung pada komputer; gunakan pola pertumbuhan bersama teori Big-O.", "",
        "| Kasus | Data | Struktur | Insert total (ms) | Insert (us/data) | Search (us/op) | Delete (us/op) | Tinggi BST |",
        "|---|---:|---|---:|---:|---:|---:|---:|",
    ]
    for row in results:
        lines.append(
            f"| {row['kasus']} | {row['jumlah_data']} | {row['struktur']} | "
            f"{row['insert_total_ms_median']:.4f} | {row['insert_us_per_data']:.4f} | "
            f"{row['search_us_per_operasi']:.4f} | {row['delete_us_per_operasi']:.4f} | {row['tinggi_bst']} |"
        )
    lines += ["", "## Interpretasi Big-O", "",
        "- Dynamic Array: akses indeks O(1), append amortized O(1), pencarian/hapus berdasarkan nilai O(n).",
        "- Linked List: insert depan/belakang O(1), pencarian/hapus O(n).",
        "- BST: insert/search/delete O(h). Pada bentuk relatif seimbang sekitar O(log n), sedangkan data terurut tanpa balancing membentuk rantai dengan h=n sehingga operasi dapat O(n).",
        "- Hash Table: rata-rata insert/search/delete O(1), kasus terburuk O(n); resizing/rehash O(n).",
        "- Graph: BFS dan DFS O(V+E). BFS menggunakan Queue buatan sendiri dan DFS menggunakan Stack buatan sendiri.", ""]
    lines += analysis_lines(results)
    md_path.write_text("\n".join(lines), encoding="utf-8")
    return csv_path, md_path


def main():
    parser = argparse.ArgumentParser(description="Benchmark struktur data klinik")
    parser.add_argument("--sizes", nargs="+", type=int, default=[100, 1000, 10000])
    parser.add_argument("--bst-worst-sizes", nargs="+", type=int, default=[100, 500, 1000])
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--probes", type=int, default=300)
    args = parser.parse_args()
    if any(n <= 0 for n in args.sizes + args.bst_worst_sizes) or args.repeats < 1 or args.probes < 1:
        parser.error("sizes, bst-worst-sizes, repeats, dan probes harus bernilai positif")
    results = run(args.sizes, args.repeats, args.probes, args.bst_worst_sizes)
    csv_path, md_path = write_outputs(results)
    print("| Kasus | Data | Struktur | Tinggi BST | Insert ms | Search us | Delete us |")
    print("|---|---:|---|---:|---:|---:|---:|")
    for row in results:
        print(f"| {row['kasus']} | {row['jumlah_data']} | {row['struktur']} | {row['tinggi_bst']} | "
              f"{row['insert_total_ms_median']:.4f} | {row['search_us_per_operasi']:.4f} | {row['delete_us_per_operasi']:.4f} |")
    print(f"\nHasil disimpan: {csv_path.relative_to(ROOT)} dan {md_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
