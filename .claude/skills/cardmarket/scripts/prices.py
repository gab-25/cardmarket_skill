#!/usr/bin/env python3
"""Proposed prices from Cardmarket's public price guide (Magic).

  prices.py download [--force]     download the guide into .cache/ (reused for 24 hours)
  prices.py propose [file]         read the output of read_offers.js (file or stdin) and print the table
  prices.py trend ID [--foil]      trend of one product

Standard library only. Never opens www.cardmarket.com.
"""
import argparse
import json
import re
import sys
import time
import urllib.request
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

URL = "https://downloads.s3.cardmarket.com/productCatalog/priceGuide/price_guide_1.json"
ROOT = Path(__file__).resolve().parents[4]
GUIDE = ROOT / ".cache" / "price_guide_1.json"
MAX_AGE = 24 * 3600
CENT = Decimal("0.01")
FIELDS = ("idArticle", "idProduct", "name", "expansion", "condition", "language", "foil", "price", "quantity", "other")


def money(text):
    """'1.234,50 €' -> Decimal('1234.50'); None when there is no number."""
    raw = re.sub(r"[^\d.,]", "", str(text))
    if not re.search(r"\d", raw):
        return None
    sep = max(raw.rfind(","), raw.rfind("."))
    if sep >= 0 and len(raw) - sep - 1 <= 2:
        whole, decimals = re.sub(r"[.,]", "", raw[:sep]), raw[sep + 1:]
        return Decimal(f"{whole or 0}.{decimals or 0}").quantize(CENT)
    return Decimal(re.sub(r"[.,]", "", raw)).quantize(CENT)


def parse(text):
    """The rows of read_offers.js, as a JSON array or one per line."""
    text = text.strip()
    rows = json.loads(text) if text.startswith("[") else [r for r in text.splitlines() if r.strip()]
    offers = []
    for row in rows:
        values = row.split("|")
        if len(values) != len(FIELDS):
            sys.exit(f"Invalid row ({len(values)} fields instead of {len(FIELDS)}): {row}")
        offer = dict(zip(FIELDS, values))
        offer["idProduct"] = int(offer["idProduct"]) if offer["idProduct"] else None
        offers.append(offer)
    return offers


def download(force=False):
    if not force and GUIDE.exists() and time.time() - GUIDE.stat().st_mtime < MAX_AGE:
        return
    GUIDE.parent.mkdir(parents=True, exist_ok=True)
    partial = GUIDE.with_suffix(".partial")
    with urllib.request.urlopen(URL, timeout=120) as response:
        partial.write_bytes(response.read())
    json.loads(partial.read_bytes())["priceGuides"]  # a broken file never replaces the good one
    partial.replace(GUIDE)


def propose(offer, guide, minimum, threshold, gap):
    """(current price, proposed price or None, note) for one offer."""
    current = money(offer["price"])
    if offer["foil"] not in ("Y", "N"):
        return current, None, "foil unreadable"
    entry = guide.get(offer["idProduct"])
    if entry is None:
        return current, None, "not in the guide"
    trend = Decimal(str(entry.get("trend-foil" if offer["foil"] == "Y" else "trend") or 0)).quantize(CENT, ROUND_HALF_UP)
    if trend <= 0:
        return current, None, "no trend"
    new = max(trend, minimum)
    if current is None:
        return None, new, "current price unreadable"
    if new == current:
        return current, new, "unchanged"
    if current == 0:
        return current, new, "CHECK"
    change = (new - current) / current * 100
    far = abs(change) > threshold and abs(new - current) >= gap
    return current, new, f"{change:+.0f}%" + (" CHECK" if far or offer["other"] else "")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="command", required=True)
    d = sub.add_parser("download")
    d.add_argument("--force", action="store_true")
    r = sub.add_parser("propose")
    r.add_argument("file", nargs="?")
    r.add_argument("--minimum", type=Decimal, default=Decimal("0.05"), help="lowest price in euros (0.05)")
    r.add_argument("--threshold", type=Decimal, default=Decimal(30), help="%% change above which to flag (30)")
    r.add_argument("--gap", type=Decimal, default=Decimal("0.20"), help="smallest difference in euros to flag (0.20)")
    t = sub.add_parser("trend")
    t.add_argument("id_product", type=int)
    t.add_argument("--foil", action="store_true")
    a = p.parse_args(argv)

    if a.command == "download":
        download(a.force)
        print(f"Guide of {json.loads(GUIDE.read_bytes())['createdAt']}: {GUIDE}")
        return
    if not GUIDE.exists():
        sys.exit("No price guide: run `prices.py download` first.")
    data = json.loads(GUIDE.read_bytes())
    guide = {e["idProduct"]: e for e in data["priceGuides"] if e.get("idProduct")}
    if a.command == "trend":
        entry = guide.get(a.id_product)
        value = entry and entry.get("trend-foil" if a.foil else "trend")
        print(f"Guide of {data['createdAt']}: " + (f"{value:.2f} €" if value else "no trend"))
        return
    offers = parse(Path(a.file).read_text() if a.file else sys.stdin.read())
    print(f"Guide of {data['createdAt']}\n")
    print("| idArticle | Card | Expansion | Cond. | Language | Foil | Qty | Current | Proposed | Note |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for o in offers:
        current, new, note = propose(o, guide, a.minimum, a.threshold, a.gap)
        cells = [o["idArticle"], o["name"], o["expansion"] or "?", o["condition"], o["language"],
                 {"Y": "yes", "N": "no"}.get(o["foil"], "?"), o["quantity"],
                 "?" if current is None else current, "—" if new is None else new,
                 note + (f" ({o['other']})" if o["other"] else "")]
        print("| " + " | ".join(map(str, cells)) + " |")


if __name__ == "__main__":
    main()
