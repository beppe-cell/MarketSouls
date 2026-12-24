# Market Souls: mappa

Nove zone grandi con nemici e quattro luoghi piccoli. Il magazzino è il cuore: ci si torna da tre lati.

![Pianta in scala](mappa.svg)

## Zone grandi

| Zona | Stato | Ruolo | Scontro principale |
|---|---|---|---|
| Magazzino | presente | inizio, punto di riposo, cuore della mappa | due clienti |
| Le Corsie | presente | esplorazione, quasi tutti i tipi di cliente | Wanda |
| Reparto Freschi | presente | chiave delle casse, Gino | Nando |
| Cella frigorifera | **nuova** | buio, nebbia, pavimento che scivola; scorciatoia verso il magazzino | clienti tra le carni appese |
| Barriera Casse | presente | svolta di metà gioco: badge e viaggio rapido | Ornella |
| Corridoio di Servizio | presente | collega uffici, mensa e baia | scaffalisti e cassiera |
| Baia di carico | **nuova** | spazio aperto per la carica del muletto; scorciatoia verso il magazzino | Ivo |
| Ufficio del Personale | presente | nulla osta | Righetti |
| Direzione | presente | contratto e scelta finale | Direttore |

## Luoghi piccoli

| Luogo | Da dove | Cosa c'è |
|---|---|---|
| Fossa del compattatore | scala nella baia | una stanza: rifiuti, merce scaduta, un premio |
| Mensa e spogliatoi | corridoio | stanza sicura: timbratrice, Samira, armadietti dei colleghi perduti |
| Tetto | scala nella baia | breve salita facoltativa: insegna ETERNA, vista, un premio |
| Parcheggio | serranda delle casse | si vede per tutta la partita, si raggiunge solo nel finale della serranda |

## Percorso

1. Magazzino, Corsie, Freschi: si batte Nando e si prende la chiave.
2. Dai Freschi alla Cella, che apre dall'interno la porta verso il magazzino.
3. Casse: si batte Ornella. Badge e viaggio rapido tra le timbratrici.
4. Corridoio, Mensa, Baia: si batte Ivo e si apre la seconda scorciatoia verso il magazzino.
5. Ufficio del Personale: Righetti e il nulla osta.
6. Direzione: Direttore e scelta. Chi non firma torna alle casse ed esce nel parcheggio.

## Cosa cambia nel codice

- `ROOMS`, `DOORS`, `CLOCKS` e `SPAWNS` in `src/data.js`: coordinate qui sotto, verificate senza sovrapposizioni e con ogni varco tra due zone.
- Il raccordo attuale sparisce: lo sostituisce la baia. Ivo si sposta dal corridoio alla baia.
- La timbratrice del corridoio passa nella mensa. Samira si sposta lì dopo Ornella; prima resta in magazzino.
- La griglia in `src/world.js` va allargata: oggi arriva a z 58 e parte da z -34.
- Fossa e tetto sono stanze a parte raggiunte con una scala e una dissolvenza: il motore resta su un solo piano.

Coordinate nuove `[x0, x1, z0, z1]` in metri, +x est, +z nord:

| Zona o varco | Rettangolo |
|---|---|
| Baia | -41, -15, 42, 62 |
| Cella | 15, 38, 30, 46 |
| Mensa | -47, -34, -2, 7 |
| Parcheggio | -26, 26, -58, -32 |
| Tetto (stanza a parte) | -41, -15, 68, 78 |
| Fossa (stanza a parte) | -60, -46, 48, 60 |
| Varco baia-magazzino, si apre dalla baia | -15, -14, 46, 50 |
| Varco corridoio-baia | -32, -29, 41, 42 |
| Varco freschi-cella, con doppia porta | 29, 33, 26, 30 |
| Varco cella-magazzino, si apre dalla cella | 14, 15, 36, 39 |
| Varco mensa | -34, -33, 1, 4 |
| Varco casse-parcheggio, solo nel finale | -3, 3, -32, -31 |
