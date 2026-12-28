# Market Souls: interfaccia

Una sola idea: **tutto ciò che si legge è un'etichetta del negozio**. Il titolo è un volantino, i menu sono scaffali, la vita è un codice a barre, le spille sono bollini.

## Regole

**Colori.** Ognuno ha un compito, e non ne ha altri.

| Variabile | Colore | Compito |
|---|---|---|
| `--giallo` | giallo offerta | ciò che si può fare o si sta usando |
| `--rosso` | rosso Eterna | l'azienda, e la salute |
| `--bianco` | carta | etichette normali |
| `--ink` | inchiostro | testo, e il pulsante principale sul giallo |
| `--notte` | corsia spenta | sfondo dei menu |
| `--rail` | bordo scaffale | la riga sotto ogni etichetta |

**Caratteri.** `--d` (Bodoni Moda) per titoli e numeri; `--f` (Barlow Condensed) per tutto il resto; Caveat solo per la firma sul contratto.

**Misure.** I menu usano `em` a partire da `--e`, che segue lo schermo. Lo schermo di gioco usa `--p`, i comandi a tocco `--u`. Le zone sicure del telefono sono `--sl --sr --st --sb`: niente di utile ci finisce sotto. Con il telefono in verticale la pagina è girata, quindi si usano `--vw` e `--vh`, mai `vw` e `vh`.

**Menu.** Colonna gialla a sinistra: dove sei, quanto hai, le azioni. Scaffale scuro a destra: le cose tra cui scegliere. Si aprono con `UI.open`.

**Leggibilità.** Testo 4,5:1, numeri e titoli grandi 3:1. Lo stato non è mai detto solo dal colore: c'è sempre una parola, un segno o un vuoto.

**Dito.** Niente sotto i 44 punti. Quello che ora non si può usare si spegne.

**Senza mouse.** Ogni voce si raggiunge con le frecce, con Tab e con il gamepad; aprendo un menu il fuoco è sulla prima voce, e ridisegnando resta dov'era.

**Movimento.** Breve, e assente se il telefono chiede meno animazioni. Il foglio del contratto non si sposta: la tastiera ne misura la posizione appena si apre.

## File

| File | Cosa fa |
|---|---|
| `src/ui.js` | schermate, barre, menu, movimento tra le voci |
| `src/barre.js` | codici a barre veri (Code 128) e bollini |
| `src/style.css` | tutto l'aspetto |
| `index.html` | struttura fissa e icone |
| `assets/ui/` | ritagli delle armi e ritratti, prodotti da `tools/ritagli.py` a partire dai modelli del gioco |

## Prove

Le prime due richiedono `npm run dev -- --port 5199`.

- `node tools/test/vetrina.cjs prefisso 844x390 tocco`: fotografa ogni schermata senza caricare il mondo, circa 30 secondi. Con `CONTROLLI=1` segnala testi tagliati, scorrimenti e bersagli piccoli; con `SICURA=47,0,47,21` simula la tacca del telefono; `verticale` al posto di `tocco` gira la pagina.
- `node tools/test/menu.cjs`: frecce, Tab, gamepad e cursori, su computer e telefono, dritto e sdraiato.
- `node tools/test/schermate.cjs prefisso 844x390 tocco [nomi]`: le stesse schermate nel gioco vero.

Dopo aver modificato i sorgenti, riavviare il server prima di `npm run prova`: Vite può servire due copie dello stesso modulo, e la prova premerebbe i tasti in quella sbagliata.
