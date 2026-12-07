"""Akun pengguna KosKas: daftar dan masuk (password disimpan sebagai hash)."""
import hashlib
import hmac
import json
import os
import re
from pathlib import Path

FILE_USER = Path("data") / "users.json"


def _hash(password: str, garam: bytes) -> str:
    return hashlib.pbkdf2_hmac("sha256", password.encode(), garam, 100_000).hex()


def _baca() -> dict:
    if FILE_USER.exists():
        return json.loads(FILE_USER.read_text(encoding="utf-8"))
    return {}


def _tulis(data: dict) -> None:
    FILE_USER.parent.mkdir(parents=True, exist_ok=True)
    FILE_USER.write_text(json.dumps(data, indent=2), encoding="utf-8")


def daftar(username: str, password: str) -> str | None:
    """Return None kalau berhasil, atau pesan error kalau gagal."""
    username = username.strip().lower()
    if not re.fullmatch(r"[a-z0-9_]{3,20}", username):
        return "Username 3-20 karakter: huruf kecil, angka, atau _"
    if len(password) < 6:
        return "Password minimal 6 karakter"
    data = _baca()
    if username in data:
        return "Username sudah dipakai"
    garam = os.urandom(16)
    data[username] = {"garam": garam.hex(), "hash": _hash(password, garam)}
    _tulis(data)
    return None


def masuk(username: str, password: str) -> bool:
    akun = _baca().get(username.strip().lower())
    if not akun:
        return False
    cek = _hash(password, bytes.fromhex(akun["garam"]))
    return hmac.compare_digest(cek, akun["hash"])


def folder_user(username: str) -> Path:
    """Folder data milik satu user: data/users/<username>/"""
    folder = Path("data") / "users" / username
    folder.mkdir(parents=True, exist_ok=True)
    return folder