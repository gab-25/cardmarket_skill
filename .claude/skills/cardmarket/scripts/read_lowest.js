// Lowest price asked by other sellers on the open product page, for each of the user's offers there. DOM only: no request, no change.
// Set ME to the username before running. One string per offer:
// condition|language|foil (Y, N)|user's price|lowest price of the others|seller
// Without a match, the lowest is ">N": the page lists by rising price and stops at N, so nothing equal costs less than N.
// Signed and altered copies of the others are ignored.
(() => {
  const ME = "USERNAME";
  const text = (el) => (el?.textContent ?? "").replace(/\s+/g, " ").trim();
  const title = (el) => el.getAttribute("data-bs-original-title") || el.getAttribute("title") || el.getAttribute("aria-label") || "";
  const languages = /^(English|French|German|Spanish|Italian|S-Chinese|Japanese|Portuguese|Russian|Korean|T-Chinese)$/;
  const rows = [...document.querySelectorAll(".article-row")].map((row) => {
    const icons = [...row.querySelectorAll(".product-attributes span")].map(title);
    const price = /[\d.]+,\d\d/.exec(text(row.querySelector(".price-container")))?.[0] ?? "";
    return {
      key: [text(row.querySelector(".article-condition .badge")), icons.find((t) => languages.test(t)) ?? "?", icons.some((t) => /foil/i.test(t)) ? "Y" : "N"].join("|"),
      price,
      value: Number(price.replaceAll(".", "").replace(",", ".")),
      seller: text(row.querySelector(".seller-name a")),
      special: icons.some((t) => /signed|altered/i.test(t)),
    };
  });
  if (!rows.length) throw new Error("No offers on the page: " + document.title);
  const others = rows.filter((r) => r.seller !== ME && !r.special && r.price).sort((a, b) => a.value - b.value);
  const last = others.at(-1)?.price ?? "none";
  return [...new Set(rows.filter((r) => r.seller === ME).map((mine) => {
    const lowest = others.find((r) => r.key === mine.key);
    return [mine.key, mine.price, lowest?.price ?? ">" + last, lowest?.seller ?? ""].join("|");
  }))];
})()
