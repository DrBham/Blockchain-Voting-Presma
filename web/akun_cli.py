"""Satu NIM satu kunci: dompet CLI dan akun web di laptop panitia memakai kunci privat yang sama."""
import time
from contextlib import contextmanager
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from werkzeug.security import generate_password_hash

from web.app import create_app
from web.models import Pemilih, db
from web.pemilih import kirim_kode_baru


@contextmanager
def _basis_data():
    with create_app().app_context():
        try:
            yield
        finally:
            db.session.remove()
            db.engine.dispose()  # di Windows, web_state.db tidak bisa dihapus selama masih terbuka


def samakan_dompet(nim, password):
    """Web -> CLI: kalau NIM punya akun web, dompet CLI memakai kunci akun itu. Dompet lama disimpan, tidak dihapus."""
    with _basis_data():
        p = db.session.get(Pemilih, nim)
        pem = p.kunci_privat_enc if p and p.terverifikasi else None
    berkas = Path(f"dompet_{nim}.pem")
    if pem is None or (berkas.exists() and berkas.read_text() == pem):
        return
    try:
        serialization.load_pem_private_key(pem.encode(), password=password)
    except (ValueError, TypeError):
        raise ValueError(f"{nim} punya akun web, pakai password akun web itu")
    if berkas.exists():
        cadangan = berkas.rename(f"dompet_{nim}.lama-{int(time.time())}.pem")
        print(f"Dompet CLI lama berbeda kunci, disimpan sebagai '{cadangan}'")
    berkas.write_bytes(pem.encode())
    print(f"Dompet {nim} memakai kunci dari akun web")


def simpan_akun(dompet):
    """CLI -> web: buat akun web dari dompet. True kalau akun baru dibuat (kode pemilih dikirim), False kalau sudah ada."""
    with _basis_data():
        p = db.session.get(Pemilih, dompet.nim)
        if p and p.terverifikasi and p.public_key == dompet.public_key_pem:
            return False
        p = p or Pemilih(nim=dompet.nim)
        p.email = f"{dompet.nim}@untad.ac.id"
        p.password_hash = generate_password_hash(dompet.password.decode())
        p.kunci_privat_enc = dompet.berkas.read_text()
        p.public_key = dompet.public_key_pem
        p.terverifikasi = True  # panitia yang mendaftarkan; masuk web tetap butuh kode dari email
        p.kode_terpakai = False
        p.signature_suara = None
        db.session.add(p)
        kirim_kode_baru(p)
        return True
