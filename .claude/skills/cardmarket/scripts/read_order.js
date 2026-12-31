// Reads the order on the open page (/Orders/<id>). DOM only: no request to the site, no change.
(() => {
  const text = (el) => (el?.textContent ?? "").replace(/\s+/g, " ").trim();
  const title = (el) => el.getAttribute("data-bs-original-title") || el.getAttribute("title") || el.getAttribute("aria-label") || "";
  const conditions = { 1: "MT", 2: "NM", 3: "EX", 4: "GD", 5: "LP", 6: "PL", 7: "PO" };
  const languages = { 1: "EN", 2: "FR", 3: "DE", 4: "ES", 5: "IT", 6: "ZHS", 7: "JP", 8: "PT", 9: "RU", 10: "KO", 11: "ZHT" };
  const address = document.querySelector("#ShippingAddress");
  return {
    buyer: text(document.querySelector("#SellerBuyerInfo a[href*='/Users/']")),
    status: [...document.querySelectorAll("#Timeline .timeline-box")].map((box) => {
      const parts = [...box.querySelectorAll("span")].map(text);
      return parts.length ? [text(box.firstElementChild), ...parts].join(" ") : text(box);
    }),
    shipping: text(document.querySelector("#collapsibleOtherInfo dd > span:not(.text-muted)")),
    address: address && [".Name", ".Extra", ".Street", ".City", ".Country"].map((c) => text(address.querySelector(c))).filter(Boolean),
    total: document.querySelector(".summary[data-total-price]")?.dataset.totalPrice ?? null,
    articles: [...document.querySelectorAll("table.product-table tbody tr[data-article-id]")].map((r) => ({
      quantity: Number(r.dataset.amount),
      name: r.dataset.name,
      expansion: r.dataset.expansionName,
      number: r.dataset.number,
      condition: conditions[r.dataset.condition] ?? r.dataset.condition,
      language: languages[r.dataset.language] ?? r.dataset.language,
      foil: [...r.querySelectorAll(".info *")].some((e) => /foil/i.test(title(e))),
      price: r.dataset.price,
      comment: r.dataset.comment || null,
    })),
    trackingForm: !!document.querySelector("input[name='trackingNumber']"),
  };
})()
