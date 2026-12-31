# cardmarket_skill

Skill di Claude Code per gestire le vendite su [Cardmarket](https://www.cardmarket.com) dal tuo Chrome, con l'estensione Claude in Chrome: ordini, inserzioni, prezzi e messaggi.

## Uso

Apri Chrome con l'estensione Claude in Chrome collegata e accedi a Cardmarket. Poi apri questa cartella in Claude Code: la skill `cardmarket` si carica da sola. Chiedi a parole, oppure scrivi `/cardmarket`.

- "Quali ordini devo spedire?"
- "Allinea al trend i prezzi della prima pagina delle mie inserzioni"
- "Metti in vendita 2 Counterspell di Dominaria Remastered, italiano, EX"

Login e verifiche di Cloudflare li completi tu in Chrome. Ogni modifica richiede la tua conferma.

## Limiti

- Cloudflare blocca la lettura di molte pagine di seguito: la skill è per lavori mirati, non per scorrere tutto il magazzino.
- I prezzi vengono dal listino pubblico di Cardmarket, solo Magic. Il trend non distingue condizione e lingua.
- Controlla le condizioni d'uso di Cardmarket sull'automazione prima di usarla sul tuo account.

## File

- `.claude/skills/cardmarket/SKILL.md`: istruzioni
- `.claude/skills/cardmarket/pagine.md`: URL e struttura delle pagine
- `.claude/skills/cardmarket/scripts/`: lettura delle pagine e calcolo dei prezzi
- `tests/`: `python3 -m unittest discover tests`
