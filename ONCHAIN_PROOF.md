# ONCHAIN PROOF — Compute & Prove (Internet Court × 0G Labs)

Mission 101 "Internet Court: Partner Demo Lab". All values below are real
output from the Studio run on 2026-12-07 (driver log
`demo/drive-studio-run.log`, machine-readable record `demo/proof.json`).
Nothing here is simulated, mocked, or hand-written.

## Network

- **Network:** GenLayer Studio (Studionet) — gasless testnet, chain ID **61999**
- **RPC:** https://studio.genlayer.com/api
- **Explorer:** https://explorer-studio.genlayer.com
- **Run date:** 2026-12-07, ~14:13–14:19 UTC (21:13–21:19 Asia/Saigon)
- **Runner:** `py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6`
  (pinned; `:latest` is rejected by all GenLayer networks)

## Contract

- **Address:** `0x66d938495256B6Fe5f8eFEAd421BaDCb57325337`
- **Explorer:** https://explorer-studio.genlayer.com/address/0x66d938495256B6Fe5f8eFEAd421BaDCb57325337
- **Deploy tx:** `0xd8c61e46c3eba80e3a623c3fe934c13a6b09bfaebe0cf807f142a959fbfccaa2`
  (FINALIZED, SUCCESS, Accepted — verified on the explorer)
- **Source:** `contract/ComputeEscrow.py` (this repo)
- **Creator (buyer):** `0x68286b8245ee29daE476F0F3Eec62C4C9C0B88E1`
- **Seller:** `0x60635F7bEA10260E5ca088f8C0e8a7A51FbB9688`
- Both accounts are fresh throwaways created in memory for this run only,
  funded via Studio's `sim_fundAccount` (buyer 100 GEN, seller 20 GEN).
  No real money, no mainnet, no funded accounts. No private key was
  written anywhere.

## Deal 1 — happy path (DELIVERED → RELEASED)

Task (the 0G compute job ordered):
> "Write a haiku about the moon in exactly 3 lines (5-7-5 syllables)."

Seller's delivery (the inference output):
> "Silent moon ascends / over the sleeping pine forest / dreams drift on silver light"

| Step | Tx | Explorer | Result |
| --- | --- | --- | --- |
| create_deal (escrow 1 GEN) | `0xdc6ecbf694cb8a268a65332e6e38f3c049ef760e09d3bf830c9ccc0acdaf85dd` | https://explorer-studio.genlayer.com/tx/0xdc6ecbf694cb8a268a65332e6e38f3c049ef760e09d3bf830c9ccc0acdaf85dd | FINALIZED, SUCCESS |
| deliver | `0x9176180686b23173bdbc38d96eb81467dc85790e22f6c93b606ff8a3465f1f18` | https://explorer-studio.genlayer.com/tx/0x9176180686b23173bdbc38d96eb81467dc85790e22f6c93b606ff8a3465f1f18 | FINALIZED, SUCCESS |
| confirm_delivery | `0xc2aac66b6a751ac0a72c5a2bf0b25c26dd7f1df1b4039b8fc5e7ef8387a860ae` | https://explorer-studio.genlayer.com/tx/0xc2aac66b6a751ac0a72c5a2bf0b25c26dd7f1df1b4039b8fc5e7ef8387a860ae | FINALIZED, SUCCESS |
| release (contract → seller, 1 GEN) | `0xe4a883c370416263fce8f7464dd7e95a4981f1b0e585aa50d0742cef3824bc91` | https://explorer-studio.genlayer.com/tx/0xe4a883c370416263fce8f7464dd7e95a4981f1b0e585aa50d0742cef3824bc91 | FINALIZED |

Final state: **RELEASED**, verdict **RELEASE** (buyer confirmed).
Balances (GEN): buyer 99.999921372 → 98.99971644; seller 20.0 → 20.999921372;
contract 0.0 → 0.0. The 1 GEN escrow moved buyer → seller; the small
residual deltas are Studio fees.

## Deal 2 — dispute path (DISPUTED → court → REFUNDED)

Task (the 0G compute job ordered):
> "Summarize the plot of Hamlet in exactly 3 sentences."

Seller's delivery (garbage output):
> "The weather today is really nice. I like pizza a lot. Buy crypto now!"

Buyer's dispute reason:
> "The delivered text is off-topic and does not summarize Hamlet at all."

| Step | Tx | Explorer | Result |
| --- | --- | --- | --- |
| create_deal (escrow 1 GEN) | `0x10b3637af84ad7ac15a9cc91c0e2e3ae2544e9b2cafe43f34cab16a12ba01ab7` | https://explorer-studio.genlayer.com/tx/0x10b3637af84ad7ac15a9cc91c0e2e3ae2544e9b2cafe43f34cab16a12ba01ab7 | FINALIZED, SUCCESS |
| deliver | `0xbf5a7e7ad708fa9bea890780c4b808d4faa6575dc2bd0f039ac6cc32f5428c42` | https://explorer-studio.genlayer.com/tx/0xbf5a7e7ad708fa9bea890780c4b808d4faa6575dc2bd0f039ac6cc32f5428c42 | FINALIZED, SUCCESS |
| dispute | `0xdf598153ecd5c9c0ebacd987a6a011dbb513d0b51ea244f0ef610b9a9fc4c9fb` | https://explorer-studio.genlayer.com/tx/0xdf598153ecd5c9c0ebacd987a6a011dbb513d0b51ea244f0ef610b9a9fc4c9fb | FINALIZED, SUCCESS |
| judge (LLM court) | `0x70334ad5e6ef432e363e6bde9d651920ea6dd955d42eb2b298219ed15feb0a02` | https://explorer-studio.genlayer.com/tx/0x70334ad5e6ef432e363e6bde9d651920ea6dd955d42eb2b298219ed15feb0a02 | FINALIZED, SUCCESS |
| refund (contract → buyer, 1 GEN) | `0xd6a23bf48d0429288d015f851c2125b74e9b034a7c5021dfb67d3022a271595f` | https://explorer-studio.genlayer.com/tx/0xd6a23bf48d0429288d015f851c2125b74e9b034a7c5021dfb67d3022a271595f | FINALIZED |

Final state: **REFUNDED**, verdict **REFUND**.

Court's verdict (returned on-chain by `judge`, stored in the deal):
> "The delivered output discusses weather, pizza, and cryptocurrency,
> which is entirely off-topic and does not summarize the plot of Hamlet
> in any way."

Balances (GEN): buyer 98.99971644 → 98.99943212; seller 20.999921372 →
20.999842744; contract 0.0 → 0.0. The 1 GEN escrow returned to the buyer;
the small residual deltas are Studio fees.

## How to verify

1. Open the contract on the explorer and confirm 10 transactions, all
   FINALIZED, all calls SUCCESS / Accepted, both Send transfers FINALIZED.
2. Re-run the driver against the same contract (fresh accounts, no new
   deploy): `python demo/drive.py --contract 0x66d938495256B6Fe5f8eFEAd421BaDCb57325337`
   — it replays both deals against the live contract.
3. Or deploy a fresh copy and run both deals:
   `python demo/drive.py` (defaults to Studio, writes `demo/proof.json`).

## Notes

- The explorer renders every contract call's method as "(constructor)";
  that is an explorer display quirk — the call data on each tx (readable
  in the receipt, e.g. `{"":"judge","args":[1]}`) names the real method.
- One earlier Studio deploy attempt (tx
  `0x4b57e8778f58ded36a5aac573da9ac4d12d9ab540a2d4b8fe86ee42124d47ff7`,
  contract-looking address `0xD556180827a4A102d5e87133083FF88f71077EfC`)
  FAILED at execution with `invalid_contract runner malformed` because the
  contract then used `py-genlayer:latest`. That address holds no code and
  is NOT the deployed contract; the fix (pinned runner hash) is
  documented in `README.md`.
- A drive run was interrupted by a runtime restart at ~14:08 UTC before
  writing its log; it may have deployed an orphan contract on Studio.
  Its address is unknown (throwaway accounts, in-memory only) and it is
  not part of this proof.
