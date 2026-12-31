// Legge l'ordine della pagina aperta (/Orders/<id>). Solo DOM: nessuna richiesta al sito, nessuna modifica.
(() => {
  const testo = (el) => (el?.textContent ?? "").replace(/\s+/g, " ").trim();
  const titolo = (el) => el.getAttribute("data-bs-original-title") || el.getAttribute("title") || el.getAttribute("aria-label") || "";
  const condizioni = { 1: "MT", 2: "NM", 3: "EX", 4: "GD", 5: "LP", 6: "PL", 7: "PO" };
  const lingue = { 1: "EN", 2: "FR", 3: "DE", 4: "ES", 5: "IT", 6: "ZHS", 7: "JP", 8: "PT", 9: "RU", 10: "KO", 11: "ZHT" };
  const indirizzo = document.querySelector("#ShippingAddress");
  const riepilogo = document.querySelector(".summary[data-total-price]");
  return {
    acquirente: testo(document.querySelector("#SellerBuyerInfo a[href*='/Users/']")),
    stato: [...document.querySelectorAll("#Timeline .timeline-box")].map((b) => {
      const parti = [...b.querySelectorAll("span")].map(testo);
      return parti.length ? [testo(b.firstElementChild), ...parti].join(" ") : testo(b);
    }),
    spedizione: testo(document.querySelector("#collapsibleOtherInfo dd > span:not(.text-muted)")),
    indirizzo: indirizzo && [".Name", ".Extra", ".Street", ".City", ".Country"].map((c) => testo(indirizzo.querySelector(c))).filter(Boolean),
    totale: riepilogo?.dataset.totalPrice ?? null,
    articoli: [...document.querySelectorAll("table.product-table tbody tr[data-article-id]")].map((r) => ({
      quantita: Number(r.dataset.amount),
      nome: r.dataset.name,
      espansione: r.dataset.expansionName,
      numero: r.dataset.number,
      condizione: condizioni[r.dataset.condition] ?? r.dataset.condition,
      lingua: lingue[r.dataset.language] ?? r.dataset.language,
      foil: [...r.querySelectorAll(".info *")].some((e) => /foil/i.test(titolo(e))),
      prezzo: r.dataset.price,
      commento: r.dataset.comment || null,
    })),
    moduloTracking: !!document.querySelector("input[name='trackingNumber']"),
  };
})()
