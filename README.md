# Compute & Prove — Internet Court × 0G Labs

Mission 101 "Internet Court: Partner Demo Lab" (GenLayer Portal).
Deadline: **Dec 12, 2026 23:59 UTC**.

An AI buyer agent orders an inference / compute job from a 0G compute
seller and pays into a GenLayer intelligent escrow. Happy path: the seller
delivers the output, the buyer confirms, funds are released. Dispute path:
the seller delivers garbage (or nothing), the buyer disputes, and the
Internet Court — GenLayer validators running an LLM under the Equivalence
Principle — judges the output against the request and renders the money
decision on-chain: RELEASE to the seller or REFUND to the buyer.

GenLayer is not decorative here: the whole money decision on a disputed
deal is made by LLM consensus, and the escrowed GEN only moves when
validators agree on the verdict. 0G is a real Internet Court launch
partner; this demo is the escrow + court layer *for* a 0G compute deal —
no value moves on 0G itself, and no 0G tokens are involved.

## Proof

See [`ONCHAIN_PROOF.md`](ONCHAIN_PROOF.md) — contract
`0x66d938495256B6Fe5f8eFEAd421BaDCb57325337` on GenLayer Studio (chain
61999), both deals run end-to-end with real tx hashes and the court's
real verdict text. Machine-readable record: `demo/proof.json`.

- Deal 1 (happy): haiku task → real haiku delivered → buyer confirms →
  **RELEASED**, 1 GEN paid to the seller.
- Deal 2 (dispute): Hamlet summary task → off-topic garbage delivered →
  buyer disputes → LLM court judges **REFUND** ("…entirely off-topic and
  does not summarize the plot of Hamlet in any way") → 1 GEN refunded.

## Repo layout

```
contract/
  ComputeEscrow.py   # the intelligent contract (Python, genlayer-py)
demo/
  drive.py           # driver: deploys (or reuses) the contract and runs
                     #   both deals end-to-end, writes proof.json
  index.html         # minimal static demo page (3 logos, flow, deals)
  proof.json         # machine-readable record of the Studio run
  drive-studio-run.log  # full log of the Studio run
  assets/            # Internet Court + 0G logos (SVG)
video-assets/
  shot-list.md       # the 5 video shots + their voiceover lines
  shot-*.png         # 1280x720 renders of the real demo steps
ONCHAIN_PROOF.md     # contract address, both deals, tx hashes, verdict
README.md            # this file
requirements.txt     # pinned Python deps
```

## Reproduce

Testnet only, gasless Studio only. No real money, no mainnet, no funded
accounts. The driver creates fresh throwaway buyer/seller accounts in
memory and funds them with Studio's `sim_fundAccount`; no private key is
written anywhere.

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Deploy a fresh copy on Studio and run both deals:
python demo/drive.py
# → writes demo/proof.json, prints the contract address + tx hashes

# …or replay both deals against the already-deployed contract:
python demo/drive.py --contract 0x66d938495256B6Fe5f8eFEAd421BaDCb57325337

# Local GLSim (no LLM — the judge step is skipped):
#   glsim --port 4000 --no-browser --validators 3
#   python demo/drive.py --chain localnet --skip-judge
```

`demo/index.html` is a static page: open it in a browser, or serve it
with any static server. Set the `CONTRACT` variable at the top of its
script to your deployed address (it already points at the Studio
deployment above).

## The contract

`contract/ComputeEscrow.py` — one contract, one use case, two deals.

- `create_deal(seller, task)` — payable; `msg.value` IS the price (the
  escrow). Returns the deal id.
- `deliver(deal_id, output)` — seller only; FUNDED → DELIVERED.
- `confirm_delivery(deal_id)` — buyer only; DELIVERED → RELEASED, pays
  the seller via `emit_transfer`.
- `dispute(deal_id, reason)` — buyer only; FUNDED/DELIVERED → DISPUTED.
- `judge(deal_id)` — anyone may call; the LLM court
  (`gl.eq_principle.prompt_comparative` wrapping `gl.nondet.exec_prompt`,
  strict JSON-only verdict) decides RELEASE vs REFUND; the escrow is paid
  out accordingly. Unparseable verdicts default to REFUND.
- Views: `get_deal_count`, `get_deal` (JSON), `get_status`.

The court prompt tags the task/delivery/dispute as untrusted data, so
instructions smuggled inside a delivery cannot steer the verdict.

## Two hard-won facts (read before touching the contract)

1. **Pin the runner. Never `:latest`.** The contract header must be a
   pinned hash — `py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6`
   (the hash in GenLayer's own project boilerplate). `:latest` / `:test`
   are rejected by all GenLayer networks in non-debug mode with
   `invalid_contract runner malformed`. Verified the hard way on Studio.
2. **Nothing but the Depends line may precede the imports.** The
   runner-header parser chokes if comment lines or a module docstring sit
   between the `# { "Depends": ... }` line and the imports — the schema
   check fails with the same `invalid_contract runner malformed`. Keep
   the header, then blank lines, then imports; documentation goes after
   the imports.
3. **Old-style imports only, for Studio.** Studio's runner is the v0.3
   line: `from genlayer import *` + `gl.Contract` + `@allow_storage` +
   bare `TreeMap`/`u256`/`Address`. `import genlayer as gl` and any
   `gl.storage` / `gl.contract` attribute access crash the loader
   (schema check fails with `exit_code 1`). A cross-train version using
   the new-style surface was built and verified on GLSim (GenVM
   v0.6.0-rc19), but it does not load on Studio — so this repo targets
   Studio. `genvm-lint check` passes (3 checks); `genvm-lint validate`
   fails on a tooling version mismatch (`No module named 'genlayer.py'`),
   not on the contract — rely on lint + the Studio schema check + the
   live run instead.

## Known local-testing limits (GLSim)

- GLSim (genlayer-test 0.30.2, GenVM v0.6.0-rc19) deploys the contract
  but every method call — read or write — fails with
  `gen_call failed: No method in calldata`, even for a minimal counter
  contract. The contract is fine (same code passes Studio's schema check
  and runs live there); the failure is in the local GLSim /
  genlayer-py 0.19.2 pairing. Local runs are therefore limited to
  deploy-only verification; the real proof is the Studio run above.
- `/tmp` on this VM is a 512 MB tmpfs: extracting the GenVM runner
  bundle into `/tmp` fills it and the runner fails with
  `[Errno 28] No space left on device`. Keep extractions under `$HOME`.

## What is still missing for submission

1. **The ≤45 s polished demo video — DONE.** Video assembled (41.7 s,
   5 shots rendered from the real Studio run + AI voiceover) and posted
   on X 08/12 20:26: https://x.com/gyurand92/status/2130292986709938481
2. **The public GitHub repo.** Nothing has been published. Tuyen
   publishes this directory via his Chrome (repo + the Studio contract
   import link `https://studio.genlayer.com/?import-contract=0x66d938495256B6Fe5f8eFEAd421BaDCb57325337`).
3. **The builder-wg Discord role IS required to submit.** Mission 101's
   API record lists `required_discord_roles: ["builder-wg"]`
   (role_id 1413509120534773962). Tuyen's Discord account (nguyenviets)
   does NOT hold that role — it is invite-only for consistently
   high-quality work, no self-claim or application, and the Portal's role
   sync shows "not synced"; the Mission 101 submit form is gated. The
   path is: submit quality work and ask a steward to review / grant the
   role. This build is that quality work; it cannot be submitted to the
   Portal until the role is granted.
