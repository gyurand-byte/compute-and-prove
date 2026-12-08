#!/usr/bin/env python3
"""Render the 5 Mission 101 video shots (1280x720 PNG) from the real proof.

Shot 1 is the demo page itself (demo/index.html, contract address inlined
because WeasyPrint does not run JS). Shots 2-5 are deal-board pages built
from demo/proof.json — every tx hash, verdict line and balance on them is
real output from the Studio run. No keys, no fake visuals.

Render: HTML -> PDF (WeasyPrint, 1280x720 page) -> PNG (pdftoppm, 96 dpi).
Playwright/Chromium is NOT used: its browser download needs a user
egress approval that timed out, so WeasyPrint is the fallback.
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "demo"
OUT = ROOT / "video-assets"
sys.path.insert(0, str(ROOT / ".venv" / "lib" / "python3.12" / "site-packages"))

CSS = """
@page { size: 1280px 720px; margin: 0; }
* { box-sizing: border-box; }
body { margin: 0; background: #0b0e14; color: #e8ecf4;
       font-family: "Noto Sans", "DejaVu Sans", sans-serif; }
.slide { width: 1280px; height: 720px; padding: 44px 56px; position: relative; }
.kicker { color: #39c9b1; font-size: 20px; font-weight: 700; letter-spacing: 2px;
          text-transform: uppercase; }
h1 { font-size: 46px; margin: 12px 0 8px; line-height: 1.15; }
.sub { color: #9aa6bd; font-size: 22px; line-height: 1.5; margin: 0 0 18px; }
.panel { background: #121826; border: 1px solid #232c42; border-radius: 14px;
         padding: 20px 24px; margin: 14px 0; }
.mono { font-family: "DejaVu Sans Mono", monospace; font-size: 17px;
        word-break: break-all; color: #cdd6e4; }
.label { color: #9aa6bd; font-size: 16px; text-transform: uppercase;
         letter-spacing: 1px; }
.big { font-size: 24px; line-height: 1.45; }
.pill { display: inline-block; border-radius: 999px; padding: 4px 16px;
        font-size: 20px; font-weight: 700; }
.pill.green { background: rgba(70,167,88,.20); color: #7ddba0; }
.pill.red { background: rgba(229,72,77,.18); color: #ff9a9e; }
.quote { font-size: 24px; line-height: 1.5; font-style: italic; color: #fff; }
.foot { position: absolute; bottom: 28px; left: 56px; right: 56px;
        color: #9aa6bd; font-size: 16px; display: flex;
        justify-content: space-between; }
table { width: 100%; border-collapse: collapse; font-size: 17px; }
th, td { text-align: left; padding: 7px 10px; border-bottom: 1px solid #232c42;
         vertical-align: top; }
th { color: #9aa6bd; }
a { color: #39c9b1; }
"""

PROOF = json.loads((DEMO / "proof.json").read_text())
C = PROOF["contract_address"]
D1 = PROOF["deal_1_happy_path"]
D2 = PROOF["deal_2_dispute_path"]
EXPL = PROOF["explorer"]
BUYER = PROOF["buyer"]
SELLER = PROOF["seller"]


def page(title: str, body: str) -> str:
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style>
</head><body><div class="slide">{body}
<div class="foot"><span>Compute &amp; Prove — Internet Court × 0G on GenLayer</span>
<span>GenLayer Studio · chain 61999 · testnet only</span></div>
</div></body></html>"""


def shot1() -> str:
    html = (DEMO / "index.html").read_text()
    html = html.replace("<!--CONTRACT_ADDRESS-->", C)
    html = html.replace('href="#"', f'href="{EXPL}/address/{C}"')
    html = html.replace(
        "studio.genlayer.com/?import-contract=…",
        f"studio.genlayer.com/?import-contract={C}",
    )
    # Strip the JS (WeasyPrint does not run it) and the viewport meta that
    # would otherwise shrink the layout; force the slide width.
    import re

    html = re.sub(r"<script>.*?</script>", "", html, flags=re.S)
    html = html.replace(
        ".wrap { max-width:860px; margin:0 auto; padding:32px 20px 64px; }",
        ".wrap { width:1180px; margin:0 auto; padding:28px 0 0; }",
    )
    html = html.replace(
        "<style>",
        "<style>@page { size: 1280px 720px; margin: 0; }\n",
        1,
    )
    return html


def shot2() -> str:
    return page(
        "create deal",
        f"""<div class="kicker">Shot 2 · Create deal + escrow</div>
<h1>Buyer escrows 1 GEN for a 0G compute job</h1>
<div class="panel"><div class="label">Task ordered from the 0G seller</div>
<div class="big">“{D1['task']}”</div></div>
<div class="panel"><div class="label">create_deal — payable, msg.value is the price</div>
<div class="mono">tx {D1['tx_create']}</div>
<div style="margin-top:10px">Buyer <span class="mono">{BUYER}</span><br>
Seller <span class="mono">{SELLER}</span><br>
Escrow: <b>1 GEN</b> &nbsp;·&nbsp; Status: <span class="pill green">FUNDED</span></div></div>
<p class="sub">The 1 GEN now sits in the contract — neither side can touch it until
the deal settles.</p>""",
    )


def shot3() -> str:
    return page(
        "happy path",
        f"""<div class="kicker">Shot 3 · Seller delivers — happy path release</div>
<h1>Real haiku delivered, buyer confirms</h1>
<div class="panel"><div class="label">Delivery (the inference output)</div>
<div class="big">“Silent moon ascends / over the sleeping pine forest /<br>
dreams drift on silver light”</div></div>
<div class="panel"><div class="label">confirm_delivery</div>
<div class="mono">tx {D1['tx_confirm']}</div>
<div style="margin-top:10px">Outcome: <span class="pill green">RELEASED</span> &nbsp;·&nbsp;
Release to seller: <span class="mono">0xe4a883c3…3824bc91</span></div></div>
<p class="sub">Seller 20.0 → <b>20.9999 GEN</b> · Buyer 99.9999 → 98.9997 GEN ·
Contract 0 GEN. The escrow moved.</p>""",
    )


def shot4() -> str:
    return page(
        "dispute",
        f"""<div class="kicker">Shot 4 · Buyer disputes — the Internet Court judges</div>
<h1>Garbage in, court decides</h1>
<div class="panel"><div class="label">Delivered output (task: summarize Hamlet)</div>
<div class="big">“{D2['delivery']}”</div></div>
<div class="panel"><div class="label">judge — LLM court, validators must agree</div>
<div class="mono">tx {D2['tx_judge']}</div>
<div style="margin-top:10px">Verdict: <span class="pill red">REFUND</span></div>
<div class="quote" style="margin-top:10px">“{D2['verdict_reason']}”</div></div>""",
    )


def shot5() -> str:
    rows = [
        ("Deploy", PROOF["deploy_tx"]),
        ("Deal 1 · create", D1["tx_create"]),
        ("Deal 1 · deliver", D1["tx_deliver"]),
        ("Deal 1 · confirm", D1["tx_confirm"]),
        ("Deal 1 · release → seller", "0xe4a883c370416263fce8f7464dd7e95a4981f1b0e585aa50d0742cef3824bc91"),
        ("Deal 2 · create", D2["tx_create"]),
        ("Deal 2 · deliver", D2["tx_deliver"]),
        ("Deal 2 · dispute", D2["tx_dispute"]),
        ("Deal 2 · judge", D2["tx_judge"]),
        ("Deal 2 · refund → buyer", "0xd6a23bf48d0429288d015f851c2125b74e9b034a7c5021dfb67d3022a271595f"),
    ]
    trs = "".join(
        f'<tr><td>{label}</td><td class="mono">{h[:18]}…{h[-8:]}</td></tr>'
        for label, h in rows
    )
    return page(
        "proof",
        f"""<div class="kicker">Shot 5 · Release / refund — everything on-chain</div>
<h1>Two deals, ten transactions, zero trust needed</h1>
<div class="panel"><table><tr><th>Step</th><th>Transaction hash</th></tr>
{trs}</table></div>
<p class="sub">Deal 1 <span class="pill green">RELEASED</span> &nbsp;·&nbsp; Deal 2
<span class="pill red">REFUNDED</span> &nbsp;·&nbsp; Contract 0x66d9…5337</p>""",
    )


SHOTS = [
    ("shot-1-overview", shot1()),
    ("shot-2-create-escrow", shot2()),
    ("shot-3-deliver-release", shot3()),
    ("shot-4-dispute-verdict", shot4()),
    ("shot-5-tx-hashes", shot5()),
]


def main() -> int:
    from weasyprint import HTML

    OUT.mkdir(parents=True, exist_ok=True)
    for name, html in SHOTS:
        html_path = OUT / f"_{name}.html"
        pdf_path = OUT / f"_{name}.pdf"
        png_path = OUT / f"{name}.png"
        html_path.write_text(html, encoding="utf-8")
        base = DEMO if name == "shot-1-overview" else OUT
        HTML(filename=str(html_path), base_url=str(base)).write_pdf(str(pdf_path))
        subprocess.run(
            ["pdftoppm", "-png", "-r", "96", "-f", "1", "-singlefile",
             str(pdf_path), str(OUT / name)],
            check=True,
        )
        print(f"{name}.png written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
