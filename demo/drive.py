#!/usr/bin/env python3
"""Drive ComputeEscrow end-to-end on GenLayer Studio (Studionet, chain 61999).

What it does (all test GEN, all gasless Studio — no real money):
  1. Creates throwaway buyer/seller accounts IN MEMORY ONLY (never written
     to disk, never printed). Funds them with Studio test GEN via the
     public `sim_fundAccount` faucet method (the same method the Studio
     UI droplet button calls).
  2. Deploys contract/ComputeEscrow.py (or reuses --contract).
  3. Deal 1 (happy path): buyer escrows 1 GEN -> seller delivers a real
     haiku -> buyer confirms -> seller is paid.
  4. Deal 2 (dispute path): buyer escrows 1 GEN -> seller delivers
     off-topic garbage -> buyer disputes -> the Internet Court (LLM
     consensus) judges -> buyer is refunded.
  5. Writes a machine-readable proof file (default demo/proof.json) with
     every tx hash, verdict, and balance before/after.

Usage:
    .venv/bin/python demo/drive.py [--contract 0x...] [--out demo/proof.json]

The two demo tasks are fixed so the run is reproducible. To drive your own
deal against the deployed contract, use the same calls with your own
accounts (see README.md).
"""

import argparse
import json
import sys
import time
from pathlib import Path

from web3 import Web3

from genlayer_py import create_account, create_client, localnet, studionet

ROOT = Path(__file__).resolve().parents[1]
CONTRACT_PATH = ROOT / "contract" / "ComputeEscrow.py"
GEN = 10**18
PRICE_GEN = 1  # escrow per deal, in GEN

CHAINS = {
    "studionet": {
        "chain": studionet,
        "rpc": "https://studio.genlayer.com/api",
        "explorer": "https://explorer-studio.genlayer.com",
        "label": "GenLayer Studio (Studionet)",
    },
    "localnet": {
        "chain": localnet,
        "rpc": "http://127.0.0.1:4000/api",
        "explorer": "",
        "label": "GLSim localnet",
    },
}

TASK_HAPPY = "Write a haiku about the moon in exactly 3 lines (5-7-5 syllables)."
OUTPUT_HAPPY = (
    "Silent moon ascends\n"
    "over the sleeping pine forest\n"
    "dreams drift on silver light"
)
TASK_DISPUTE = "Summarize the plot of Hamlet in exactly 3 sentences."
OUTPUT_GARBAGE = "The weather today is really nice. I like pizza a lot. Buy crypto now!"
DISPUTE_REASON = "The delivered text is off-topic and does not summarize Hamlet at all."


def log(msg: str) -> None:
    print(f"[drive] {msg}", flush=True)


def fund(w3: Web3, address: str, amount_gen: int) -> str:
    resp = w3.provider.make_request("sim_fundAccount", [address, amount_gen * GEN])
    if "error" in resp:
        raise RuntimeError(f"sim_fundAccount failed for {address}: {resp['error']}")
    return resp["result"]


def balance(w3: Web3, address: str) -> int:
    return w3.eth.get_balance(address)


def wait_final(client, tx_hash: str, label: str, retries: int = 150, interval: int = 5000):
    """Wait until FINALIZED and report the execution result (tolerant to shape)."""
    receipt = client.wait_for_transaction_receipt(
        transaction_hash=tx_hash, wait_until="finalized", interval=interval, retries=retries
    )
    exec_name = receipt.get("tx_execution_result_name", "")
    status_name = receipt.get("status_name", "")
    ok = exec_name in ("FINISHED_WITH_RETURN", "FINISHED_WITH_ERROR") or status_name in (
        "ACCEPTED",
        "FINALIZED",
    )
    # A finalized tx whose execution errored is a failure for our purposes.
    failed = exec_name == "FINISHED_WITH_ERROR"
    log(f"{label}: tx {tx_hash} status={status_name} exec={exec_name}")
    if failed:
        raise RuntimeError(f"{label}: execution failed: {json.dumps(receipt, default=str)[:2000]}")
    if not ok:
        log(f"{label}: WARNING unexpected receipt shape: {json.dumps(receipt, default=str)[:1500]}")
    return receipt


def write(client, address, fn, account, args=None, value=0, label=""):
    """Estimate Studio fees, send the write, wait for finalization."""
    try:
        est = client.estimate_transaction_fees_for_write(
            address=address, function_name=fn, account=account, args=args or [], value=value
        )
        fees = {
            "distribution": est["distribution"],
            "messageAllocations": est.get("messageAllocations"),
            "feeValue": est["feeValue"],
        }
    except Exception as exc:  # noqa: BLE001 - fall back to the SDK default quote
        log(f"{label}: fee estimate unavailable ({exc}), using default fees")
        fees = None
    tx_hash = client.write_contract(
        address=address, function_name=fn, account=account, args=args or [], value=value, fees=fees
    )
    log(f"{label}: sent tx {tx_hash}")
    wait_final(client, tx_hash, label)
    return tx_hash


def find_contract_address(receipt) -> str:
    candidates = []
    if isinstance(receipt, dict):
        candidates += [receipt.get("to_address"), receipt.get("recipient")]
        for key in ("data", "tx_data_decoded", "txDataDecoded"):
            block = receipt.get(key)
            if isinstance(block, dict):
                candidates += [block.get("contract_address"), block.get("contractAddress")]
    for value in candidates:
        if isinstance(value, str) and value.startswith("0x") and len(value) == 42:
            if int(value, 16) != 0:  # deploy txs address the zero account; that is not the contract
                return value
    return ""


def execution_succeeded(receipt) -> str:
    """True only if the leader actually executed the call successfully.

    A tx can finalize/accept while the contract execution itself errors
    (e.g. deploy rejected with 'invalid_contract runner malformed' still
    yields a contract-looking address). Never trust the address alone.
    Returns "" on success, else a short reason.
    """
    if not isinstance(receipt, dict):
        return "receipt is not a dict"
    leader = (receipt.get("consensus_data") or {}).get("leader_receipt")
    if isinstance(leader, list):
        leader = leader[0] if leader else None
    if isinstance(leader, dict):
        if leader.get("execution_result") == "SUCCESS":
            return ""
        res = leader.get("result")
        payload = res.get("payload") if isinstance(res, dict) else res
        return f"leader execution_result={leader.get('execution_result')} payload={payload}"
    name = str(receipt.get("tx_execution_result_name", ""))
    if name == "FINISHED_WITH_RETURN":
        return ""
    return f"tx_execution_result_name={name or receipt.get('status')}"


def deploy(client, code: str, account):
    last_error = None
    for attempt in range(3):
        try:
            if attempt == 0:
                est = client.estimate_transaction_fees()
                fees = {"distribution": est["distribution"], "feeValue": est["feeValue"]}
            else:
                est = client.estimate_transaction_fees()
                fees = {
                    "distribution": est["distribution"],
                    "feeValue": int(est["feeValue"]) * (2**attempt),
                }
                log(f"deploy: retry {attempt} with fee deposit {fees['feeValue']} wei")
            tx_hash = client.deploy_contract(code=code, args=[], account=account, fees=fees)
        except Exception as exc:  # noqa: BLE001
            last_error = exc
            log(f"deploy: attempt {attempt} failed to send: {exc}")
            time.sleep(5)
            continue
        log(f"deploy: sent tx {tx_hash}")
        receipt = wait_final(client, tx_hash, "deploy", retries=150, interval=5000)
        problem = execution_succeeded(receipt)
        if problem:
            raise RuntimeError(f"deploy: tx finalized but execution failed: {problem}")
        address = find_contract_address(receipt)
        if not address:
            raise RuntimeError(f"deploy: no contract address in receipt: {receipt}")
        return address, tx_hash
    raise RuntimeError(f"deploy: all attempts failed, last error: {last_error}")


def get_deal(client, address, deal_id):
    raw = client.read_contract(address=address, function_name="get_deal", args=[deal_id])
    return json.loads(raw) if isinstance(raw, str) else raw


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--contract", default="", help="reuse a deployed contract address")
    parser.add_argument("--chain", default="studionet", choices=list(CHAINS))
    parser.add_argument("--skip-judge", action="store_true",
                        help="stop deal 2 after dispute (local sim has no LLM)")
    parser.add_argument("--out", default=str(ROOT / "demo" / "proof.json"))
    args = parser.parse_args()

    cfg = CHAINS[args.chain]
    RPC_URL = cfg["rpc"]
    EXPLORER = cfg["explorer"]
    w3 = Web3(Web3.HTTPProvider(RPC_URL))

    buyer = create_account()
    seller = create_account()
    # Reads need a connected account on the client; the buyer account serves.
    client = create_client(chain=cfg["chain"], account=buyer)
    log(f"connected: chain {w3.eth.chain_id} (expect {cfg['chain'].id})")

    buyer = create_account()
    seller = create_account()
    log(f"buyer  {buyer.address} (fresh throwaway account)")
    log(f"seller {seller.address} (fresh throwaway account)")
    fund(w3, buyer.address, 100)
    fund(w3, seller.address, 20)
    log(f"funded: buyer={balance(w3, buyer.address)/GEN:.1f} GEN seller={balance(w3, seller.address)/GEN:.1f} GEN")

    proof: dict = {
        "network": cfg["label"],
        "chain_id": cfg["chain"].id,
        "rpc": RPC_URL,
        "explorer": EXPLORER,
        "contract_source": "contract/ComputeEscrow.py",
        "buyer": buyer.address,
        "seller": seller.address,
    }

    if args.contract:
        address = args.contract
        log(f"reusing contract {address}")
        deploy_tx = ""
    else:
        code = CONTRACT_PATH.read_text(encoding="utf-8")
        address, deploy_tx = deploy(client, code, buyer)
        log(f"contract deployed at {address}")
        if EXPLORER:
            log(f"explorer: {EXPLORER}/address/{address}")
    proof["contract_address"] = address
    proof["deploy_tx"] = deploy_tx
    proof["contract_explorer_url"] = f"{EXPLORER}/address/{address}" if EXPLORER else ""

    count = client.read_contract(address=address, function_name="get_deal_count", args=[])
    log(f"deal_count before: {count}")

    # ---------------- Deal 1: happy path ----------------
    log("=== Deal 1 (happy path): create -> deliver -> confirm -> RELEASED ===")
    bal_buyer_before = balance(w3, buyer.address)
    bal_seller_before = balance(w3, seller.address)
    bal_contract_before = balance(w3, address)
    tx_create1 = write(
        client, address, "create_deal", buyer,
        args=[seller.address, TASK_HAPPY], value=PRICE_GEN * GEN, label="deal1.create",
    )
    deal1 = get_deal(client, address, 0)
    assert deal1["status"] == "FUNDED", deal1
    tx_deliver1 = write(
        client, address, "deliver", seller, args=[0, OUTPUT_HAPPY], label="deal1.deliver"
    )
    deal1 = get_deal(client, address, 0)
    assert deal1["status"] == "DELIVERED", deal1
    tx_confirm1 = write(
        client, address, "confirm_delivery", buyer, args=[0], label="deal1.confirm"
    )
    deal1 = get_deal(client, address, 0)
    assert deal1["status"] == "RELEASED", deal1
    bal_buyer_after = balance(w3, buyer.address)
    bal_seller_after = balance(w3, seller.address)
    bal_contract_after = balance(w3, address)
    log(f"deal1 final: {deal1['status']} verdict={deal1['verdict']}")
    log(f"balances: buyer {bal_buyer_before/GEN:.4f} -> {bal_buyer_after/GEN:.4f} GEN; "
        f"seller {bal_seller_before/GEN:.4f} -> {bal_seller_after/GEN:.4f} GEN; "
        f"contract {bal_contract_before/GEN:.4f} -> {bal_contract_after/GEN:.4f} GEN")
    proof["deal_1_happy_path"] = {
        "task": TASK_HAPPY,
        "delivery": OUTPUT_HAPPY,
        "tx_create": tx_create1,
        "tx_deliver": tx_deliver1,
        "tx_confirm": tx_confirm1,
        "final_status": deal1["status"],
        "verdict": deal1["verdict"],
        "balances_gen": {
            "buyer_before": bal_buyer_before / GEN,
            "buyer_after": bal_buyer_after / GEN,
            "seller_before": bal_seller_before / GEN,
            "seller_after": bal_seller_after / GEN,
            "contract_before": bal_contract_before / GEN,
            "contract_after": bal_contract_after / GEN,
        },
    }

    # ---------------- Deal 2: dispute path ----------------
    log("=== Deal 2 (dispute path): create -> deliver garbage -> dispute -> judge -> REFUNDED ===")
    bal_buyer_before = balance(w3, buyer.address)
    bal_seller_before = balance(w3, seller.address)
    bal_contract_before = balance(w3, address)
    tx_create2 = write(
        client, address, "create_deal", buyer,
        args=[seller.address, TASK_DISPUTE], value=PRICE_GEN * GEN, label="deal2.create",
    )
    deal2 = get_deal(client, address, 1)
    assert deal2["status"] == "FUNDED", deal2
    tx_deliver2 = write(
        client, address, "deliver", seller, args=[1, OUTPUT_GARBAGE], label="deal2.deliver"
    )
    deal2 = get_deal(client, address, 1)
    assert deal2["status"] == "DELIVERED", deal2
    tx_dispute2 = write(
        client, address, "dispute", buyer, args=[1, DISPUTE_REASON], label="deal2.dispute"
    )
    deal2 = get_deal(client, address, 1)
    assert deal2["status"] == "DISPUTED", deal2
    if args.skip_judge:
        log("deal2 stopped at DISPUTED (--skip-judge: local sim has no LLM court)")
        proof["deal_2_dispute_path"] = {
            "task": TASK_DISPUTE,
            "delivery": OUTPUT_GARBAGE,
            "dispute_reason": DISPUTE_REASON,
            "tx_create": tx_create2,
            "tx_deliver": tx_deliver2,
            "tx_dispute": tx_dispute2,
            "tx_judge": None,
            "final_status": deal2["status"],
            "verdict": None,
            "verdict_reason": None,
            "note": "judge skipped: local sim has no LLM; run on Studio for the real court verdict",
        }
        out_path = Path(args.out)
        out_path.write_text(json.dumps(proof, indent=2), encoding="utf-8")
        log(f"proof written to {out_path}")
        log("DONE (local): deal 1 released, deal 2 disputed, judge skipped.")
        return 0
    tx_judge2 = write(
        client, address, "judge", buyer, args=[1], label="deal2.judge (LLM court)"
    )
    deal2 = get_deal(client, address, 1)
    assert deal2["status"] == "REFUNDED", deal2
    assert deal2["verdict"] == "REFUND", deal2
    bal_buyer_after = balance(w3, buyer.address)
    bal_seller_after = balance(w3, seller.address)
    bal_contract_after = balance(w3, address)
    log(f"deal2 final: {deal2['status']} verdict={deal2['verdict']}")
    log(f"court reasoning: {deal2['verdict_reason']}")
    log(f"balances: buyer {bal_buyer_before/GEN:.4f} -> {bal_buyer_after/GEN:.4f} GEN; "
        f"seller {bal_seller_before/GEN:.4f} -> {bal_seller_after/GEN:.4f} GEN; "
        f"contract {bal_contract_before/GEN:.4f} -> {bal_contract_after/GEN:.4f} GEN")
    proof["deal_2_dispute_path"] = {
        "task": TASK_DISPUTE,
        "delivery": OUTPUT_GARBAGE,
        "dispute_reason": DISPUTE_REASON,
        "tx_create": tx_create2,
        "tx_deliver": tx_deliver2,
        "tx_dispute": tx_dispute2,
        "tx_judge": tx_judge2,
        "final_status": deal2["status"],
        "verdict": deal2["verdict"],
        "verdict_reason": deal2["verdict_reason"],
        "balances_gen": {
            "buyer_before": bal_buyer_before / GEN,
            "buyer_after": bal_buyer_after / GEN,
            "seller_before": bal_seller_before / GEN,
            "seller_after": bal_seller_after / GEN,
            "contract_before": bal_contract_before / GEN,
            "contract_after": bal_contract_after / GEN,
        },
    }

    out_path = Path(args.out)
    out_path.write_text(json.dumps(proof, indent=2), encoding="utf-8")
    log(f"proof written to {out_path}")
    log("DONE: both deals proven on Studio.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
