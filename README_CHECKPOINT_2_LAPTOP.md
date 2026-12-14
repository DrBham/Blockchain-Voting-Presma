# Two-Laptop Demo Guide

One run across two computers that covers every demo checkpoint of Project Based 1 (PB1) and Project Based 2 (PB2). For the project overview and the one-computer trial, see the [main README](README.md). To register your own NIMs or race both laptops to mine a block, follow [How to use it](README.md#-how-to-use-it).

| Laptop | Runs | Address |
| --- | --- | --- |
| **A** (committee) | Node, sample data, web app, client commands | `<IP_A>:5001`, web on port 5000 |
| **B** | Second and third node | `<IP_B>:5002`, `<IP_B>:5003` |

Replace `<IP_A>` and `<IP_B>` with the addresses from `ipconfig`. PB2 needs two nodes; the third is for PB1, which asks for three.

```mermaid
flowchart LR
    V[Browser] --> W[Laptop A<br/>web app]
    W --> A[Laptop A<br/>node 5001]
    A <-->|transactions and blocks| B[Laptop B<br/>node 5002]
    A <--> C[Laptop B<br/>node 5003]
    B <--> C
    classDef a fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A
    classDef b fill:#DCFCE7,stroke:#16A34A,color:#14532D
    class V,W,A a
    class B,C b
```

## 1. Prepare both laptops

1. Do [Step 1](README.md#step-1) of the main README on both laptops and use the same version of the code.
2. Connect both to the same network. A phone hotspot is the most reliable, because campus Wi-Fi often blocks traffic between devices.
3. Open the ports in PowerShell **as Administrator**:

   ```powershell
   # Laptop A
   New-NetFirewallRule -DisplayName "Presma node 5001" -Direction Inbound -Protocol TCP -LocalPort 5001 -Action Allow
   New-NetFirewallRule -DisplayName "Presma web 5000" -Direction Inbound -Protocol TCP -LocalPort 5000 -Action Allow

   # Laptop B
   New-NetFirewallRule -DisplayName "Presma nodes 5002-5003" -Direction Inbound -Protocol TCP -LocalPort 5002-5003 -Action Allow
   ```

4. Run `ipconfig` on both laptops and show the two addresses. **PB1-12**

## 2. Start the nodes

Every terminal must be in the project folder with the virtual environment active (`.\.venv\Scripts\Activate.ps1`). Use one terminal per node and keep them visible: most proof appears in their logs.

```powershell
# Laptop A
python menu_node.py 5001 <IP_B>:5002,<IP_B>:5003

# Laptop B, first terminal
python menu_node.py 5002 <IP_A>:5001,<IP_B>:5003

# Laptop B, second terminal
python menu_node.py 5003 <IP_A>:5001,<IP_B>:5002
```

✅ All nodes print the same `Genesis` line. Check the connection with `Test-NetConnection <IP_B> -Port 5002` on A and `Test-NetConnection <IP_A> -Port 5001` on B: both must end with `TcpTestSucceeded : True`.

## 3. Add sample data and start the web app (Laptop A)

```powershell
python seed_demo.py 127.0.0.1:5001
$env:NODE_URL = "http://127.0.0.1:5001"
$env:PANITIA_PASSWORD = "<choose-a-password>"
python -m flask --app web.app run --host 0.0.0.0 --port 5000
```

Open <http://127.0.0.1:5000/panitia> and sign in.

| Checkpoint | Look at | Expected result |
| --- | --- | --- |
| **PB2-1** | Dashboard, **Node** card | Every node is **Aktif** |
| **PB2-6** | Node log on A | `CONTRACT DEPLOYED` with the contract address, then `STATE CONTRACT BERUBAH` in block 1 |

To deploy live instead of seeding, skip the seed and follow [Demo 4](README.md#empty-chain). Block numbers below then shift, and the sample NIMs in step 5 are missing until you run the seed.

## 4. Manage candidates from the web (PB2)

Do this **before** opening the vote, because candidates are locked afterwards.

| Checkpoint | Do this | Expected result |
| --- | --- | --- |
| **PB2-2** | **Tambah paslon**: number `3`, name `Paslon 3` | Log on A: pool, proof of work, `BLOCK DITERIMA RANTAI`. Log on B: `block 2 DITERIMA dari peer` |
| **PB2-3** | Look at **Pasangan calon** | Paslon 3 is listed with block `#2` |
| **PB2-4** | **Ubah** Paslon 3, change **Visi**, **Simpan**, then open **Riwayat** | Old value, new value, and time |
| **PB2-5** | **Hapus** Paslon 3 | It moves to **Nonaktif**; **Riwayat** still opens |
| **PB2-7** | **Tambah paslon** with number `1` | *Ditolak: nomor paslon 1 sudah dipakai paslon aktif. Tidak ada block baru* |
| **PB2-8** | **Verify chain** | *5 block valid* |
| **PB2-10** | Stop the web app (`Ctrl+C`), delete `web_state.db`, start it again in the same terminal, sign in, click **Rebuild state dari chain** | The same candidate list as before |

## 5. Vote from the command line (PB1)

Click **Buka pemungutan** in the committee room, then use a new terminal on Laptop A. Wallets ask for a password: type `demo123`, or your own for the new one in PB1-1.

| Checkpoint | Command | Expected result |
| --- | --- | --- |
| **PB1-1** | `python menu_client.py identitas F55125001` | Address, public key, and the note that the private key stays in a local file |
| **PB1-2, 3** | `python menu_client.py vote <IP_A>:5001 1 A12119001` | Log on A: the transaction, part of its signature, and `Signature VALID` |
| **PB1-3** | `python menu_client.py vote_ubah <IP_A>:5001 1 2 A12119002` | `DITOLAK`: the signature does not match |
| **PB1-4** | `python menu_client.py vote <IP_A>:5001 2 A12119002` | Log on A: `pending di pool: 2` |
| **PB1-5, 6, 7** | `python menu_client.py mine <IP_A>:5001` | Log on A: `BLOCK CANDIDATE` with the previous hash; nonce, hash, and time; then `BLOCK DITERIMA RANTAI` with an empty pool |
| **PB1-8** | `python menu_client.py validate <IP_B>:5002` | `Rantai VALID untuk seluruh 7 block` |
| **PB1-11, PB2-12** | `python menu_client.py palsu <IP_B>:5002` | `DITOLAK`, HTTP 409, proof of work not valid |

To check that a vote is on the chain, search for its NIM in **Explorer chain**: a `VOTE` row means it was recorded.

## 6. A node goes offline and catches up (PB1-10, PB2-11)

1. Laptop B: stop node 5002 with `Ctrl+C`.
2. Laptop A: add a block while it is offline.

   ```powershell
   python menu_client.py vote <IP_A>:5001 2 C30119001
   python menu_client.py mine <IP_A>:5001
   ```

   ✅ Log on A: the block is sent to 5003 (`diterima`) but not to 5002. Log of node 5003: `block 7 DITERIMA dari peer`.

3. Laptop B: start node 5002 again with the same command as in step 2.
   ✅ Within a few seconds it logs `RESOLVE: rantai diganti dengan rantai terpanjang (8 block)`, then `block N DITERIMA dari ...` for each block. Log on A: `PEER KEMBALI SINKRON` with `Block disusul : 7`. To run the check by hand: `python menu_client.py resolve 127.0.0.1:5002`.

## 7. Change an old block (PB1-9, PB2-9)

Run on Laptop A, because a node accepts `tamper` only from its own machine:

```powershell
python menu_client.py tamper 127.0.0.1:5001 2
python menu_client.py validate 127.0.0.1:5001
```

✅ `Rantai TIDAK VALID. Block pertama yang rusak: index 2`, with the reason. **Verify chain** in the web shows *Rusak mulai block #2*, while `validate <IP_B>:5002` still reports `VALID`.

Repair it with the valid chain from Laptop B:

```powershell
python menu_client.py resolve 127.0.0.1:5001
```

✅ `Rantai diganti`, and **Verify chain** is valid again.

## 8. Count the votes

Click **Tutup pemungutan**, then **Buka kunci dan hitung**. ✅ <http://127.0.0.1:5000/papan> shows the votes per pair.

## Troubleshooting

| Symptom | Fix |
| --- | --- |
| `TcpTestSucceeded : False` | Check that the nodes run, the IPs are right, the firewall rules exist, and the hotspot allows devices to reach each other |
| `Tidak dapat terhubung ke node` | Use `127.0.0.1` only for a node on the same laptop; use the other laptop's IP otherwise |
| Vote refused: NIM has already voted | Use another sample NIM: `C30119002`, `F55119001`, or `F55119002` |
| Vote refused: not registered, or the vote is not open | Run the seed, then click **Buka pemungutan** |
| *Ditolak: contract belum dideploy di chain* | Run the seed, or click **Deploy contract** |
| Nodes refuse each other's blocks | Start every node with the same difficulty, the last argument of `menu_node.py` (default `4`) |
| Block numbers differ from this guide | They shift when you add or skip a step; only the order matters |

To start over, stop all nodes and the web app, delete `web_state.db` on Laptop A, and repeat from step 2.
