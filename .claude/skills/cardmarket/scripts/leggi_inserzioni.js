// Legge le inserzioni della pagina aperta (/Stock/Offers/<categoria>). Solo DOM: nessuna richiesta al sito, nessuna modifica.
(() => {
  const testo = (el) => (el?.textContent ?? "").replace(/\s+/g, " ").trim();
  const inserzioni = [...document.querySelectorAll(".article-row[id^='stockRow']")].map((riga) => {
    const titoli = [...riga.querySelectorAll(".product-attributes [title]")].map((e) => e.getAttribute("title"));
    const immagine = riga.querySelector(".col-thumbnail [data-bs-title]")?.getAttribute("data-bs-title") ?? "";
    return {
      idArticle: riga.id.replace("stockRow", ""),
      idProduct: Number(/\/(\d+)\/\d+\.(?:jpg|png|webp)/i.exec(immagine)?.[1]) || null,
      nome: testo(riga.querySelector(".col-seller a")),
      espansione: riga.querySelector(".product-attributes a[href*='/Expansions/']")?.getAttribute("title") ?? null,
      condizione: testo(riga.querySelector(".article-condition .badge")),
      foil: titoli.some((t) => /foil/i.test(t)),
      attributi: titoli,
      prezzo: testo(riga.querySelector(".price-container")),
      quantita: Number(testo(riga.querySelector(".amount-container .item-count"))) || null,
    };
  });
  return JSON.stringify({ url: location.href, righe: inserzioni.length, inserzioni });
})()
