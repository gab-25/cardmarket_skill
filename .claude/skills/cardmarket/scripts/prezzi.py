#!/usr/bin/env python3
"""Prezzi proposti dal listino pubblico di Cardmarket (Magic).

  prezzi.py scarica [--forza]      scarica il listino in .cache/ (riusato per 24 ore)
  prezzi.py proponi [file.json]    legge l'output di leggi_inserzioni.js (file o stdin) e stampa la tabella
  prezzi.py trend ID [--foil]      trend di un prodotto

Usa solo la libreria standard. Non apre mai www.cardmarket.com.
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
RADICE = Path(__file__).resolve().parents[4]
LISTINO = RADICE / ".cache" / "price_guide_1.json"
DURATA = 24 * 3600
CENT = Decimal("0.01")


def denaro(testo):
    """'1.234,50 €' -> Decimal('1234.50'); None se non c'è un numero."""
    grezzo = re.sub(r"[^\d.,]", "", str(testo))
    if not re.search(r"\d", grezzo):
        return None
    sep = max(grezzo.rfind(","), grezzo.rfind("."))
    if sep >= 0 and len(grezzo) - sep - 1 <= 2:
        intero, decimali = re.sub(r"[.,]", "", grezzo[:sep]), grezzo[sep + 1:]
        return Decimal(f"{intero or 0}.{decimali or 0}").quantize(CENT)
    return Decimal(re.sub(r"[.,]", "", grezzo)).quantize(CENT)


def scarica(forza=False):
    if not forza and LISTINO.exists() and time.time() - LISTINO.stat().st_mtime < DURATA:
        return
    LISTINO.parent.mkdir(parents=True, exist_ok=True)
    parziale = LISTINO.with_suffix(".parziale")
    with urllib.request.urlopen(URL, timeout=120) as risposta:
        parziale.write_bytes(risposta.read())
    json.loads(parziale.read_bytes())["priceGuides"]  # un file rotto non sostituisce quello buono
    parziale.replace(LISTINO)


def proposta(inserzione, listino, minimo, soglia):
    """(prezzo attuale, prezzo proposto o None, nota) di una inserzione."""
    attuale = denaro(inserzione["prezzo"])
    voce = listino.get(inserzione["idProduct"])
    if voce is None:
        return attuale, None, "non nel listino"
    trend = voce.get("trend-foil" if inserzione["foil"] else "trend")
    if not trend or Decimal(str(trend)).quantize(CENT, ROUND_HALF_UP) <= 0:
        return attuale, None, "senza trend"
    nuovo = max(Decimal(str(trend)).quantize(CENT, ROUND_HALF_UP), minimo)
    if attuale is None:
        return None, nuovo, "prezzo attuale illeggibile"
    if nuovo == attuale:
        return attuale, nuovo, "invariato"
    if attuale == 0:
        return attuale, nuovo, "CONTROLLARE"
    variazione = (nuovo - attuale) / attuale * 100
    return attuale, nuovo, f"{variazione:+.0f}%" + (" CONTROLLARE" if abs(variazione) > soglia else "")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="comando", required=True)
    s = sub.add_parser("scarica")
    s.add_argument("--forza", action="store_true")
    r = sub.add_parser("proponi")
    r.add_argument("file", nargs="?")
    r.add_argument("--minimo", type=Decimal, default=Decimal("0.02"), help="prezzo minimo in euro (0.02)")
    r.add_argument("--soglia", type=Decimal, default=Decimal(30), help="variazione %% oltre cui segnalare (30)")
    t = sub.add_parser("trend")
    t.add_argument("id_product", type=int)
    t.add_argument("--foil", action="store_true")
    a = p.parse_args(argv)

    if a.comando == "scarica":
        scarica(a.forza)
        print(f"Listino del {json.loads(LISTINO.read_bytes())['createdAt']}: {LISTINO}")
        return
    if not LISTINO.exists():
        sys.exit("Listino assente: esegui prima `prezzi.py scarica`.")
    dati = json.loads(LISTINO.read_bytes())
    listino = {v["idProduct"]: v for v in dati["priceGuides"] if v.get("idProduct")}
    if a.comando == "trend":
        voce = listino.get(a.id_product)
        valore = voce and voce.get("trend-foil" if a.foil else "trend")
        print(f"Listino del {dati['createdAt']}: " + (f"{valore:.2f} €" if valore else "nessun trend"))
        return
    letto = json.loads(Path(a.file).read_text() if a.file else sys.stdin.read())
    print(f"Listino del {dati['createdAt']}\n")
    print("| idArticle | Carta | Espansione | Cond. | Foil | Q.tà | Attuale | Proposto | Nota |")
    print("|---|---|---|---|---|---|---|---|---|")
    for i in letto["inserzioni"]:
        attuale, nuovo, nota = proposta(i, listino, a.minimo, a.soglia)
        print(f"| {i['idArticle']} | {i['nome']} | {i['espansione'] or '?'} | {i['condizione']} | "
              f"{'sì' if i['foil'] else 'no'} | {i['quantita']} | {attuale if attuale is not None else '?'} | "
              f"{nuovo if nuovo is not None else '—'} | {nota} |")


if __name__ == "__main__":
    main()
