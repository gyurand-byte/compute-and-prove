# Video shot list — Compute & Prove (Mission 101)

Target: one ≤45 s demo video. Five shots, ~8 s each (~40 s total).
Voiceover lines are drafted from `ONCHAIN_PROOF.md` (all facts real).

## Source honesty

- Shots 1–5 are **still renders built from the real Studio run** — every
  tx hash, verdict line, balance and address on them comes from
  `demo/proof.json` (Studio, chain 61999, 2026-12-07). They are NOT live
  Studio-UI screenshots: the Studio web UI is JS-rendered and this VM
  has no working headless browser (the Playwright Chromium download
  needs a user egress approval that timed out), so the frames were
  rendered with WeasyPrint from the real demo page + the real proof data.
- Shot 1 is the real demo page (`demo/index.html`) rendered as-is, with
  the real deployed contract address inlined.
- Nothing on any shot is mocked, invented, or staged: the two deals
  really ran on Studio (see `ONCHAIN_PROOF.md`).
- No private key, seed phrase, API key or password appears in any shot.

## Shots (in order)

### 1. `shot-1-overview.png` — 1280×720 — ~8 s
Demo/interface overview. The demo page: Internet Court × GenLayer × 0G
logos, "Compute & Prove", the 4-step flow, live deployment panel with the
real contract address `0x66d938495256B6Fe5f8eFEAd421BaDCb57325337`.

Voiceover: "Compute and Prove: an AI buyer orders a compute job from a 0G
seller and pays into a GenLayer escrow — and if anything goes wrong, the
Internet Court decides."

### 2. `shot-2-create-escrow.png` — 1280×720 — ~8 s
Create deal + escrow. Task ("Write a haiku about the moon…"), buyer and
seller addresses, `create_deal` tx
`0xdc6ecbf694cb8a268a65332e6e38f3c049ef760e09d3bf830c9ccc0acdaf85dd`,
1 GEN escrow, status FUNDED.

Voiceover: "The buyer escrows one GEN for a haiku about the moon. The
money sits in the contract — neither side can touch it until the deal
settles."

### 3. `shot-3-deliver-release.png` — 1280×720 — ~8 s
Seller delivery / happy-path release. The real haiku, `confirm_delivery`
tx `0xc2aac66b6a751ac0a72c5a2bf0b25c26dd7f1df1b4039b8fc5e7ef8387a860ae`,
outcome RELEASED, release tx `0xe4a883c3…3824bc91`, seller 20.0 → 20.9999 GEN.

Voiceover: "The seller delivers a real haiku. The buyer confirms — and
the one GEN is released to the seller, on-chain."

### 4. `shot-4-dispute-verdict.png` — 1280×720 — ~9 s
Buyer dispute + Internet Court verdict. The garbage delivery ("The weather
today is really nice. I like pizza a lot. Buy crypto now!"), `judge` tx
`0x70334ad5e6ef432e363e6bde9d651920ea6dd955d42eb2b298219ed15feb0a02`,
verdict REFUND with the court's real reasoning.

Voiceover: "Second deal: the seller delivers off-topic garbage about
weather and pizza instead of a Hamlet summary. The buyer disputes — and
the Internet Court judges: refund."

### 5. `shot-5-tx-hashes.png` — 1280×720 — ~7 s
Release / refund + tx hashes. All ten transactions (deploy + both deals +
both value transfers), Deal 1 RELEASED, Deal 2 REFUNDED.

Voiceover: "Two deals, ten transactions, zero trust needed. Every hash is
on the Studio explorer — the proof is in the repo."

## Build

Regenerate with `video-assets/render_shots.py` (reads `demo/proof.json`,
renders via WeasyPrint → PDF → `pdftoppm` PNG at 96 dpi). The final video
was assembled from these frames (41.7 s, AI voiceover) and posted on X:
https://x.com/gyurand92/status/2130292986709938481. The video must show
the three logos (Internet Court, GenLayer, 0G): shot 1 shows all three.
