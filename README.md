# cardmarket_skill

A Claude Code skill to manage your sales on [Cardmarket](https://www.cardmarket.com) from your own Chrome, with the Claude in Chrome extension: orders, offers, prices and messages.

## Usage

Open Chrome with the Claude in Chrome extension connected and log in to Cardmarket. Then open this folder in Claude Code: the `cardmarket` skill loads by itself. Ask in plain words, or type `/cardmarket`.

- "Which orders do I have to ship?"
- "Align the prices on the first page of my offers with the trend"
- "List 2 Counterspell from Dominaria Remastered, Italian, EX"

You complete the login and any Cloudflare check in Chrome. Every change needs your confirmation.

## Limits

- Cloudflare blocks reading many pages in a row: the skill is for targeted work, not for going through a whole stock.
- Prices come from Cardmarket's public price guide, Magic only. The trend ignores condition and language.
- Check Cardmarket's terms on automation before using it on your account.

## Files

- `.claude/skills/cardmarket/SKILL.md`: instructions
- `.claude/skills/cardmarket/pages.md`: URLs and page structure
- `.claude/skills/cardmarket/scripts/`: page readers and price calculation
- `tests/`: `python3 -m unittest discover tests`
