# Demo Lab submission (Mission 101) — ready-to-paste text

## Title

Compute & Prove — Internet Court × 0G escrow for AI compute jobs

## Description

Compute & Prove pairs 0G compute with the Internet Court to make agent-to-agent AI compute jobs disputable — and disputes machine-judgable.

An AI buyer orders an inference job from a 0G compute seller and pays 1 GEN into a GenLayer intelligent escrow, `ComputeEscrow`, on Studio. If the seller delivers a real output, the buyer confirms and the escrow releases. If the seller delivers garbage, the buyer disputes — and the contract runs GenLayer LLM consensus to adjudicate: the court compares the delivery against the task, and the agreed verdict executes on-chain (RELEASE or REFUND).

This is not a mock. A real contract is live and two deals ran end-to-end through it:

- Deal 1: buyer ordered a haiku about the moon (3 lines, 5-7-5). Seller delivered a real haiku. Buyer confirmed, escrow RELEASED 1 GEN to the seller.
- Deal 2: buyer ordered a 3-sentence summary of Hamlet. Seller delivered off-topic garbage ("The weather today is really nice. I like pizza a lot. Buy crypto now!"). Buyer disputed, the Internet Court adjudicated on-chain and REFUNDED the buyer. Verdict text is on-chain: "The delivered output discusses weather, pizza, and cryptocurrency, which is entirely off-topic and does not summarize the plot of Hamlet in any way."

Contract: 0x66d938495256B6Fe5f8eFEAd421BaDCb57325337 (GenLayer Studio, 61999).
Deploy tx: 0xd8c61e46c3eba80e3a623c3fe934c13a6b09bfaebe0cf807f142a959fbfccaa2.
Explorer: https://explorer-studio.genlayer.com/address/0x66d938495256B6Fe5f8eFEAd421BaDCb57325337

The repo contains the contract source, a driver that replays both deals against the live contract (or deploys a fresh copy), a static demo page, the full on-chain proof with every transaction hash, and the machine-readable record of the Studio run.

0G is a real Internet Court launch partner; this demo is the escrow + court layer for a 0G compute deal — no value moves on 0G itself, and no 0G tokens are involved.

## Evidence

1. GitHub repo (public): https://github.com/gyurand-byte/compute-and-prove
2. Demo video (41.7 s, posted on X): https://x.com/gyurand92/status/2130292986709938481
3. Live contract: https://explorer-studio.genlayer.com/address/0x66d938495256B6Fe5f8eFEAd421BaDCb57325337
4. On-chain proof: ONCHAIN_PROOF.md in the repo (contract, both deals, all 10 tx hashes, verdict text, balances)

## How to submit (for Tuyen)

1. Add this file as `SUBMISSION.md` to the repo (or confirm it is already there).
2. Open portal.genlayer.foundation → Missions → "Internet Court: Partner Demo Lab" (Mission 101) → Submit.
3. Paste the title + description above. Evidence: the GitHub repo URL + the X video URL.
4. Complete the reCAPTCHA and submit.

## Blocker note (builder-wg role)

Mission 101's API record lists `required_discord_roles: ["builder-wg"]`. Tuyen's Discord account (nguyenviets) does NOT hold that role — it is invite-only for consistently high-quality work, no self-claim or application, and the Portal's role sync shows "not synced". The Mission 101 submit form is gated. The path is: submit quality work (this demo) and ask a steward to review / grant the role before the mission ends (Dec 13, 2026). Draft steward message is in the chat history / goal notes — short version: who he is, what he built (repo + video + on-chain proof), the blocker, the ask.
