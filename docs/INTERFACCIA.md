# Interfaccia: neon gotico

Le lettere gotiche dicono "souls", l'insegna al neon dice "supermercato". Fondo quasi nero, un rosso solo, scena 3D sempre in vista.

## Regole
- **Caratteri.** Grenze Gotisch per titoli, nomi, numeri grandi e pulsanti principali. Instrument Sans per descrizioni, dialoghi, valori e impostazioni. Il gotico non scende sotto i 17 punti. Caveat solo per la firma sul contratto. Barlow Condensed solo nei cartelli del mondo.
- **Neon** (`--neon`): solo un titolo per schermata, piu' luogo e vittoria. Mai su testo che cambia a ogni fotogramma.
- **Pulsante principale** (`.pi`): due filetti accesi e rosso al centro. Uno per schermata. Gli altri sono solo testo (`.tx`).
- **Elenchi:** nome a sinistra, valore a destra, un filetto tra le righe. La riga scelta si accende di rosso e ha una barretta a sinistra.
- **Colori:** `--b` crema, `--g` crema smorzato, `--r` rosso Eterna, `--h` bordo acceso, `--n` fondo.
- **Tocco:** almeno 44 punti. Margini sicuri del telefono con `--sl --sr --st --sb`.
- **Movimento:** l'insegna del titolo si accende una volta sola; con il movimento ridotto resta ferma.

## Scena dietro ai menu
`posa()` in `src/main.js` muove la camera: davanti al personaggio alla timbratrice, su chi parla nei dialoghi. Nei menu l'obiettivo si decentra, il personaggio resta a sinistra e l'elenco va a destra. Chi calcola cosa e' in campo (`vista.js`, `schiere.js`, `atmosfera.js`) tiene conto dello spostamento.

## Prove
- `node tools/test/vetrina.cjs prefisso 844x390 tocco` con `CONTROLLI=1`: tutte le schermate senza mondo 3D.
- `node tools/test/menu.cjs`: frecce, Tab, gamepad, cursori.
- `node tools/test/inquadrature.cjs prefisso`: timbratrici e dialoghi nel gioco vero.

## Licenze
Icone Phosphor (MIT). Grenze Gotisch, Instrument Sans, Barlow Condensed e Caveat (SIL Open Font License 1.1).
