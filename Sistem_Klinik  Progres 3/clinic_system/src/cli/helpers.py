"""Fungsi bantu tampilan dan input untuk CLI."""
from src.utils.validator import ValidationError


def ask(prompt, validator=None, allow_empty=False):
    """Minta input sampai valid. Jika allow_empty dan input kosong -> None."""
    while True:
        raw = input(prompt).strip()
        if raw == "":
            if allow_empty:
                return None
            print("  ! Input tidak boleh kosong.")
            continue
        if validator is None:
            return raw
        try:
            return validator(raw)
        except ValidationError as err:
            print(f"  ! {err}")


def confirm(prompt):
    return input(f"{prompt} (y/n): ").strip().lower() == "y"


def header(title):
    print("\n" + "=" * 54)
    print(f" {title}")
    print("=" * 54)


def print_table(headers, rows):
    rows = [[str(c) for c in r] for r in rows]
    widths = [len(h) for h in headers]
    for r in rows:
        for i, c in enumerate(r):
            widths[i] = max(widths[i], len(c))
    line = "  " + "-+-".join("-" * w for w in widths)
    print("  " + " | ".join(h.ljust(w) for h, w in zip(headers, widths)))
    print(line)
    for r in rows:
        print("  " + " | ".join(c.ljust(w) for c, w in zip(r, widths)))


def print_paged(headers, rows, page_size=20):
    """Cetak tabel per halaman agar data besar tidak membanjiri layar."""
    rows = list(rows)
    if not rows:
        print("  (data kosong)")
        return
    for start in range(0, len(rows), page_size):
        print_table(headers, rows[start:start + page_size])
        shown = min(start + page_size, len(rows))
        print(f"  -- menampilkan {shown} dari {len(rows)}")
        if shown < len(rows):
            if input("  Enter = lanjut, q = berhenti: ").strip().lower() == "q":
                break
