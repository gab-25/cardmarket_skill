// Legge le inserzioni della pagina aperta (/Stock/Offers/<categoria>). Solo DOM: nessuna richiesta al sito, nessuna modifica.
// Una stringa per riga (il browser tronca le stringhe oltre 1000 caratteri), nel formato letto da prezzi.py:
// idArticle|idProduct|nome|espansione|condizione|lingua|foil (S, N, ? se illeggibile)|prezzo|quantità|altri attributi
(() => {
  const testo = (el) => (el?.textContent ?? "").replace(/\s+/g, " ").replaceAll("|", "/").trim();
  // Bootstrap sposta title in data-bs-original-title quando attiva i tooltip.
  const titolo = (el) => el?.getAttribute("data-bs-original-title") || el?.getAttribute("title") || el?.getAttribute("aria-label") || "";
  const lingue = /^(English|French|German|Spanish|Italian|S-Chinese|Japanese|Portuguese|Russian|Korean|T-Chinese)$/;
  return [...document.querySelectorAll(".article-row[id^='stockRow']")].map((riga) => {
    const attributi = riga.querySelector(".product-attributes");
    const espansione = titolo(attributi?.querySelector("a[href*='/Expansions/']"));
    const icone = [...(attributi?.querySelectorAll("span") ?? [])].map(titolo).filter(Boolean);
    const lingua = icone.find((t) => lingue.test(t)) ?? "";
    const foil = icone.some((t) => /foil/i.test(t)) ? "S" : lingua ? "N" : "?";
    const immagine = riga.querySelector(".col-thumbnail [data-bs-title]")?.getAttribute("data-bs-title") ?? "";
    return [
      riga.id.replace("stockRow", ""),
      /\/(\d+)\/\d+\.(?:jpg|png|webp)/i.exec(immagine)?.[1] ?? "",
      testo(riga.querySelector(".col-seller a")),
      espansione,
      testo(riga.querySelector(".article-condition .badge")),
      lingua,
      foil,
      testo(riga.querySelector(".price-container")),
      testo(riga.querySelector(".amount-container .item-count")),
      icone.filter((t) => t !== lingua && !/foil/i.test(t)).join(", "),
    ].join("|");
  });
})()
