"""Validasi input sederhana. Semua fungsi mengembalikan nilai yang sudah
dibersihkan, atau melempar ValidationError jika tidak valid."""
import re
from datetime import datetime

STATUS_PEMERIKSAAN = ("Menunggu", "Selesai", "Batal")


class ValidationError(ValueError):
    "Dilempar saat input tidak memenuhi aturan."


def validate_id(value, prefix, label="ID"):
    "ID berformat <prefix> + minimal 3 angka, mis. P001."
    v = str(value).strip().upper()
    if not re.fullmatch(rf"{prefix}\d{{3,}}", v):
        raise ValidationError(
            f"{label} harus berformat {prefix} diikuti minimal 3 angka (contoh: {prefix}001)."
        )
    return v


def validate_text(value, label="Teks", min_len=2, max_len=100):
    v = " ".join(str(value).split())          # rapikan spasi berlebih
    if not min_len <= len(v) <= max_len:
        raise ValidationError(f"{label} harus {min_len}-{max_len} karakter.")
    return v


def validate_name(value, label="Nama"):
    v = validate_text(value, label, min_len=2, max_len=60)
    if not re.fullmatch(r"[A-Za-z .'\-]+", v):
        raise ValidationError(f"{label} hanya boleh berisi huruf, spasi, titik, apostrof, atau tanda hubung.")
    return v


def validate_age(value):
    try:
        age = int(str(value).strip())
    except ValueError:
        raise ValidationError("Umur harus berupa angka bulat.")
    if not 0 <= age <= 120:
        raise ValidationError("Umur harus antara 0 dan 120.")
    return age


def validate_phone(value):
    v = re.sub(r"[\s\-]", "", str(value))
    if not re.fullmatch(r"\d{10,13}", v):
        raise ValidationError("Nomor kontak harus 10-13 digit angka.")
    return v


def validate_date(value):
    v = str(value).strip()
    try:
        datetime.strptime(v, "%Y-%m-%d")
    except ValueError:
        raise ValidationError("Tanggal harus berformat YYYY-MM-DD (contoh: 2026-11-15).")
    return v


def validate_status(value):
    v = str(value).strip().capitalize()
    if v not in STATUS_PEMERIKSAAN:
        raise ValidationError("Status harus salah satu dari: " + ", ".join(STATUS_PEMERIKSAAN) + ".")
    return v
