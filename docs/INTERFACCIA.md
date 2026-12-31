# Interfaccia: supermercato 1978

La catena Eterna ha smesso di aggiornarsi nel 1978, e l'interfaccia con lei. Un nastro a quattro colori attraversa tutte le schermate sopra la scena 3D vera: allegro, consumato, fuori tempo.

## Regole
- **Nastro** (`--nastro`): crema, arancio, rosso, bordeaux, sempre in quest'ordine e a fasce uguali. Dove gira, l'ordine segue la curva: bordeaux all'interno, crema all'esterno. Mai sotto un testo.
- **Dove sta:** titolo (avanza col caricamento, poi curva), bordo dei menu, barra del boss, nome del luogo, dialoghi, vittoria, angolo della storia. La morte non ce l'ha.
- **Caratteri.** Unbounded per titoli, nomi dei boss, ore e pulsanti principali. Instrument Sans per tutto il resto, comprese le righe dei menu. Caveat solo per la firma sul contratto. Barlow Condensed solo nei cartelli del mondo.
- **Colori:** `--n` marrone di fondo, `--b` e `--g` crema per i testi, `--c1`…`--c4` le fasce, `--r` rosso un po' piu' scuro per i fondi con testo bianco.
- **Pulsante principale** (`.pi`): pillola crema con scritta bordeaux, uno per schermata. Gli altri sono solo testo (`.tx`).
- **Elenchi:** nome a sinistra, valore a destra, niente righe. La voce scelta diventa una pillola rossa.
- **Oggetti trovati**: figura vera dell'oggetto (`assets/ui/o_*.webp`), mai un'icona. Ciò che si trova una volta sola ha figura grande, nome e a cosa serve; resta grande solo l'ultimo.
- **Cose attive** (attacco, spille appuntate): disco rosso con anello arancio e anello crema.
- **Tocco:** almeno 44 punti. Margini sicuri del telefono con `--sl --sr --st --sb`.
- **Movimento:** una volta sola, all'apertura. Con il movimento ridotto le cose compaiono gia' al loro posto.

- **Comandi:** un solo pulsante d'attacco. Un tocco colpisce, tenerlo premuto per un quarto di secondo trasforma il colpo in pesante. Lo stesso vale per mouse, tastiera (J) e gamepad.
- **Annunci del negozio:** solo voce, mai testo sullo schermo.

## Equipaggiamento
`corredo()` in `src/ui.js`, dalla timbratrice e dalla pausa. Quattro voci (arma, scudo, armatura, spille), sotto le cose possedute, in fondo nome, frase e numeri. Mentre si sceglie, frecce verdi e rosse confrontano con ciò che si porta; il personaggio in scena si cambia subito. Un pallino crema segna le cose mai guardate (`S.nuovi`). Niente si indossa da solo, nemmeno le spille: massimo tre. Le figure si rifanno con `node tools/test/ritratti_corredo.cjs cartella` e `python tools/ritagli.py cartella`.

## Chi timbra?
`titolo()` in `src/main.js` e `turni()` in `src/ui.js`. Un cartellino per dipendente, il più recente per primo; toccarlo riprende il turno, "Cancella" chiede conferma sul posto (la pagina pubblicata non mostra finestre del browser). "Nuovo dipendente" non tocca mai gli altri. In basso si legge dove finiscono i salvataggi.

Muro, rastrelliera, cartoncino e fototessera (`assets/ui/t_*.webp`) vengono da immagini generate, preparate da `tools/cartellini.py`: la rastrelliera si ripete in orizzontale e scorre con i cartellini, il cartoncino ha i fori passanti. Prova: `node tools/test/salvataggi.cjs pagina`.

## Immagini generate
`tools/grafiche.py CARTELLA` prepara tutto in una volta: le 32 figure dei prodotti (`assets/sup/prodotti.webp`, composte sulle etichette da `src/etichette.js`), i manifesti, il volantino, l'intonaco dei muri, la scrivania e il foglio del contratto. Figure nuove: stesso foglio 4x4 su magenta puro, stesso ordine di `FIGURE`. Se un'immagine non arriva, l'etichetta resta senza figura e il manifesto con il solo titolo: il gioco parte lo stesso.

## Scena dietro ai menu
`posa()` in `src/main.js` muove la camera: davanti al personaggio alla timbratrice, su chi parla nei dialoghi. Nei menu l'obiettivo si decentra, il personaggio resta a sinistra e l'elenco va a destra. Chi calcola cosa e' in campo (`vista.js`, `schiere.js`, `atmosfera.js`) tiene conto dello spostamento.

## Prove
- `node tools/test/vetrina.cjs prefisso 844x390 tocco` con `CONTROLLI=1`: tutte le schermate senza mondo 3D.
- `node tools/test/menu.cjs`: frecce, Tab, gamepad, cursori.
- `node tools/test/corredo.cjs prefisso 844x390`: equipaggiamento nel gioco vero, e attacco leggero o pesante secondo quanto si preme.
- `node tools/test/salvataggi.cjs dati|ripresa|boss|rete`: salvataggi, ripresa esatta, cartellini, avvio con la rete cattiva.
- `node tools/test/inquadrature.cjs prefisso`: timbratrici e dialoghi nel gioco vero.

## Licenze
Icone Phosphor (MIT), tranne schiva, para, cura e mira, disegnate per il gioco. Sui tasti: bollino smaltato con bordo crema e filo arancio, figura piena a due colori con le strisce dell'insegna, una sola azione per figura, nome sempre visibile sulla targhetta. Rosso pieno solo per Colpo. Il tasto Colpo ha una figura sua, uguale per ogni arma; il tasto Cambia mostra l'arma che si prenderà. Mira sta in basso al centro, sotto il tasto Usa. Unbounded, Instrument Sans, Barlow Condensed e Caveat (SIL Open Font License 1.1).
