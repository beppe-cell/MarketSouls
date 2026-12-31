# Market Souls: mappa

Si va avanti una zona alla volta; il magazzino è il punto a cui riportano le scorciatoie. La pianta si ridisegna dai dati del gioco con `node tools/mappa.mjs`.

![Pianta in scala](mappa.svg)

## Zone

| Zona | Ruolo | Scontro principale |
|---|---|---|
| Spogliatoi | risveglio, arma, scudo | un pensionato di spalle, una cassiera |
| Magazzino | prima timbratrice, punto di riposo, arrivo delle scorciatoie | clienti |
| Le Corsie | esplorazione, quasi tutti i tipi di cliente | nessun boss |
| Sottocosto (piano meno uno) | il primo negozio, sepolto: segreto facoltativo che collega punti lontani | clienti |
| Reparto Freschi | dopo la cella; porta a serra e laboratorio; Gino | clienti |
| Cella frigorifera | unica strada fra corsie e freschi; buio, nebbia, pavimento che scivola; scorciatoia verso il magazzino | clienti tra le carni appese |
| Corridoio di Servizio | collega uffici e baia | scaffalisti e cassiera |

## Arene

Ogni scontro principale ha una stanza sua: centro sgombro, ostacoli solo ai bordi, una luce che stacca il boss dal fondo, una nebbia che si chiude alle spalle e si riapre alla fine.

| Arena | Entrata | Boss | Cosa la distingue |
|---|---|---|---|
| Laboratorio carni | Freschi, a sud | Nando | insegna rossa, mezzene appese, scolo a terra |
| Baia di carico | corridoio, a nord | Ivo | pioggia dai portoni, luce arancio, spazio per la carica; apre la banchina verso il magazzino |
| Serra stagionale | Freschi, a est | Wanda | notte dai vetri, luce fredda, piante morte |
| Barriera casse | retro del laboratorio | Ornella | badge e viaggio rapido |
| Ufficio del Personale | corridoio | Righetti | nulla osta |
| Direzione | corridoio | Direttore | contratto e scelta finale |

## Le corsie: un fatto per corsia

| Luogo | Dove | Cosa succede |
|---|---|---|
| Piazza e piramide SOTTOCOSTO | centro | si vede da quasi tutta la sala e orienta; un colpo la fa crollare addosso a chi sta vicino; si ricompone al riposo |
| La fila per il 47 | x -3,5, a nord | cinque clienti in coda: col numero si passa, senza (o colpendone uno) si svegliano tutti |
| Il crollo | x 7-14, a sud | due scaffali a terra aprono un passaggio fra tre corsie |
| La corsia spenta | x -17,5, a sud | l'unica luce sono i lumini per i colleghi spariti |
| Il bivacco di Renato | x 17,5, a nord | cartoni da sfondare; la barricata si sposta solo da dentro e resta aperta |
| La corsia zero | x -24, a nord | non è sui cartelli: dietro i cartoni è sempre Natale 1978 |

## Scaffali finti e scale

Tre scaffali contro i muri sono finti: due nelle corsie, uno nel raccordo. Si riconoscono: sono pieni mentre i vicini sono svaligiati, e da sotto esce un filo di luce con un po' di polvere. Un colpo li fa girare sul cardine e scoprono una scala. La quarta scala esce in magazzino e si apre solo da sotto. Restano aperti nel salvataggio.

| Scala | Sopra | Sotto |
|---|---|---|
| A | corsie, muro ovest | sala dei cartellini |
| B | raccordo del corridoio | prime casse |
| C | corsia zero | scaffali del 1978 |
| D | magazzino, muro est | serranda delle ferie |

## Merce

Un colpo che tocca uno scaffale svuota la fila presa in pieno: piena, mezza, quattro barattoli, vuota. I prodotti cadono uno per uno, il vetro si rompe, i liquidi si allargano in una pozza del loro colore. Al riposo tutto torna a posto. Codice in `src/merce.js`, prodotti sciolti in `tools/blender/merce.py`.

## Luoghi piccoli

| Luogo | Da dove | Cosa c'è |
|---|---|---|
| Fossa del compattatore | scala nella baia | una stanza: rifiuti, merce scaduta, un premio |
| Mensa | corridoio | stanza sicura: timbratrice, Samira |
| Tetto | scala nella baia | breve salita facoltativa: insegna ETERNA, vista, un premio |
| Parcheggio | serranda delle casse | si vede per tutta la partita, si raggiunge solo nel finale della serranda |

## Percorso

Una zona dopo l'altra. Ogni passaggio in avanti chiede qualcosa che si trova nella zona prima.

| Passo | Zona | Cosa apre il passo dopo |
|---|---|---|
| 1 | Spogliatoi, docce, corridoio degli armadi | niente chiavi: si esce con arma e scudo |
| 2 | Magazzino | la prima timbratrice, da scoprire; strisce verso le Corsie |
| 3 | Le Corsie | in fondo a est, la porta della Cella |
| 4 | Cella frigorifera | strisce verso i Freschi |
| 5 | Reparto Freschi | la nebbia della Serra è libera, quella del Laboratorio no |
| 6 | Serra: Wanda | chiave del Laboratorio |
| 7 | Laboratorio: Nando | chiave del retro casse |
| 8 | Barriera casse: Ornella | badge, viaggio rapido |
| 9 | Corridoio, Baia: Ivo | chiave degli uffici |
| 10 | Ufficio del Personale: Righetti | nulla osta |
| 11 | Direzione: Direttore | scelta finale |

### Scorciatoie

Si aprono solo dal lato in cui si arriva dopo. Una volta aperte restano aperte.

| Scorciatoia | Collega | Da dove si apre |
|---|---|---|
| Porta ghiacciata | Cella, Magazzino | Cella |
| Serranda delle casse | Casse, Corsie | Casse, dopo Ornella |
| Banchina | Baia, Magazzino | Baia |
| Scaffale finto A | Corsie, Sottocosto | con un colpo |
| Scaffale finto B | raccordo del corridoio, Sottocosto | raccordo, con un colpo |
| Scaffale finto C | corsia zero, Sottocosto | con un colpo |
| Scala D | Sottocosto, Magazzino | Sottocosto |

## Spogliatoi

Il gioco comincia chiusi nell'armadietto 0417: due colpi dall'interno, le ante cedono, tre passi fuori. A mani nude.

1. Spogliatoio: lo spazzolone è nel secchio, in fondo, accanto alla luce. Si raccoglie e si impugna dall'Equipaggiamento (per qualche secondo il tasto Usa lo apre).
2. Docce: un pensionato di spalle, per provare il colpo alle spalle.
3. Corridoio degli armadi: una cassiera tira da lontano; a sinistra, dietro una fila di armadi, il cestino da usare come scudo.
4. Porta sul Magazzino. Fino alla prima timbrata si riparte dall'armadietto.

Piano interrato e corsia zero sono facoltativi. Fossa, mensa, tetto e parcheggio sono progettati ma non ancora costruiti.

## Dove si cambia

`ROOMS`, `DOORS`, `SCALE`, `CLOCKS` e `SPAWNS` in `src/data.js`; arredo in `src/reparti.js`, `src/corsie.js` e `src/arene.js`. Prove: `node tools/test/finibile.cjs` (percorso intero, porte chiuse, risveglio), `node tools/test/corsie.cjs`, `node tools/test/posti.cjs`.
