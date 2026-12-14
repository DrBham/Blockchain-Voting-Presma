import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import menu_client
from contract import buat_kunci_pemilu
from node import Blockchain, Transaksi
from tests.test_web_dasar import app_uji
from web import akun_cli
from web.models import Pemilih, db
from web.wallet import muat_atau_buat_admin

NIM = "F55125001"


class TestDaftarPemilih(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(tmp.name)  # dompet_<NIM>.pem ditulis di folder kerja
        self.admin = Path(tmp.name) / "admin.pem"
        self.bc = Blockchain(1)

        def kirim(_, tx):
            ok, pesan, _ = self.bc.tambah_transaksi(Transaksi.from_dict(tx.to_dict()))
            return (201, {"pesan": pesan, "pool": len(self.bc.pool)}) if ok else (400, {"error": pesan})

        def panggil(_, endpoint, data=None):
            return 200, {"public_key": self.bc.konteks_pool.terdaftar.get(endpoint.rsplit("/", 1)[1])}

        self.kode = []
        for p in (mock.patch.object(menu_client, "ADMIN_WALLET_PATH", str(self.admin)),
                  mock.patch.object(menu_client, "kirim_transaksi", kirim),
                  mock.patch.object(menu_client, "panggil_node", panggil),
                  mock.patch.object(akun_cli, "create_app", lambda: app_uji(tmp.name)),
                  mock.patch("web.surel.kirim_kode", lambda email, kode: self.kode.append(kode))):
            p.start()
            self.addCleanup(p.stop)

    def deploy(self):
        privat, publik = muat_atau_buat_admin(self.admin)
        tx = Transaksi("admin", None, publik, tipe="CONTRACT_DEPLOY", payload={
            "contract_address": "a" * 40, "nama": "C", "kunci_pemilu": buat_kunci_pemilu()[1]})
        tx.tanda_tangani(privat)
        self.assertTrue(self.bc.tambah_transaksi(tx)[0])

    def buka(self, password="rahasia1"):
        with mock.patch("getpass.getpass", return_value=password):
            return menu_client.buka_dompet(NIM)

    def akun(self):
        with akun_cli._basis_data():
            return db.session.get(Pemilih, NIM)

    def test_daftar_cli_tercatat_di_chain_dan_web_dengan_kunci_sama(self):
        self.deploy()
        dompet = self.buka()
        menu_client.daftarkan_pemilih("node", dompet)
        menu_client.daftarkan_pemilih("node", dompet)  # diulang: tidak ada transaksi atau kode baru
        self.assertEqual(self.bc.konteks_pool.terdaftar, {NIM: dompet.public_key_pem})
        self.assertEqual((len(self.bc.pool), len(self.kode)), (2, 1))
        self.assertEqual(self.akun().public_key, dompet.public_key_pem)
        c = app_uji(Path.cwd()).test_client()
        with c.session_transaction() as s:
            s["csrf_token"] = "t"
        r = c.post("/masuk", data={"csrf_token": "t", "nim": NIM, "pw": "rahasia1", "kode": self.kode[0]})
        self.assertTrue(r.headers.get("Location", "").endswith("/bilik"))
        with c.application.app_context():
            db.engine.dispose()

    def test_dompet_cli_yang_berbeda_diganti_kunci_akun_web(self):
        self.deploy()
        dompet_web = self.buka()
        akun_cli.simpan_akun(dompet_web)
        dompet_web.berkas.unlink()
        with mock.patch.object(akun_cli, "samakan_dompet"):
            lain = self.buka("rahasia2")
        self.assertNotEqual(lain.public_key_pem, dompet_web.public_key_pem)
        with self.assertRaises(ValueError):
            self.buka("rahasia2")  # password bukan password akun web: dompet lama tidak disentuh
        self.assertEqual(len(list(Path().glob("dompet_*.pem"))), 1)
        self.assertEqual(self.buka().public_key_pem, dompet_web.public_key_pem)
        self.assertEqual(len(list(Path().glob(f"dompet_{NIM}.lama-*.pem"))), 1)

    def test_password_dompet_baru_minimal_8_karakter(self):
        with self.assertRaisesRegex(ValueError, "minimal 8 karakter"):
            self.buka("1234567")
        self.assertEqual(list(Path().glob("dompet_*.pem")), [])
        lama = menu_client.Dompet(NIM, b"demo123")  # dompet lama berpassword pendek tetap bisa dibuka
        self.assertEqual(self.buka("demo123").public_key_pem, lama.public_key_pem)

    def test_ditolak_node_tidak_membuat_akun_web(self):
        muat_atau_buat_admin(self.admin)  # contract belum dideploy
        menu_client.daftarkan_pemilih("node", self.buka())
        self.assertIsNone(self.akun())

    def test_tanpa_kunci_panitia_ditolak_dan_kunci_tidak_dibuat(self):
        with self.assertRaises(ValueError):
            menu_client.daftarkan_pemilih("node", self.buka())
        self.assertFalse(self.admin.exists())


if __name__ == "__main__":
    unittest.main()
