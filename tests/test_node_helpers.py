import threading
import unittest
from unittest import mock

import node
from contract import buat_kunci_pemilu
from tests.test_pemilu import ALAMAT, buat_kunci


class TestHelpers(unittest.TestCase):
    def test_cari_port_kosong_returns_int(self):
        p = node.cari_port_kosong(5900, 5)
        self.assertIsInstance(p, int)
        self.assertGreaterEqual(p, 5900)

    def test_deteksi_ip_returns_list(self):
        ips = node.deteksi_ip_non_loopback()
        self.assertIsInstance(ips, list)


class TestBeacon(unittest.TestCase):
    def setUp(self):
        from node import Blockchain, Node
        self.node = Node(5001, [], 4)
        node.NODE = self.node
        node.IFACE_IP = "192.168.137.10"
        node.PORT = 5001

    def test_difficulty_mismatch_ignored(self):
        data = {"type": "presma-node", "http_port": 5002, "difficulty": 2, "genesis": self.node.blockchain.chain[0].hash}
        self.assertIsNone(node.proses_beacon(data, ("192.168.137.20", 9999), self.node))

    def test_genesis_mismatch_ignored(self):
        data = {"type": "presma-node", "http_port": 5002, "difficulty": 4, "genesis": "deadbeef"}
        self.assertIsNone(node.proses_beacon(data, ("192.168.137.20", 9999), self.node))

    def test_self_ignored(self):
        data = {"type": "presma-node", "http_port": 5001, "difficulty": 4, "genesis": self.node.blockchain.chain[0].hash}
        self.assertIsNone(node.proses_beacon(data, ("192.168.137.10", 9999), self.node))

    def test_valid_beacon_adds_peer(self):
        data = {"type": "presma-node", "http_port": 5002, "difficulty": 4, "genesis": self.node.blockchain.chain[0].hash}
        res = node.proses_beacon(data, ("192.168.137.20", 9999), self.node)
        self.assertEqual(res, "192.168.137.20:5002")
        self.assertIn("192.168.137.20:5002", self.node.peers)

    def test_remote_same_port_as_local_peer_added(self):
        self.node.peers.append("127.0.0.1:5002")
        data = {"type": "presma-node", "http_port": 5002, "difficulty": 4, "genesis": self.node.blockchain.chain[0].hash}
        node.proses_beacon(data, ("192.168.137.20", 9999), self.node)
        self.assertIn("192.168.137.20:5002", self.node.peers)


class TestMining(unittest.TestCase):
    def test_tambang_dibatalkan(self):
        block = node.Block(1, [], "0")
        self.assertIsNone(block.tambang(64, berhenti=lambda: True))


if __name__ == "__main__":
    unittest.main()


class TestResolveLatar(unittest.TestCase):
    def test_latar_tidak_memulihkan_rantai_rusak(self):
        from node import Node
        n = Node(5098, [], 1)
        n.blockchain.chain[0].nonce = 99  # rantai lokal dibuat rusak, seperti demo tamper
        n.peers = ["127.0.0.1:1"]  # peer tak terjangkau: resolve normal akan mencoba, latar tidak
        dipanggil = []
        self.addCleanup(setattr, node, "ambil_json", node.ambil_json)
        node.ambil_json = lambda url: dipanggil.append(url) or {}
        self.assertFalse(n.resolve(verbose=False, pulihkan_rusak=False))
        self.assertEqual(dipanggil, [])
        n.resolve(verbose=False)
        self.assertEqual(len(dipanggil), 1)


class TestLogSinkron(unittest.TestCase):
    """Node yang sempat mati: isi block yang disusul tampil di log, dan node asal tahu peer sudah menyusul."""

    def setUp(self):
        pk, pub = buat_kunci()
        tx = node.Transaksi("admin", None, pub, tipe="CONTRACT_DEPLOY", payload={
            "contract_address": ALAMAT, "nama": "PaslonContract", "kunci_pemilu": buat_kunci_pemilu()[1]})
        tx.tanda_tangani(pk)
        self.asal = node.Node(5097, ["127.0.0.1:5096"], 1)
        self.log = []
        patch = mock.patch.object(node, "log", self.log.append)
        patch.start()
        self.addCleanup(patch.stop)
        self.assertTrue(self.asal.blockchain.tambah_transaksi(tx)[0])
        self.block = self.asal.blockchain.tambang_pool()[0]
        self.log.clear()

    def test_transaksi_yang_masuk_saat_menambang_ikut_ditambang(self):
        bc, hasil = node.Blockchain(1), []
        bc.lock_tambang.acquire()  # block lain sedang ditambang
        bc.tambah_transaksi(self.block.transaksi[0])
        t = threading.Thread(target=lambda: hasil.append(bc.tambang_pool()))
        t.start()
        t.join(0.3)
        bc.lock_tambang.release()
        t.join(10)
        self.assertIsNone(hasil[0][1])
        self.assertEqual((len(bc.chain), bc.pool), (2, []))

    def test_resolve_mencetak_isi_block_yang_disusul(self):
        tujuan = node.Node(5096, ["127.0.0.1:5097"], 1)
        chain = {"chain": [b.to_dict() for b in self.asal.blockchain.chain]}
        with mock.patch.object(node, "ambil_json", return_value=chain):
            self.assertTrue(tujuan.resolve(verbose=False))
            teks = "\n".join(self.log)
            self.assertIn("block 1 DITERIMA dari 127.0.0.1:5097", teks)
            self.assertIn(f"CONTRACT DEPLOYED: PaslonContract di alamat {ALAMAT}", teks)
            self.assertNotIn("block 0 DITERIMA", teks)
            self.log.clear()
            self.assertFalse(tujuan.resolve(verbose=False))
            self.assertEqual(self.log, [])  # tidak ada block baru: tidak dicetak ulang

    def test_node_asal_mencetak_saat_peer_menyusul(self):
        peer, ujung = "127.0.0.1:5096", {"hash": self.block.hash}
        with mock.patch.object(node, "kirim_json", side_effect=OSError("mati")), \
                mock.patch.object(node.threading, "Thread") as thread:
            self.asal.broadcast_block(self.block)
            self.asal.broadcast_block(self.block)
        self.assertEqual(thread.call_count, 1)  # satu pemantau per peer
        self.log.clear()
        jawaban = [OSError("mati"), {"block_terakhir": {"hash": "lama"}}, {"block_terakhir": ujung}]
        with mock.patch.object(node, "ambil_json", side_effect=jawaban), mock.patch.object(node.time, "sleep"):
            self.asal.pantau_peer_tertinggal(peer)
        self.assertIn("PEER KEMBALI SINKRON", "\n".join(self.log))
        self.assertEqual(self.asal.tertinggal, {})
