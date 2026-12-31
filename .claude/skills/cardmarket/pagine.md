# Pagine di Cardmarket

Base: `https://www.cardmarket.com/en/Magic`. Dati ripresi da `mtg_ledger`, verificati sul sito tra il 2026-11-26 e il 2026-12-11, salvo dove è scritto "da verificare".

## URL

| Pagina | Percorso dopo la base |
|---|---|
| Inserzioni, per categoria | `/Stock/Offers` |
| Inserzioni singole, pagina N | `/Stock/Offers/Singles?site=N` |
| Ordini pagati, da spedire | `/Orders/Sales/Paid?site=N` |
| Ordini spediti | `/Orders/Sales/Sent?site=N` |
| Un ordine | `/Orders/<id>` |
| Movimenti di un ordine (commissioni) | `/Account/Transactions/Details?referenceId=<id>` |
| Prodotto da idProduct | `/Products?idProduct=<idProduct>` |
| Ricerca carta (30 per pagina) | `/Products/Search?searchString=<nome>&mode=list&site=N` |
| Messaggi | da verificare: aprila dal menu in alto |

## Inserzioni

- Ogni riga ha id `stockRow<idArticle>`. L'`idProduct` si ricava solo dall'immagine: lo fa `leggi_inserzioni.js`.
- "Edit" apre la finestra di modifica nella stessa pagina. I campi della finestra sono da verificare.
- I pulsanti "Remove article(s)" e "List article(s)" tolgono e aggiungono le copie indicate nel campo quantità accanto.
- Le righe per pagina sono da verificare: contale sulla prima pagina prima di stimare quante ne servono.
- Filtro delle inserzioni: pulsante nella pagina della categoria, apre una finestra (campi da verificare). Serve per arrivare a poche carte senza sfogliare le pagine.
- Foil: icona con titolo "Foil" (da verificare). Al primo uso confronta una carta foil nota con l'output dello script.

## Ricerca e modulo di vendita

- Ogni risultato ha id `productRow<idProduct>`, con nome, espansione, rarità e numero. Per leggerli dalla pagina aperta:

```js
JSON.stringify([...document.querySelectorAll("[id^='productRow']")].map((r) => ({
  idProduct: Number(r.id.replace("productRow", "")),
  nome: r.querySelector("[data-testid='name'] a")?.textContent.trim(),
  espansione: r.querySelector("[data-testid='expansion'] a[title]")?.title,
  numero: r.querySelector("[data-testid='collector_number']")?.textContent.trim(),
})))
```

- Una ricerca con un solo risultato può portare direttamente alla pagina del prodotto (da verificare).
- La pagina del prodotto contiene il modulo di vendita `form#ListProductForm`. Dopo l'invio compare "Your item(s) have been listed!" oppure un avviso di errore.

## Ordine

- `#Timeline`: "Unpaid:", "Paid:", "Sent:" con data; un passo non raggiunto è "Not yet sent", "Not yet arrived".
- Totale, valore e spedizione sono nel riepilogo; la commissione solo nei movimenti.
- Modulo del codice di tracking e pulsante "Mark as sent": da verificare. Il codice va salvato prima di segnare la spedizione.

## Codici

| Condizione | Codice |
|---|---|
| Mint | MT |
| Near Mint | NM |
| Excellent | EX |
| Good | GD |
| Light Played | LP |
| Played | PL |
| Poor | PO |

Lingue nelle inserzioni: English, French, German, Spanish, Italian, S-Chinese, Japanese, Portuguese, Russian, Korean, T-Chinese.
