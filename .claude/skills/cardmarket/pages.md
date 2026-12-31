# Cardmarket pages

Base: `https://www.cardmarket.com/en/Magic`. Checked on the site between 2026-11-26 and 2026-12-31, except where marked "unverified".

## URLs

| Page | Path after the base |
|---|---|
| Offers, by category | `/Stock/Offers` |
| Singles offers, page N | `/Stock/Offers/Singles?site=N` |
| Paid orders, to ship | `/Orders/Sales/Paid?site=N` |
| Sent orders | `/Orders/Sales/Sent?site=N` |
| One order | `/Orders/<id>` |
| Account movements of an order (commission) | `/Account/Transactions/Details?referenceId=<id>` |
| Product from idProduct | `/Products?idProduct=<idProduct>` |
| Offers of one card, filtered | `/Products/Singles/<Expansion>/<Card>?language=<id>,<id>&minCondition=<n>&isFoil=<Y or N>` |
| Card search (30 per page) | `/Products/Search?searchString=<name>&mode=list&site=N` |
| Messages | unverified: open it from the top menu |

## Offers

- Each row has the id `stockRow<idArticle>`. The `idProduct` comes only from the image: `read_offers.js` extracts it.
- 20 rows per page; "N Hits" and "Page 1 of N" at the top.
- After loading, the site moves icon titles from `title` to `data-bs-original-title`: read both.
- "Edit" opens a dialog on the same page: `condition`, `idLanguage`, `isFoil`, `isSigned`, `isAltered`, `comments`, `price` (decimal point, `5.02`), `editAmount` ("Quantity": the copies the change applies to; by default all the copies in the row). "Edit article" saves without reloading: "Your request was executed successfully" appears and the row shows the new price, but may move to another place in the list.
- "Remove article(s)" and "List article(s)" remove and add the copies written in the quantity field next to them (default 1). Removing works at once, without a confirmation; at zero copies the row disappears and the rows below move up: check the row's id before every click.
- The filter works from the URL, for example `/Stock/Offers/Singles?name=Anthropological+Mission`. Parameters: `name`, `idExpansion`, `idLanguage` (1 English, 2 French, 3 German, 4 Spanish, 5 Italian), `condition`, `minPrice`, `maxPrice`, `isFoil` (`Y`, `N`), `idRarity`, `sortBy` (`price_asc`, `price_desc`, `name_asc`, `name_desc`). Tried: `name`, `maxPrice` (decimal point, `0.19`) and `sortBy=name_asc`.
- Foil: icon titled "Foil" (unverified). The first time, compare a card known to be foil with the script's output.

## Offers of one card

- The page lists the user's own offers first, then about 50 offers by rising price; "Show more results" loads others.
- In the address, names lose apostrophes and use hyphens: `Urzas-Legacy/Mother-of-Runes`; versions end in `-V1`: `Star-Trek-Extras/Live-Long-and-Prosper-V1`. `/Products?idProduct=<idProduct>` leads there, without filters.
- `language`: 1 English, 2 French, 3 German, 4 Spanish, 5 Italian, 7 Japanese, 8 Portuguese. `minCondition`: 1 MT, 2 NM, 3 EX, 4 GD, 5 LP, 6 PL, 7 PO; it also keeps the better conditions. `isFoil`: `Y` or `N`.

## Search and sell form

- Each result has the id `productRow<idProduct>`, with name, expansion, rarity and number. To read them from the open page:

```js
[...document.querySelectorAll("[id^='productRow']")].map((r) => {
  const expansion = r.querySelector("[data-testid='expansion'] a");
  return [
    r.id.replace("productRow", ""),
    r.querySelector("[data-testid='name'] a")?.textContent.trim(),
    expansion?.getAttribute("data-bs-original-title") || expansion?.getAttribute("title") || expansion?.getAttribute("aria-label"),
    r.querySelector("[data-testid='collector_number']")?.textContent.trim(),
  ].join("|");
})
```

- A search with a single result may lead straight to the product page (unverified).
- The product page holds the sell form `form#ListProductForm`. After submitting, "Your item(s) have been listed!" or an error message appears.

## Order

- The list tabs show how many orders there are: Unpaid, Paid, Sent, Arrived.
- `#Timeline`: "Unpaid:", "Paid:", "Sent:" with a date; a step not reached yet reads "Not yet sent", "Not yet arrived".
- Total, article value and shipping are in the summary; the commission is only in the account movements.
- Tracking code: section "Shipping Method & Tracking Code", field `trackingNumber`, button "Provide Tracking Number"; seen on an order already sent. Save the code before marking the order as sent.
- "Contact <buyer>" opens the messages (unverified). "Refund" moves money: do not use it.
- Button that marks the shipment ("Mark as sent"): unverified.

## Codes

| Condition | Code |
|---|---|
| Mint | MT |
| Near Mint | NM |
| Excellent | EX |
| Good | GD |
| Light Played | LP |
| Played | PL |
| Poor | PO |

Languages in the offers: English, French, German, Spanish, Italian, S-Chinese, Japanese, Portuguese, Russian, Korean, T-Chinese.
