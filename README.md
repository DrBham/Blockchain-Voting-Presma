# Presma Voting Blockchain

A from-scratch Python blockchain for a student-president (Presma) election prototype at Universitas Tadulako: students register with their campus email, cast an encrypted and signed vote, and anyone can audit the chain and recount the result once the committee closes the vote.

![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![Flask 3](https://img.shields.io/badge/flask-3.x-000000?style=flat-square&logo=flask&logoColor=white)
![No blockchain libraries](https://img.shields.io/badge/blockchain%20libraries-none-16A34A?style=flat-square)
![License MIT](https://img.shields.io/badge/license-MIT-D97706?style=flat-square)

<img src="docs/images/beranda.png" alt="Home page of the web app: headline, links to start as a voter, the live results board, the chain explorer and the committee room, and the three latest blocks with their proof-of-work hashes" width="820">

> [!WARNING]
> This is a course prototype, not an official UNTAD system. Do not use it for a real election: it has no link to university student records, voter keys are held by the web server, and the chain lives in memory. See [Limitations](#limitations).

## 📌 Overview

A student election needs results that nobody can quietly change and a count that anyone can check. This project records every step of the election as a transaction signed with an RSA key: deploying the election contract, adding candidate pairs, registering voters, opening and closing the vote, and each ballot. Transactions are mined into blocks with proof of work and copied to every node. Editing an old block breaks its hash, and every node reports the first broken block.

Ballots are encrypted with an election key that only the committee holds. Totals per candidate stay hidden until the committee closes the vote and publishes that key on the chain; from then on anyone can recount from the raw chain.

Built for the **Teknologi Blockchain** course (S1 Teknik Informatika, Universitas Tadulako, 2026), covering two assignments:

| Assignment | Goal | Where it lives |
| --- | --- | --- |
| Project Based 1 | Distributed blockchain with signed transactions, pool, PoW, validation, and three or more nodes | `node.py`, `client.py` (menus in `menu_node.py`, `menu_client.py`) |
| Project Based 2 | Web CRUD app whose data is recorded on the chain, with a smart-contract mock-up enforcing the rules | `web/`, `contract.py` |

The user interface and console logs are in Indonesian. Words you will see:

| Term | Meaning |
| --- | --- |
| *Pemira*, *Presma* | Student general election, student president |
| *Paslon* | Candidate pair (shown only as "Paslon 1", "Paslon 2") |
| *Panitia* | Election committee (admin) |
| *Pemilih*, *NIM* | Voter, student ID number |
| *Daftar / Masuk / Keluar* | Register / sign in / sign out |
| *Bilik suara*, *Bukti* | Voting booth, vote receipt |
| *Papan pemilihan* | Public results board |
| *Tambah / Ubah / Hapus*, *Riwayat* | Add / edit / delete, history |
| *Diterima / Ditolak*, *Rantai* | Accepted / rejected, chain |

## ✨ Features

| Area | What it does |
| --- | --- |
| Blocks | `index`, `timestamp`, transactions, `previous_hash`, `nonce`, `hash` (SHA-256 over sorted JSON); fixed genesis block so every node starts identical |
| Signatures | RSA-2048 keys, RSA-PSS with SHA-256; a transaction edited after signing is rejected with the reason printed |
| Transaction types | `CONTRACT_DEPLOY`, `CONTRACT_CALL`, `REGISTER` (binds a NIM to one voter public key), `VOTE` (encrypted choice) |
| Secret ballot until counting | The choice is encrypted with RSA-OAEP (SHA-256) using the election public key from the deploy transaction; nodes check who voted, never what |
| Election contract | `PaslonContract` stores candidate pairs and the election status `persiapan → dibuka → ditutup → dihitung` (preparing, open, closed, counted); only the deployer can change it |
| Transaction pool | Transactions are checked against the chain **and** the pool, so two conflicting transactions cannot enter the same block |
| Proof of work | Nonce search against a configurable difficulty; the log shows attempts, nonce, hash, and mining time |
| Network | Nodes broadcast transactions and blocks, follow the longest valid chain, reject invalid blocks with HTTP 409, and find each other on the LAN over UDP port 9999; a node that was down lists every block it catches up on |
| Voter web flow | Register with NIM, confirm a 6-digit code sent to `NIM@untad.ac.id`, sign in, vote with a confirm step, and follow the receipt from pool to block |
| Committee web room | Deploy the contract, add / edit / deactivate candidate pairs with on-chain history, record voters to the chain, open, close and count the vote, verify the chain, rebuild state |
| Public pages | Live results board (per-pair numbers only after counting, withheld if the chain is invalid) and a chain explorer with search by NIM, block number, or hash, plus a tamper demo for the committee |
| Hardening | One vote per registered NIM with the registered key only, replay of old signatures blocked, CSRF tokens, 5 MB request limit, peer address validation, tamper endpoint local-only |

## 📖 How to use it

Everything is in this one section. Follow the steps in order and open only the box that matches your setup.

```mermaid
flowchart LR
    P[Step 1<br/>Prepare] --> A[Step 2A<br/>ONE laptop]
    P --> B[Step 2B<br/>TWO laptops]
    A --> O[Step 3<br/>Open the vote]
    B --> O
    O --> W[Step 4A<br/>WEB]
    O --> C[Step 4B<br/>CLI]
    W --> R[Step 5<br/>Mining race]
    C --> R
    R --> H[Step 6<br/>Count]
    classDef satu fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A
    classDef dua fill:#DCFCE7,stroke:#16A34A,color:#14532D
    classDef web fill:#FEF3C7,stroke:#D97706,color:#78350F
    classDef cli fill:#EDE9FE,stroke:#7C3AED,color:#4C1D95
    class A satu
    class B dua
    class W web
    class C cli
```

| You have | You want to use | Follow these steps |
| --- | --- | --- |
| 🟦 **One** laptop | 🟨 **Web** (browser) | [1](#step-1) → [2A](#step-2a) → [3](#step-3) → [4A](#step-4a) → [6](#step-6) |
| 🟦 **One** laptop | 🟪 **CLI** (terminal) | [1](#step-1) → [2A](#step-2a) → [3](#step-3) → [4B](#step-4b) → [5](#step-5) → [6](#step-6) |
| 🟩 **Two** laptops | 🟨 **Web** (browser) | [1](#step-1) → [2B](#step-2b) → [3](#step-3) → [4A](#step-4a) → [6](#step-6) |
| 🟩 **Two** laptops | 🟪 **CLI** (terminal) | [1](#step-1) → [2B](#step-2b) → [3](#step-3) → [4B](#step-4b) → [5](#step-5) → [6](#step-6) |

You can mix web and CLI in one run. Something went wrong? See [Troubleshooting](#troubleshooting). To repeat from zero, see [Start over](#reset).

| Word | Meaning |
| --- | --- |
| Node | A running copy of the blockchain. These steps use two: port `5001` and port `5002` |
| Pool | Waiting room for votes that are not in a block yet |
| Mining, proof of work | Searching for a number (nonce) that gives the block a hash starting with enough zeros; this puts the pool into a block |
| Difficulty | How many zeros the hash needs. These steps use `5`, about 15 seconds per block on average, so the race is visible |
| Wallet | The file `dompet_<NIM>.pem` with a voter's private key, locked with a password |
| Committee (*panitia*) | Whoever registers voters and opens the vote |

---

<a id="step-1"></a>

### Step 1: Prepare every laptop (once)

On every laptop, install Python 3.9 or newer, then run this in PowerShell:

```powershell
git clone https://github.com/DrBham/Blockchain-Voting-Presma.git
cd Blockchain-Voting-Presma
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

**Every new terminal** needs two things before any command below: be in the project folder, and have the virtual environment active.

```powershell
.\.venv\Scripts\Activate.ps1
```

✅ The prompt starts with `(.venv)`. If PowerShell blocks the script, run `Set-ExecutionPolicy -Scope Process Bypass` first.

If you ran the system before, [start over](#reset) first so old accounts do not mix with the new chain.

---

### Step 2: Start the system

Choose **2A or 2B**, not both.

<a id="step-2a"></a>

#### 🟦 Step 2A: ONE laptop

<details>
<summary><b>Open the steps for ONE laptop</b></summary>

Open four terminals, all in the project folder with `(.venv)` active.

| Terminal | Job | Keep it open? |
| --- | --- | --- |
| 1 | Node 5001 | Yes, it prints the mining log |
| 2 | Node 5002 | Yes, it prints the mining log |
| 3 | Web app | Yes, it prints the voter codes |
| 4 | Your commands | Yes |

1. Terminal 1:

   ```powershell
   python menu_node.py 5001 127.0.0.1:5002 5
   ```

2. Terminal 2:

   ```powershell
   python menu_node.py 5002 127.0.0.1:5001 5
   ```

   ✅ Both print the same `Genesis` line and `Difficulty: 5`.
3. Terminal 4, add the sample election (contract, Paslon 1 and 2, six sample NIMs):

   ```powershell
   python seed_demo.py 127.0.0.1:5001
   ```

   ✅ The last lines say `Tambang: block 1` and `Status persiapan | terdaftar 6 | panjang chain 2`.
4. Terminal 3, start the web app:

   ```powershell
   python -m flask --app web.app run --port 5000
   ```

   ✅ It prints `Running on http://127.0.0.1:5000`.

Continue with [Step 3](#step-3).

</details>

<a id="step-2b"></a>

#### 🟩 Step 2B: TWO laptops

<details>
<summary><b>Open the steps for TWO laptops</b></summary>

| Laptop | Terminal | Job |
| --- | --- | --- |
| **A** (committee) | 1 | Node 5001 |
| **A** | 2 | Web app; prints the voter codes |
| **A** | 3 | Your commands |
| **B** | 1 | Node 5002 |
| **B** | 2 | Commands on Laptop B |

1. Connect both laptops to the same network. A phone or laptop hotspot is the most reliable, because campus Wi-Fi often blocks traffic between devices.
2. Run `ipconfig` on both and write down the **IPv4 Address** of that network. Below, `<IP_A>` and `<IP_B>` stand for those two addresses, for example `192.168.137.1` and `192.168.137.92`.
3. Open the ports once, in PowerShell **as Administrator**.

   Laptop A:

   ```powershell
   New-NetFirewallRule -DisplayName "Presma A" -Direction Inbound -Protocol TCP -LocalPort 5000,5001 -Action Allow
   ```

   Laptop B:

   ```powershell
   New-NetFirewallRule -DisplayName "Presma B" -Direction Inbound -Protocol TCP -LocalPort 5002 -Action Allow
   ```

4. Laptop A, terminal 1:

   ```powershell
   python menu_node.py 5001 <IP_B>:5002 5
   ```

5. Laptop B, terminal 1:

   ```powershell
   python menu_node.py 5002 <IP_A>:5001 5
   ```

   ✅ Both print the same `Genesis` line and `Difficulty: 5`. The difficulty must be the same on both.
6. Check the connection from both sides, in a free terminal.

   Laptop A:

   ```powershell
   Test-NetConnection <IP_B> -Port 5002
   ```

   Laptop B:

   ```powershell
   Test-NetConnection <IP_A> -Port 5001
   ```

   ✅ Both end with `TcpTestSucceeded : True`. If not, fix this before going on.
7. Laptop A, terminal 3, add the sample election. Run this on Laptop A only, because it creates the committee key there:

   ```powershell
   python seed_demo.py 127.0.0.1:5001
   ```

   ✅ Laptop B's node logs `block 1 DITERIMA dari peer`.
8. Laptop A, terminal 2, start the web app so Laptop B can open it too. Choose your own committee password:

   ```powershell
   $env:PANITIA_PASSWORD = "<choose-a-password>"
   ```

   ```powershell
   python -m flask --app web.app run --host 0.0.0.0 --port 5000
   ```

Run one web app only, on Laptop A. Laptop B opens `http://<IP_A>:5000` in its browser.

Continue with [Step 3](#step-3).

</details>

---

<a id="step-3"></a>

### Step 3: Open the vote (always in the web)

1. On the laptop that runs the web app, open <http://127.0.0.1:5000/panitia> and sign in. The password is `panitia-demo`, or the one you chose in Step 2B.
2. Click **Buka pemungutan** and confirm. The page waits while the node mines, often 15 seconds and sometimes over a minute.
   ✅ The status tag says **Pemungutan dibuka**.

---

### Step 4: Register and vote

Choose **4A or 4B** for each voter.

<a id="step-4a"></a>

#### 🟨 Step 4A: in the WEB (browser)

<details>
<summary><b>Open the steps for the WEB</b></summary>

Use any browser. On Laptop B, replace `127.0.0.1` with `<IP_A>`.

1. Open <http://127.0.0.1:5000> and click **Mulai sebagai pemilih**. Enter your NIM, a password of at least 8 characters twice, and click **Daftar dan buat dompet**.
2. Find the 6-digit code in the **web app terminal**, in the line `Kode pemilih untuk <NIM>@untad.ac.id`. Type it into the page, and keep it: you need it again in step 4.
   ✅ *Akun aktif*.
3. The committee opens `/panitia` and clicks **Catat 1 ke chain**.
   ✅ The NIM shows **Tercatat**. Without this step the voter cannot vote.
4. Sign in with NIM, password and code, choose a ballot, then click **Kirim suara** and **Setuju, kirim suara**.
   ✅ **Suaramu tercatat** with the block number. The web app mines this block by itself.
5. Open **Explorer chain** and search for your NIM.
   ✅ Two blocks are listed: the `REGISTER` and your `VOTE`. The choice itself stays encrypted.

<img src="docs/images/bilik.png" alt="Voting booth with ballots for Paslon 1 and Paslon 2 and the confirm dialog asking to send the vote for Paslon 1" width="820">

<img src="docs/images/bukti.png" alt="Vote receipt: recorded in block 4, nonce and hash meeting the difficulty, and the steps pool, mined and recorded on chain" width="820">

A wrong code counts down (*Sisa 4 percobaan*); after 5 wrong tries the code is void and **Kirim ulang kode** sends a new one, at most once every 60 seconds. A NIM that registered but did not confirm stays locked for 15 minutes before it can register again.

To receive codes in a local inbox, run `docker compose up -d mailpit` before Step 2 and open <http://localhost:8025>.

</details>

<a id="step-4b"></a>

#### 🟪 Step 4B: in the CLI (terminal)

<details>
<summary><b>Open the steps for the CLI</b></summary>

Use a free terminal on the committee laptop (terminal 4 on one laptop, terminal 3 on Laptop A). Registration needs the committee key, so menu 3 does not work on Laptop B; a voter there uses [the web app](#step-4a).

```powershell
python menu_client.py
```

The menu comes back after every action. Type the numbers in this order:

| Type | What it asks | What to enter | ✅ Expected result |
| --- | --- | --- | --- |
| `1` | Which node | After 6 seconds, the number of the line ending in `:5001`. If it is not listed, choose `0` and type `127.0.0.1:5001` | `Node target` shows the address |
| `2` | NIM and password | Your NIM, for example `F55125001`, and a password. A new wallet needs at least 8 characters. Nothing appears while you type the password | `Identitas voter F55125001 (dibuat)` |
| `3` | Nothing | | `Transaksi DITERIMA node` and `Akun web F55125001 dibuat` |
| `4` | Candidate number | `1` or `2` | `Transaksi DITERIMA node`; the vote is now in the pool |
| `7` | Nothing | Skip this if you want to do the race in Step 5 | `block berhasil ditambang dan ditambahkan` |

Choose the node **before** registering or voting, and register (`3`) **before** voting (`4`).

**One NIM, one account.** On the committee laptop the CLI and the web app share the same key and password:

- A NIM registered with menu 3 can sign in on the web. Its 6-digit code is in the CLI terminal, in the line `Kode pemilih untuk ...`.
- A NIM registered on the web can vote in the CLI: choose `2` and type its **web** password. Skip menu 3 if the committee already clicked **Catat ke chain**.

**Voting from the CLI on another laptop.** Laptop B does not have the web accounts, so its CLI would create a different key. Sign in at `http://<IP_A>:5000`, click **Unduh dompet** on the booth page, and move `dompet_<NIM>.pem` into the project folder on Laptop B, replacing an older file with the same name. Then choose `2` and type the web password.

The sample NIMs `A12119001`, `A12119002`, `C30119001`, `C30119002`, `F55119001` and `F55119002` are already registered, with password `demo123`. Skip menu 3 for them.

<details>
<summary>What every menu number does, and the same action as one command</summary>

`<node>` is `host:port`, for example `127.0.0.1:5001`.

| Menu | Action | Single command after `python menu_client.py` |
| --- | --- | --- |
| 1 | Choose a node, or search again | not needed: each command names its node |
| 2 | Create or open a wallet | `identitas <NIM>` |
| 3 | Register the voter on the chain | `daftar <node> <NIM>` |
| 4 | Vote | `vote <node> <candidate_number> <NIM>` |
| 5 | Change a vote after signing; the node must reject it | `vote_ubah <node> <signed_number> <changed_number> <NIM>` |
| 6 | Show waiting transactions | `pool <node>` |
| 7 | Mine the pool into a block | `mine <node>` |
| 8 | Show every block | `chain <node>` |
| 9 | Check the whole chain | `validate <node>` |
| 10 | Show the vote count | `tally <node>` |
| 11 | Demo: damage an old block (only on the node's own laptop) | `tamper <node> <index>` |
| 12 | Connect two nodes | `add_peer <node> <peer>` |
| 13 | Copy the longest valid chain; also repairs a damaged one | `resolve <node>` |
| 14 | Send a fake block; the node must reject it | `palsu <node>` |
| 0 | Quit | |

</details>

</details>

---

<a id="step-5"></a>

### Step 5: Race two nodes to mine a block

Both nodes try to mine the same votes; the first valid block wins. Each node does the work on the laptop it runs on, so on one laptop the two nodes share one processor.

1. Send one vote from the CLI (menu `4`) and do **not** mine it. CLI votes wait in the pool. Web votes cannot be raced, because the web app mines them at once.
2. Check that the vote is waiting:

   ```powershell
   python menu_client.py pool 127.0.0.1:5001
   ```

   ✅ `Transaksi pending di 127.0.0.1:5001: 1`, or `2` if you just registered this NIM with menu 3. The other node receives the same transactions by itself. Do not click anything in the committee room now, because that would mine the vote.
3. Type one command in each of two free terminals, count down, and press Enter together. On one laptop, quit the menu with `0` and open a fifth terminal. On two laptops, run the first on Laptop A and the second on Laptop B.

   ```powershell
   python menu_client.py mine 127.0.0.1:5001
   ```

   ```powershell
   python menu_client.py mine 127.0.0.1:5002
   ```

4. Read the result in the two **node** terminals:

   | Node | Log |
   | --- | --- |
   | Winner | `Nonce ditemukan`, `Hash hasil`, `Lama menambang  : ... detik`, then `BLOCK DITERIMA RANTAI` |
   | Loser | `MINING DIBATALKAN: block N dari peer diterima lebih dulu` |

5. Check that both chains are the same. Run each command on the laptop where that node runs:

   ```powershell
   python menu_client.py validate 127.0.0.1:5001
   ```

   ```powershell
   python menu_client.py validate 127.0.0.1:5002
   ```

   ✅ Both say `Rantai VALID` with the same number of blocks.

For another round, vote with another registered NIM and repeat. The winner changes, because finding a nonce is luck as well as speed. If one side answers `pool kosong`, the other node finished before you pressed Enter.

---

<a id="step-6"></a>

### Step 6: Count the votes

1. In the committee room click **Tutup pemungutan** and confirm. Votes still in the pool are mined first.
2. Click **Buka kunci dan hitung** and confirm.
3. Click **Lihat hasil**, or run `python menu_client.py tally 127.0.0.1:5001`.
   ✅ Votes per candidate pair. Before this step the numbers stay secret.

---

<a id="reset"></a>

### Start over

The chain lives only in the memory of the nodes, so it is gone when **all** nodes stop.

1. Press `Ctrl+C` in every node terminal and in the web app terminal, on both laptops.
2. On the committee laptop, delete the web accounts:

   ```powershell
   Remove-Item web_state.db
   ```

   If Windows says the file is in use, the web app is still running.

3. Repeat from Step 2. Keep the `.pem` files: the same wallets and passwords work on the new chain, but each NIM must be registered again.

If you forgot the password of a wallet, delete only that file, for example `Remove-Item dompet_F55125001.pem`, **after** step 1. Deleting it while the chain still runs means that NIM can no longer vote from the CLI.

<a id="troubleshooting"></a>

### Troubleshooting

| Message or symptom | Cause and fix |
| --- | --- |
| `No module named flask` or *Flask tidak ada* | The terminal has no `(.venv)`. Run `.\.venv\Scripts\Activate.ps1` |
| `can't open file ... seed_demo.py` | The terminal is in another folder, or the file was deleted. Go to the project folder; restore it with `git restore seed_demo.py` |
| `NIM '...' belum terdaftar sebagai pemilih` | A wallet is not a registration. Use menu 3, or **Catat ke chain** in the web |
| `kunci pengirim bukan kunci yang terdaftar` | The wallet on this laptop has another key than the registered one. Open the NIM on the committee laptop, with its web password, or click **Unduh dompet** in the booth and replace the file on this laptop |
| `... punya akun web, pakai password akun web itu` | This NIM was registered on the web. Type the web password |
| `password dompet baru minimal 8 karakter` | This NIM has no wallet yet and the password is too short. Choose `2` again with at least 8 characters |
| `password dompet salah` | The wallet exists with another password. Type the old one, or see [Start over](#reset) |
| `kunci panitia tidak ada di laptop ini` | Menu 3 works only where `seed_demo.py` ran. Use Laptop A, or register in the web |
| `pemungutan belum dibuka atau sudah ditutup` | The committee must click **Buka pemungutan** |
| `sudah menggunakan hak pilihnya!` | One NIM has one vote. Use another NIM |
| `pool kosong` | There is nothing to mine. Send a vote first |
| *token CSRF tidak valid* | The page is older than the running web app, or two web apps share one address. Run one web app and reload the page |
| `TcpTestSucceeded : False` | Check that both nodes run, the addresses are right, and the firewall rules exist |
| Nodes reject each other's blocks | Stop all nodes and start them with the same difficulty |
| *Node tidak terjangkau* in the web app | Start a node and check `NODE_URL` points to it |
| *Akun belum dicatat panitia ke chain* in the booth | The committee must click **Catat ... ke chain** first |
| *Ditolak: contract belum dideploy di chain* | Click **Deploy contract** in the committee room, or run `seed_demo.py` |
| The receipt stays on *Menunggu ditambang* | The node is still mining. If the node log shows no `PROOF OF WORK`, run `python menu_client.py mine 127.0.0.1:5001` |
| `kunci pemilu di chain bukan pasangan kunci_pemilu.pem lokal` from the seed | The nodes still hold a chain from another key file; restart the nodes and seed again |

## 🎮 More demos

These start from a running system ([Step 2](#step-2a)). For all graded checkpoints in one run on two laptops, follow [README_CHECKPOINT_2_LAPTOP.md](README_CHECKPOINT_2_LAPTOP.md).

<details>
<summary>Demo 1: What stays secret until the count</summary>

1. Before closing, run `python menu_client.py tally 127.0.0.1:5001`.
   ✅ `Perolehan per paslon masih rahasia: suara terenkripsi sampai kunci pemilu dibuka (status dihitung).` The board at **/papan** shows only the number of votes received.
2. In the committee room click **Tutup pemungutan** and confirm.
   ✅ Pending votes are mined first, then the status becomes **Pemungutan ditutup** and new votes are refused.
3. Click **Buka kunci dan hitung** and confirm.
   ✅ *Kunci pemilu dibuka, hasil bisa dilihat di papan pemilihan*. The web app sends a `buka_kunci` call carrying `kunci_pemilu.pem`; the contract accepts it only if it matches the public key from the deploy.
4. Click **Lihat hasil**.
   ✅ **Papan pemilihan** shows votes per pair, the share of valid votes, and *Tidak sah* (ciphertexts that do not decrypt to an active pair).

<img src="docs/images/papan.png" alt="Results board after counting: Paslon 1 with 2 votes (67 percent), Paslon 2 with 1 vote (33 percent), 3 votes received, 0 invalid" width="820">

</details>

<details>
<summary>Demo 2: Tamper with a block, then repair it</summary>

The explorer's tamper button works only when the web app talks to a node on the same machine (Step 2A or 2B). With Docker nodes, use the command line instead ([Docker checkpoints, step 9](#cli-walkthrough)).

1. Signed in as committee, open **Explorer chain**, expand a block that holds a vote, and click **Uji: ubah isi block ini**.
   ✅ The header shows **Rusak mulai block #N**; that block is marked **Data berubah** and every later block **Ikut tidak sah**, because their previous hashes point to the old content.
2. Open **/papan** after counting.
   ✅ *Rantai di node ini tidak valid mulai block #N. Hasil ditahan sampai rantai dipulihkan dari node lain*.
3. Run `python menu_client.py validate 127.0.0.1:5002`.
   ✅ `Rantai VALID` on the other node: only node 5001 was changed.
4. Run `python menu_client.py resolve 127.0.0.1:5001`.
   ✅ `Rantai diganti`; the explorer shows the chain valid again. The background sync never replaces a broken chain by itself, so the broken state stays visible until you run `resolve`.

<img src="docs/images/explorer-tamper.png" alt="Chain explorer after tampering: chain broken from block 4, block 4 marked data changed, blocks 5 to 8 marked invalid because their previous hash no longer matches" width="820">

</details>

<details>
<summary>Demo 3: Manage candidate pairs (before opening the vote)</summary>

The contract accepts candidate changes only while the status is **Belum dibuka** (preparing). Use a freshly seeded chain (see [Start over](#reset)).

1. In the committee dashboard, fill **Nomor urut** `3` and **Nama tampilan** `Paslon 3`, then click **Tambah paslon**.
   ✅ *Paslon 3 ditambahkan di block #2*.
2. Add another pair with **Nomor urut** `1`.
   ✅ *Ditolak: nomor paslon 1 sudah dipakai paslon aktif. Tidak ada block baru*.
3. Click **Ubah** on Paslon 3, change **Visi**, and click **Simpan**; then click **Riwayat**.
   ✅ The history page lists each change with its block, time, and *Sebelum* / *Sesudah* values.
4. Click **Hapus** on Paslon 3 and confirm.
   ✅ *Paslon dinonaktifkan di block #4, riwayatnya tetap di chain*; the pair moves to the **Nonaktif** list.
5. Click **Verify chain**, then **Rebuild state dari chain**.
   ✅ *5 block valid*, then *State dibangun ulang dari chain: 3 Paslon*.

<img src="docs/images/dasbor.png" alt="Committee dashboard: chain length 9, 7 registered voters, 3 votes, 2 of 2 nodes active, registration queue, candidate pairs with the block that recorded them, chain validity and node list" width="820">

</details>

<a id="empty-chain"></a>

<details>
<summary>Demo 4: Start from an empty chain and deploy the contract yourself</summary>

Shows that the contract rules apply only after a deploy. Use fresh nodes (see [Start over](#reset)) and do **not** run `seed_demo.py`.

1. Sign in at <http://127.0.0.1:5000/panitia>.
   ✅ The header says **Contract belum dideploy ke chain**.
2. Before deploying, fill **Nomor urut** `1` and **Nama tampilan** `Paslon 1`, then click **Tambah paslon**.
   ✅ *Ditolak: contract belum dideploy di chain. Tidak ada block baru*, and **Panjang chain** stays `1`.
3. Click **Deploy contract**.
   ✅ *Contract dideploy ke chain di alamat ...*; the node logs `CONTRACT DEPLOYED` for block 1.
4. Add Paslon 1 again.
   ✅ *Paslon 1 ditambahkan di block #2*.

</details>

## 🧭 Reference

### Web pages

| Page | Path | Who | What it shows |
| --- | --- | --- | --- |
| Home | `/` | Everyone | Entry points and the three latest blocks |
| Register, confirm, sign in | `/daftar`, `/verifikasi`, `/masuk` | Voters | Account with an RSA wallet encrypted by the voter's password; 6-digit voter code |
| Booth, receipt | `/bilik`, `/bukti` | Signed-in voter | Ballot with a confirm step; wallet download for the CLI (`/dompet`); receipt that follows the transaction from pool to block |
| Results board | `/papan` | Everyone | Votes received and votes per hour; per-pair totals after counting; refreshes every 3 seconds |
| Chain explorer | `/explorer` | Everyone (tamper: committee) | Latest 50 blocks, search by NIM, block number, or hash prefix, validity of the chain |
| Committee room | `/panitia` | Committee | Election stage, registration queue, candidate pairs, chain validity, node health |
| Pair history | `/panitia/paslon/<id>/riwayat` | Committee | Every change to one pair, replayed from the chain |

Rules the contract enforces (a rejected request creates no block):

- Candidate number is a whole number of at least 1 and unique among active pairs; name is required (max 120 characters), vision is optional (max 500).
- Pairs change only while the status is preparing; opening the vote needs at least two active pairs numbered 1, 2, ... without gaps.
- Registration is allowed while preparing or open; one key per NIM and one NIM per key.
- A vote is accepted only while the vote is open, from a registered NIM, signed by that NIM's registered key, once.

### Running nodes

```text
python menu_node.py                                 # interactive: pick network interface, free port, auto-discovery
python menu_node.py <port> [peer1,peer2,...] [difficulty]
```

Difficulty is the number of leading zeros in the block hash (default `4`). All nodes must use the same difficulty, or they reject each other's blocks. Each extra zero makes mining about 16 times slower: on the test laptop (about 70,000 hashes per second), `4` took about 1 second, so `5` averages around 15 seconds and `6` a few minutes. The time of a single block varies a lot, because finding a nonce is random.

The difficulty goes last, after the peers. For example, with difficulty 5:

```powershell
python menu_node.py 5001 127.0.0.1:5002 5
python menu_node.py 5002 127.0.0.1:5001 5
```

Changing it means a new chain: stop **all** nodes first, then follow [Start over](#reset). Stay at `5` or below when using the web app, which waits at most 5 minutes for a block.

Node output when a voter sends a vote from the web (trimmed, difficulty 3):

```text
[5111] === TRANSAKSI MASUK ===
[5111] Pengirim : F55126002 (alamat 77838d2c7288...)
[5111] Isi      : pilihan terenkripsi (sandi 2a634e60a2b438ed...)
[5111] Signature VALID, transaksi sesuai aturan
[5111] === PROOF OF WORK (target: hash diawali 000) ===
[5111] Nonce ditemukan : 165
[5111] Hash hasil      : 000491e831d83b08185cfc227ae362bd103ace069aa4d4365b867fd3d1c8fa1d
[5111] === BLOCK DITERIMA RANTAI ===
[5111] Pool sekarang    : 0 transaksi (kosong)
[5111]  -> block 4 dikirim ke 127.0.0.1:5112 (diterima)
```

<details>
<summary>Node HTTP API</summary>

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/chain`, `/pool`, `/peers` | Current chain, pending transactions, peers |
| GET | `/status` | Election status, registered voters, votes received, chain length, last block, election public key, contract address |
| GET | `/pemilih/<nim>` | Whether a NIM is registered and has voted (pool included) |
| GET | `/tx/<signature>` | Whether a transaction is in the pool or in which block |
| GET | `/validate` | Validate the whole chain |
| GET | `/tally` | Votes received; per pair, invalid, and per block after counting |
| GET | `/resolve` | Apply the longest valid chain rule |
| GET | `/contract`, `/paslon` | Active contract address and owner, candidate pairs replayed from the chain |
| POST | `/transaksi` | Submit a signed transaction |
| POST | `/mine` | Mine the pool |
| POST | `/block` | Receive a block from a peer |
| POST | `/peers` | Add a peer (`host:port`) |
| POST | `/tamper` | Demo only, accepted only from the node's own machine |

</details>

<details>
<summary>Configuration (environment variables)</summary>

The web app reads these environment variables. `seed_demo.py` reads the two key paths too, so set them the same way for both.

| Variable | Default | Purpose |
| --- | --- | --- |
| `NODE_URL` | `http://localhost:5001` | Node the web app talks to |
| `AUTO_MINE` | `true` | Mine right after each web transaction |
| `PANITIA_PASSWORD` | `panitia-demo` | Committee room password; change it whenever others can reach the app |
| `SECRET_KEY` | random at each start | Signs the session cookie; a restart signs everyone out |
| `MAIL_HOST`, `MAIL_PORT` | `localhost`, `1025` | SMTP server for voter codes (Mailpit) |
| `MAIL_FROM` | `pemira@untad.ac.id` | Sender of the code email |
| `KUNCI_PEMILU_PATH` | `<repo>/kunci_pemilu.pem` | Election private key, created at deploy and published only when counting |
| `ADMIN_WALLET_PATH` | `<repo>/dompet_admin.pem` | Committee key that signs deploy, contract calls, and `REGISTER` |
| `DATABASE_URI` | `sqlite:///<repo>/web_state.db` | Voter accounts and the candidate index |
| `CONTRACT_NAME` | `PaslonContract` | Name stored in the deploy transaction |

`flask run` listens on `127.0.0.1` only. Add `--host 0.0.0.0` only when other laptops must open the web app, and set `PANITIA_PASSWORD` first.

</details>

## ⚙️ How it works

An election moves through four contract states. Each arrow is a signed transaction mined into a block:

```mermaid
flowchart LR
    A[Deploy contract<br/>election public key] --> B[persiapan<br/>add pairs, REGISTER voters]
    B -->|buka_pemungutan| C[dibuka<br/>encrypted VOTEs]
    C -->|tutup_pemungutan| D[ditutup<br/>no new votes]
    D -->|buka_kunci + private key| E[dihitung<br/>anyone can recount]
    classDef input fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A
    classDef process fill:#FEF3C7,stroke:#D97706,color:#78350F
    classDef output fill:#DCFCE7,stroke:#16A34A,color:#14532D
    class A,B input
    class C,D process
    class E output
```

Every node checks each transaction with the same rules, whether it arrives in the pool, inside a peer's block, or during a full chain check:

| Transaction type | Accepted when |
| --- | --- |
| `CONTRACT_DEPLOY` | No contract yet, 40-character hex address, election public key is RSA-2048 |
| `CONTRACT_CALL` | Sent by the deployer to the active contract, and the contract function accepts the arguments in the current status |
| `REGISTER` | Sent by the deployer while preparing or open; valid NIM not yet registered; RSA public key not used by another NIM |
| `VOTE` | Vote open; NIM registered and signed with its registered key; no plaintext choice; ciphertext is 512 hex characters; first vote of that NIM |

Every type also rejects a signature already on the chain, which stops replay of old transactions. A block is accepted only if its index follows the last block, `previous_hash` matches, the stored hash matches the content, the hash meets the difficulty, and every transaction passes the rules above.

A node mines one block at a time. Transactions that arrive while it is mining wait in the pool and go together into the next block, so many votes sent at once need only a few blocks.

On the web side, voter keys are created by the server, encrypted with the voter's password, and stored in SQLite. Signing in unlocks the key into server memory for at most 15 minutes; the cookie carries only a random token. The candidate table in SQLite is an index that **Rebuild state dari chain** can recreate from the chain at any time.

## 🎯 Demo checkpoints

The assignments list checkpoints to show live. Project Based 2 runs from the web app. First start two nodes and run `seed_demo.py` (or click **Deploy contract** on an empty chain), start the web app, and sign in at `/panitia` with `PANITIA_PASSWORD` (default `panitia-demo`). Checkpoints 2 to 7 need the status **Belum dibuka**.

| # | Checkpoint | How to show it |
| --- | --- | --- |
| 1 | Two nodes, same genesis, web connected | Both node terminals print the same `Genesis` line; the dashboard **Node** card lists both as **Aktif** |
| 2 | Create from web | **Tambah paslon**; node log shows the transaction, pool, PoW, and `BLOCK DITERIMA RANTAI` |
| 3 | Read | **Pasangan calon** lists each pair with the block that recorded it |
| 4 | Update | **Ubah**, then **Riwayat** shows old and new values per block |
| 5 | Delete | **Hapus**; the pair moves to **Nonaktif** and its history stays on the chain |
| 6 | Contract deployed and executed | Seed or **Deploy contract**; node log prints `CONTRACT DEPLOYED` and `STATE CONTRACT BERUBAH`. [Demo 4](#empty-chain) also shows the refusal before the deploy |
| 7 | Business rule enforced | Add a pair with a number already in use; the web shows the reason and no block is mined |
| 8 | Verify chain | **Verify chain** shows the number of valid blocks |
| 9 | Tamper an old block | **Explorer chain** → **Uji: ubah isi block ini** (or `python menu_client.py tamper 127.0.0.1:5001 2`); the explorer and **Verify chain** name the first broken block |
| 10 | Rebuild state | **Rebuild state dari chain** restores the same list |
| 11 | Node sync and repair | `python menu_client.py resolve 127.0.0.1:5001` replaces the broken chain with the valid one from node 5002; a node that was offline catches up by itself at startup and lists the blocks it received, and the other node logs `PEER KEMBALI SINKRON` |
| 12 | Reject invalid block | `python menu_client.py palsu 127.0.0.1:5001` returns HTTP 409 |

Project Based 1 checkpoints run from the command line: see [Docker checkpoints](#cli-walkthrough) or the [two-laptop checkpoint guide](README_CHECKPOINT_2_LAPTOP.md).

<a id="cli-walkthrough"></a>

## 🐳 Project Based 1 checkpoints with Docker

The Project Based 1 checkpoints on one computer with three Docker nodes: create an identity, vote, mine, check the chain, then break things on purpose and watch the network catch it. On two laptops, follow [README_CHECKPOINT_2_LAPTOP.md](README_CHECKPOINT_2_LAPTOP.md) instead.

> [!IMPORTANT]
> A vote needs a deployed contract, a NIM registered on the chain, and an open vote. Run `seed_demo.py` once, then click **Buka pemungutan** in the committee room, before voting. Each command that opens a seeded wallet asks for its password: type `demo123`.

Needs Docker Desktop (running) and the [Step 1](#step-1) install for the client and web app. Containers listen on port 5000 inside and are published on the host as `127.0.0.1:5001`, `5002`, and `5003`. The same command also starts Mailpit (SMTP `1025`, inbox <http://localhost:8025>).

<details>
<summary>Show the 10 steps</summary>

**1. Start the network**

```powershell
docker compose up --build -d
docker compose logs -f node1 node2 node3
```

Keep the log terminal open: every checkpoint below prints there. Open a second terminal in the repo folder with the virtual environment activated.

**2. Seed the election and open the vote**

```powershell
python seed_demo.py 127.0.0.1:5001
$env:NODE_URL = "http://127.0.0.1:5001"
python -m flask --app web.app run --port 5000
```

The seed mines block 1. Open <http://127.0.0.1:5000/panitia>, sign in with `panitia-demo`, and click **Buka pemungutan** (block 2). Leave the web app running and open a third terminal (virtual environment activated) for the client.

**3. Checkpoint 1: create a voter identity**

```powershell
python menu_client.py identitas F55125001
```

```text
Password dompet F55125001:
Identitas voter F55125001 (dibuat)
  Alamat     : 6ab8f27040d6184ca00b3a148b175bcc5f6cb99f
  Public key : MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKC...
  Private key: disimpan lokal di 'dompet_F55125001.pem' (tidak dikirim ke node)
```

The wallet file is encrypted with the password you type. This new NIM is not registered on the chain, so the next steps vote with the seeded NIMs.

**4. Checkpoints 2 to 4: signed votes, rejected votes, and the pool**

```powershell
python menu_client.py vote 127.0.0.1:5001 1 A12119001
python menu_client.py vote_ubah 127.0.0.1:5001 1 2 A12119002
python menu_client.py vote 127.0.0.1:5002 2 A12119001
python menu_client.py vote 127.0.0.1:5001 1 F55125001
python menu_client.py pool 127.0.0.1:5003
```

Expected output, trimmed to the result lines:

```text
Transaksi DITERIMA node: transaksi diterima ke pool (pending di pool: 1)
Transaksi DITOLAK node (HTTP 400): signature tidak cocok (isi transaksi diubah setelah ditandatangani atau kunci salah)
Transaksi DITOLAK node (HTTP 400): NIM 'A12119001' sudah menggunakan hak pilihnya!
Transaksi DITOLAK node (HTTP 400): NIM 'F55125001' belum terdaftar sebagai pemilih
Transaksi pending di 127.0.0.1:5003: 1
  - A12119001: pilihan terenkripsi (sandi 430fd4f5eef032e1...) | sig 5faa4fddc3b4b767...
```

`vote_ubah` swaps the ciphertext after signing, so the signature no longer matches. The second vote from `A12119001` is refused even though it went to a different node, and the unregistered NIM is refused. The pool on node 3 already holds the vote because node 1 broadcast it.

**5. Checkpoints 5 to 7: build a block, run proof of work, add it to the chain**

```powershell
python menu_client.py mine 127.0.0.1:5001
```

```text
block berhasil ditambang dan ditambahkan: Block 3 (nonce <nonce>, hash 0000<rest of hash>...)
```

The nonce and hash differ on every run. The log terminal shows `BLOCK CANDIDATE` with the transactions and previous hash, then the nonce attempts, hash, and mining time, then `BLOCK DITERIMA RANTAI` with the pool back to 0.

**6. Checkpoint 8: every node has the same valid chain**

```powershell
python menu_client.py chain 127.0.0.1:5003
python menu_client.py validate 127.0.0.1:5002
python menu_client.py tally 127.0.0.1:5003
```

```text
Rantai VALID untuk seluruh 4 block
Status pemilu    : dibuka
Total Suara Masuk: 1
Perolehan per paslon masih rahasia: suara terenkripsi sampai kunci pemilu dibuka (status dihitung).
```

**7. Checkpoint 10: a node that was down catches up**

```powershell
docker compose stop node3
python menu_client.py vote 127.0.0.1:5001 2 C30119001
python menu_client.py mine 127.0.0.1:5001
docker compose start node3
python menu_client.py chain 127.0.0.1:5003
```

Node 3 restarts from the genesis block, asks its peers at startup, and logs `RESOLVE: rantai diganti dengan rantai terpanjang (5 block)`, followed by `block N DITERIMA dari ...` for each block it received. Within a few seconds node 1 logs `PEER KEMBALI SINKRON` with the block number that node 3 had missed. `python menu_client.py resolve 127.0.0.1:5003` triggers the same check by hand and answers `Rantai tidak berubah` once the node has caught up.

**8. Checkpoint 11: a block without valid proof of work is rejected**

```powershell
python menu_client.py palsu 127.0.0.1:5001
```

```text
Block palsu DITOLAK oleh node. Status HTTP: 409
Alasan: proof of work tidak valid (hash tidak diawali 0000)
```

**9. Checkpoint 9: tamper with an old block, then repair it**

`tamper` only accepts requests from the node's own machine, so run it inside the container. The explorer button cannot reach Docker nodes for the same reason.

```powershell
docker compose exec node2 python menu_client.py tamper 127.0.0.1:5000 3
python menu_client.py validate 127.0.0.1:5002
python menu_client.py resolve 127.0.0.1:5002
python menu_client.py validate 127.0.0.1:5002
```

```text
data di block 3 diubah menjadi 'pilihan terenkripsi (sandi <first character flipped>...)'
Rantai TIDAK VALID. Block pertama yang rusak: index 3
Alasan: hash tidak cocok dengan isi block (data berubah)
Rantai diganti. Panjang sekarang: 5 block
Rantai VALID untuk seluruh 5 block
```

The broken chain stays broken until `resolve`: the background sync only follows longer chains and never repairs a tampered one by itself.

**10. Count the result and stop everything**

In the committee room click **Tutup pemungutan**, then **Buka kunci dan hitung**; `python menu_client.py tally 127.0.0.1:5003` now prints votes per pair. Press `Ctrl+C` in the web app and log terminals, then:

```powershell
docker compose down
```

The chain lives in memory, so the next `docker compose up` starts from genesis again. Delete `web_state.db` before seeding a new chain.

</details>

## 🗂️ Project structure

```text
├── node.py              # Transactions, blocks, validation rules, node HTTP server, discovery
├── client.py            # Password-encrypted voter wallet, signing, sending to a node
├── contract.py          # PaslonContract, election status, ballot encryption, chain replay
├── menu_node.py         # Runs a node: interface prompt, numbered menu (start here)
├── menu_client.py       # Voter CLI: numbered menu or single commands (start here)
├── seed_demo.py         # Deploy, Paslon 1 and 2, six registered sample NIMs
├── web/
│   ├── app.py           # Flask app factory, CSRF check, committee login guard
│   ├── pemilih.py       # Voter pages: register, code check, sign in, booth, receipt
│   ├── panitia.py       # Committee room: contract calls, REGISTER, open/close/count
│   ├── publik.py        # Home, results board, explorer, tamper demo
│   ├── node_api.py      # All HTTP calls from the web app to the node
│   ├── models.py        # SQLite: voter accounts and candidate index
│   ├── surel.py         # Sends the voter code over SMTP
│   ├── akun_cli.py      # Shares one key per NIM between the CLI wallet and the web account
│   ├── static/, templates/
├── tests/               # unittest suite
├── README_CHECKPOINT_2_LAPTOP.md  # Two-laptop demo guide, both assignments
├── Dockerfile, docker-compose.yml
└── requirements.txt
```

## 🧪 Testing

```powershell
python -m unittest discover -s tests
```

```text
Ran 86 tests in 25.903s

OK
```

The suite covers contract rules and status changes, ballot encryption and counting, transaction rules (registration, owner-only calls, replay, double vote, wrong key), chain replay into state and history, peer discovery, mining cancellation and queueing, catch-up logs, explorer search, and the voter and committee web flows.

<a id="limitations"></a>

## ⚠️ Limitations

- **No link to university records.** Proof of being a student is receiving a code at `NIM@untad.ac.id`. There is no voter roll (DPT) feed, so any NIM with a valid pattern and faculty letter can register.
- **Server-held voter keys.** The web app creates each voter's key and stores it encrypted with the voter's password. Whoever runs the server and learns a password can sign for that voter.
- **One election key, held by the committee.** The committee could decrypt ballots early with `kunci_pemilu.pem`, and losing the file makes counting impossible.
- **Secrecy ends at counting.** Counting publishes the election private key on the chain, and every `VOTE` carries its NIM, so afterwards anyone can decrypt how a given NIM voted from `/chain`. Proof of vote, and with it vote buying, stays possible.
- The chain is kept in memory. Restarting a node starts from genesis; it recovers only if a peer still has the chain.
- If a peer's block arrives first, the node cancels its own mining. Transactions left in its pool then wait for the next mine request.
- Difficulty is a fixed number of leading hex zeros, not adjusted to block time, and the longest-chain rule compares block count only.

## 👥 Team

Kelompok 4, S1 Teknik Informatika, Fakultas Teknik, Universitas Tadulako. Lecturer: Rizka Ardiansyah, S.Kom., M.Kom.

| Name | Role in the Project Based 1 report |
| --- | --- |
| Dimas Reginald Bhamakerti | Blockchain system and block structure design |
| Dimas Setiawan | Transactions and digital signatures |
| I Made Aditya Pramana | Blockchain testing and report writing |
| Moh Magribi Ramadhan | Proof of work and chain validation testing |
| Moh Fiqhi | Project documentation and test results |

## 📄 License

[MIT](LICENSE). Built as coursework for Teknologi Blockchain at Universitas Tadulako; anyone may study, reuse, and extend it.
