// Reads the offers on the open page (/Stock/Offers/<category>). DOM only: no request to the site, no change.
// One string per row (the browser tool truncates strings over 1000 characters), in the format prices.py reads:
// idArticle|idProduct|name|expansion|condition|language|foil (Y, N, ? if unreadable)|price|quantity|other attributes
(() => {
  const text = (el) => (el?.textContent ?? "").replace(/\s+/g, " ").replaceAll("|", "/").trim();
  // Bootstrap moves title to data-bs-original-title when it activates the tooltips.
  const title = (el) => el?.getAttribute("data-bs-original-title") || el?.getAttribute("title") || el?.getAttribute("aria-label") || "";
  const languages = /^(English|French|German|Spanish|Italian|S-Chinese|Japanese|Portuguese|Russian|Korean|T-Chinese)$/;
  return [...document.querySelectorAll(".article-row[id^='stockRow']")].map((row) => {
    const attributes = row.querySelector(".product-attributes");
    const icons = [...(attributes?.querySelectorAll("span") ?? [])].map(title).filter(Boolean);
    const language = icons.find((t) => languages.test(t)) ?? "";
    // Without a readable language the icons cannot be trusted, so a missing foil icon proves nothing.
    const foil = icons.some((t) => /foil/i.test(t)) ? "Y" : language ? "N" : "?";
    const image = row.querySelector(".col-thumbnail [data-bs-title]")?.getAttribute("data-bs-title") ?? "";
    return [
      row.id.replace("stockRow", ""),
      /\/(\d+)\/\d+\.(?:jpg|png|webp)/i.exec(image)?.[1] ?? "",
      text(row.querySelector(".col-seller a")),
      title(attributes?.querySelector("a[href*='/Expansions/']")),
      text(row.querySelector(".article-condition .badge")),
      language,
      foil,
      text(row.querySelector(".price-container")),
      text(row.querySelector(".amount-container .item-count")),
      icons.filter((t) => t !== language && !/foil/i.test(t)).join(", "),
    ].join("|");
  });
})()
