# Market Souls: mappa

Il magazzino è il cuore: ci si torna da più lati. La pianta si ridisegna dai dati del gioco con `node tools/mappa.mjs`.

![Pianta in scala](mappa.svg)

## Zone

| Zona | Ruolo | Scontro principale |
|---|---|---|
| Magazzino | inizio, punto di riposo, cuore della mappa | clienti |
| Le Corsie | esplorazione, quasi tutti i tipi di cliente | nessun boss |
| Sottocosto (piano meno uno) | il primo negozio, sepolto: segreto facoltativo che collega punti lontani | clienti |
| Reparto Freschi | collega corsie, cella, laboratorio e serra; Gino | clienti |
| Cella frigorifera | buio, nebbia, pavimento che scivola; scorciatoia verso il magazzino | clienti tra le carni appese |
| Corridoio di Servizio | collega uffici e baia | scaffalisti e cassiera |

## Arene

Ogni scontro principale ha una stanza sua: centro sgombro, ostacoli solo ai bordi, una luce che stacca il boss dal fondo, una nebbia che si chiude alle spalle e si riapre alla fine.

| Arena | Entrata | Boss | Cosa la distingue |
|---|---|---|---|
| Laboratorio carni | Freschi, a sud | Nando | insegna rossa, mezzene appese, scolo a terra |
| Baia di carico | corridoio, a nord | Ivo | pioggia dai portoni, luce arancio, spazio per la carica; apre la banchina verso il magazzino |
| Serra stagionale | Freschi, a est | Wanda | notte dai vetri, luce fredda, piante morte |
| Barriera casse | corsie, a sud | Ornella | badge e viaggio rapido |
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

Tre scaffali contro i muri delle corsie sono finti. Si riconoscono: sono pieni mentre i vicini sono svaligiati, e da sotto esce un filo di luce con un po' di polvere. Un colpo li fa girare sul cardine e scoprono una scala. La quarta scala esce in magazzino e si apre solo da sotto. Restano aperti nel salvataggio.

| Scala | Sopra | Sotto |
|---|---|---|
| A | corsie, muro ovest | sala dei cartellini |
| B | corsie, muro nord | prime casse |
| C | corsia zero | scaffali del 1978 |
| D | magazzino, muro est | serranda delle ferie |

## Merce

Un colpo che tocca uno scaffale svuota la fila presa in pieno: piena, mezza, quattro barattoli, vuota. I prodotti cadono uno per uno, il vetro si rompe, i liquidi si allargano in una pozza del loro colore. Al riposo tutto torna a posto. Codice in `src/merce.js`, prodotti sciolti in `tools/blender/merce.py`.

## Luoghi piccoli

| Luogo | Da dove | Cosa c'è |
|---|---|---|
| Fossa del compattatore | scala nella baia | una stanza: rifiuti, merce scaduta, un premio |
| Mensa e spogliatoi | corridoio | stanza sicura: timbratrice, Samira, armadietti dei colleghi perduti |
| Tetto | scala nella baia | breve salita facoltativa: insegna ETERNA, vista, un premio |
| Parcheggio | serranda delle casse | si vede per tutta la partita, si raggiunge solo nel finale della serranda |

## Percorso

1. Magazzino, Corsie, Freschi, Laboratorio: si batte Nando e si prende la chiave.
2. Dai Freschi alla Cella, che apre dall'interno la porta verso il magazzino.
3. Casse: si batte Ornella. Badge e viaggio rapido tra le timbratrici.
4. Corridoio, Baia: si batte Ivo e si apre la banchina verso il magazzino.
5. Ufficio del Personale: Righetti e il nulla osta.
6. Direzione: Direttore e scelta.

Serra, piano interrato e corsia zero sono facoltativi. Fossa, mensa, tetto e parcheggio sono progettati ma non ancora costruiti.

## Dove si cambia

`ROOMS`, `DOORS`, `SCALE`, `CLOCKS` e `SPAWNS` in `src/data.js`; arredo in `src/reparti.js`, `src/corsie.js` e `src/arene.js`. Prova: `node tools/test/corsie.cjs`.
