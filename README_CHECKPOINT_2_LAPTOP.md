# Two-Laptop Demo Guide

Run the election blockchain across two computers on one network, to show that blocks travel between machines, an offline node catches up, and a changed block is detected. For the project overview, the web scenarios, and the one-computer trial, see the [main README](README.md).

| Laptop | Runs | Address |
| --- | --- | --- |
| **A** (committee) | Node, sample data, web app, client commands | `<IP_A>:5001`, web on port 5000 |
| **B** | Second node | `<IP_B>:5002` |

Replace `<IP_A>` and `<IP_B>` with the IPv4 addresses shown by `ipconfig`.

```mermaid
flowchart LR
    V[Browser] --> W[Laptop A<br/>web app]
    W --> A[Laptop A<br/>node 5001]
    A <-->|transactions and blocks| B[Laptop B<br/>node 5002]
    classDef a fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A
    classDef b fill:#DCFCE7,stroke:#16A34A,color:#14532D
    class V,W,A a
    class B b
```

## 1. Prepare both laptops

1. Do step 1 of the [Quick start](README.md#-quick-start) on both laptops and use the same version of the code.
2. Connect both to the same network. A phone hotspot is the most reliable, because campus Wi-Fi often blocks traffic between devices.
3. Run `ipconfig` on both and note the IPv4 addresses.
4. Open the ports in PowerShell **as Administrator**:

   ```powershell
   # Laptop A
   New-NetFirewallRule -DisplayName "Presma node 5001" -Direction Inbound -Protocol TCP -LocalPort 5001 -Action Allow
   New-NetFirewallRule -DisplayName "Presma web 5000" -Direction Inbound -Protocol TCP -LocalPort 5000 -Action Allow

   # Laptop B
   New-NetFirewallRule -DisplayName "Presma node 5002" -Direction Inbound -Protocol TCP -LocalPort 5002 -Action Allow
   ```

## 2. Start the nodes

```powershell
# Laptop A
python menu_node.py 5001 <IP_B>:5002

# Laptop B
python menu_node.py 5002 <IP_A>:5001
```

✅ Both print the same `Genesis` line. Then check the connection from a second terminal on each laptop:

```powershell
# Laptop A
Test-NetConnection <IP_B> -Port 5002

# Laptop B
Test-NetConnection <IP_A> -Port 5001
```

✅ `TcpTestSucceeded : True` on both.

## 3. Add sample data and open the vote (Laptop A only)

```powershell
python seed_demo.py 127.0.0.1:5001
$env:NODE_URL = "http://127.0.0.1:5001"
$env:PANITIA_PASSWORD = "<choose-a-password>"
python -m flask --app web.app run --host 0.0.0.0 --port 5000
```

✅ Laptop B logs `block 1 DITERIMA dari peer`.

Open <http://127.0.0.1:5000/panitia>, sign in, and click **Buka pemungutan**. Other devices on the network can open `http://<IP_A>:5000`.

## 4. Send a vote across the network

Run on Laptop A in a new terminal. The sample wallets ask for a password: type `demo123`.

| Shows | Command | Expected result |
| --- | --- | --- |
| Voter identity | `python menu_client.py identitas F55125001` | Address, public key, and wallet file |
| Signed vote | `python menu_client.py vote <IP_A>:5001 1 A12119001` | `DITERIMA`; Laptop B logs the same transaction |
| Changed vote refused | `python menu_client.py vote_ubah <IP_A>:5001 1 2 A12119002` | `DITOLAK`: the signature does not match |
| Shared pool | `python menu_client.py pool <IP_B>:5002` | The vote is waiting on Laptop B too |
| Mining and broadcast | `python menu_client.py mine <IP_A>:5001` | Block 3 on A; B logs `block 3 DITERIMA dari peer` |
| Valid chain on both | `python menu_client.py validate <IP_B>:5002` | `Rantai VALID` |
| Fake block refused | `python menu_client.py palsu <IP_B>:5002` | HTTP 409 |

## 5. Laptop B goes offline and catches up

This is checkpoint 11 of Project Based 2 on two machines.

1. Laptop B: stop the node with `Ctrl+C`.
2. Laptop A: add a block while B is offline.

   ```powershell
   python menu_client.py vote <IP_A>:5001 2 C30119001
   python menu_client.py mine <IP_A>:5001
   ```

3. Laptop B: start the node again.

   ```powershell
   python menu_node.py 5002 <IP_A>:5001
   ```

   ✅ Within a few seconds B logs `RESOLVE: rantai diganti dengan rantai terpanjang (5 block)`. To trigger the check by hand, run `python menu_client.py resolve 127.0.0.1:5002`.

## 6. Change a block on Laptop B

Run on Laptop B, because a node accepts `tamper` only from its own machine:

```powershell
python menu_client.py tamper 127.0.0.1:5002 3
python menu_client.py validate 127.0.0.1:5002
python menu_client.py validate <IP_A>:5001
python menu_client.py resolve 127.0.0.1:5002
```

✅ B reports `Rantai TIDAK VALID` from index 3, while A stays `VALID`. After `resolve`, B takes the valid chain from A.

## Troubleshooting

| Symptom | Fix |
| --- | --- |
| `TcpTestSucceeded : False` | Check that both nodes run, the IPs are right, the firewall rules exist, and the hotspot allows devices to reach each other |
| `Tidak dapat terhubung ke node` | Use `127.0.0.1` only for a node on the same laptop; use the other laptop's IP otherwise |
| Vote refused: NIM has already voted | Use another sample NIM: `A12119002`, `C30119002`, `F55119001`, or `F55119002` |
| Vote refused: not registered, or the vote is not open | Run the seed, then click **Buka pemungutan** |

To start over, stop both nodes and the web app, delete `web_state.db` on Laptop A, and repeat from step 2.
