# Market Souls: framework di produzione

Come si porta il gioco dalla base attuale all'uscita. Ogni cosa passa da cancelli misurabili: se un cancello è rosso, non si va avanti.

## 1. Regole fisse

Valgono per ogni modello, stanza e meccanica.

**Personaggi**
- Realistici, espressione naturale e un po' abbattuta, nessun effetto uncanny.
- Clienti: vacui, consumati dalla vita, mai mostrificati. Attaccano con bastone, deambulatore, mani nude o cestino.
- Colleghi, responsabili e direttore: deformati dal proprio lavoro.
- Protagonista: dipendente qualunque, niente di strano. Non ha un nome: lo scrive chi gioca, firmando il contratto all'inizio (`src/nome.js`; nei testi si usa `{nome}`).
- Divisa: felpa rossa senza cappuccio, logo bianco piccolo sul petto a sinistra e al centro della schiena, pantaloni da lavoro, scarpe antinfortunistiche.
- Spalle basse e non tirate indietro, clienti ingobbiti.

**Corpo e vestiti**
- Nessuna deformazione, disarticolazione o compenetrazione in nessuna animazione.
- Articolazioni con maglia fitta. Tessuti con pieghe e fisica.
- I vestiti aderiscono al corpo: niente capi gonfi, niente proporzioni gonfiate. Pieghe larghe e basse, mai solchi profondi.
- Stoffa simulata (`src/stoffa.js`) su tutti: il protagonista sempre, degli altri i 2 più vicini su telefono e 4 su computer, boss per primo. Busto, maniche e pantaloni si staccano al massimo di 11-15 mm, gonne e grembiuli di 75; verso il corpo mai oltre 6 mm. Ciò che sta sotto un altro capo o a contatto con un pezzo rigido resta fermo. Prova: `tools/test/stoffa.cjs`.
- Vicino ai giunti la stoffa scorre lungo il corpo fino a 26 mm (mai in fuori): il tiro si sparge e nessun triangolo si allunga da solo. I capi senza maniche non prendono peso dalle braccia.
- Da vicino si disegna la superficie curva (`LOD9`, `curva` in `tools/optimize.mjs`, dopo "Curved PN Triangles"): niente sagome a facce. Tetto 72 mila triangoli per i clienti, 120 mila per boss e protagonista. I vertici sovrapposti hanno gli stessi pesi e centri (`unisci`): altrimenti in movimento si aprono fessure scure.
- Chi viene ingrossato da `muta.py` ha l'ascella più larga: si allarga anche il passaggio di peso dal braccio al busto (`spalma`, tabella `SPALMA` in `mostro.py`). La camicia sotto il gilet prende i pesi del gilet e rientra di 7 mm (`sottostrato`): altrimenti buca il giromanica.
- Le ombre di contatto stanno nella luce, non nel colore della stoffa: una piega scura stampata resterebbe ferma mentre il braccio si muove.
- Mani curate. Ogni oggetto ha la sua presa, con tutte le dita avvolte, mignolo compreso.

**Gioco**
- Combattimento alla Dark Souls classico, mappa unica percorsa una zona dopo l'altra, con scorciatoie nascoste ([mappa](MAPPA.md)), tono tragicomico e cupo, due finali.
- Prima di tutto il telefono: tocco, orizzontale.

**Metodo**
- Prima di ogni parte nuova si cercano guide e riferimenti, e si citano.
- Si guarda sempre il gioco vero, non solo il visualizzatore.

## 2. Catena di un personaggio

| # | Passo | Chi | Si passa se |
|---|---|---|---|
| 1 | Scheda: essenza, sagoma, oggetto, attacchi | Claude | si riconosce dalla sola sagoma |
| 2 | Riferimenti: guide cercate e prompt per Gemini | Claude | prompt pronto |
| 3 | Due tavole: figura intera di fronte e di schiena, volto da tre viste ([prompt dei boss](PROMPT-BOSS.md)) | Utente | tavole consegnate |
| 4 | Bozza (`BOZZA=1`) in posa e in camminata | Claude | **sì dell'utente** |
| 5 | Versione piena, prese, controlli: `tools/personaggio.sh nome oggetto:lato` | Claude | cancelli della sezione 3 |
| 6 | Foto nel gioco: fermo, cammina, ogni attacco (`tools/test/foto.cjs`) | Claude | **sì dell'utente** |
| 7 | Distanze di contatto (`critici.cjs misura nome scrivi`), prova intera, commit | Claude | `npm run prova` verde |

Il passo 5 dura da 10 a 20 minuti di calcolo a personaggio. Un difetto si corregge nel passo che lo ha creato, non a valle.

I sei boss nascono dalle tavole con lo stesso metodo del protagonista e dei pensionati (`tools/blender/boss.py`, `fascetta.py`, `sarto.py`, `anziani.py`):
- Volto e capelli proiettati dalle tre viste; i capi si tagliano sui pixel della tavola (`Vista`, `stoffa`, `divisa_foto`), fronte e retro separati.
- Ciò che copre la stoffa nella foto (cinghie, oggetti, marchi) si maschera con `no=` e si riempie con `morbido=True`: niente crepe né strisce.
- Oggetti rigidi a parte, attaccati a un osso solo (`fisso`): non si piegano mai.
- Cinghie e spaghi si tendono sui capi veri (`nastro`, `spago`); il fondo dei capi si allarga sopra ciò che copre (`orlo_libero`, `largo`).
- Strisce e disegni su facce piane passano da `dipinto`, che infittisce la maglia prima di colorare.

Regole degli strati, valide per ogni personaggio:
- Ogni telo che scende sulle cosce (gonna, cappotto, grembiule) dichiara `scosta`: le gambe lo spingono fuori (`src/legs.js`). Senza, il ginocchio lo buca. Fiocchi e spaghi cuciti sopra prendono pesi e `scosta` del telo. Un telo chiuso e corto segue le cosce quasi per intero (`gonna_w` con `bacino=.05`) e chi lo porta ha `passo: 1` in `src/data.js`: affondi più corti (`src/stance.js`). `maglie.cjs` conta questi teli a parte, limite 8 su mille.
- Uno strato coperto prende i pesi di quello che lo copre e in gioco arretra in profondità fino a 3,5 cm, il doppio e il quadruplo nelle due versioni leggere (`profondita` in `kit.py`, letto da `src/cloth.js`).
- La stoffa affonda sotto cinghie e spaghi (`stringi`): non si alza la cinghia, si abbassa il capo.
- Mani, bottoni e placche hanno un peso solo: si spostano, non si piegano. Le due cinghie di una ginocchiera restano sulla loro gamba.
- Prima della cottura piena basta `PROVA=1` (geometria e pesi, tre minuti) con `MODELLI=cartella compenetra.py` e `VECCHI=cartella maglie.cjs`.

### Ultimo passo: `tools/blender/strati.py`

Fra `assets/hi/<nome>.glb` e `tools/optimize.mjs`: legge il modello in alta e scrive `assets/hi/strati/<nome>.glb`. L'ottimizzatore parte da lì: `SRC=assets/hi/strati DST=assets node tools/optimize.mjs <nome>`.

- La stoffa coperta rientra di 5 mm sotto quella che la copre, anche dove a riposo l'aveva già scavalcata, e nel disegno perde sempre il confronto di profondità. Quella coperta lontano dal bordo si toglie.
- I pesi non si copiano da uno strato all'altro in questo passo: gli strati sono già accordati in cottura, e rifarlo portava Nando da 3,2 a 8,7 per mille di lati stirati (`maglie.cjs`). Sotto il cavallo ogni gamba del calzone segue solo la sua coscia.
- Pelle, maniche, pezzi rigidi e scarpe sono fuori dalla regola. Le scarpe stanno sempre sotto l'orlo dei pantaloni.
- Una stoffa coperta resta in ombra, non nera: lo shader (`src/cloth.js`) non scende sotto 0,42 di ombra cotta sui tessuti.
- Direttore: la coscia alzata entrava nella pancia. Il gilet sale con la coscia e l'orologio si solleva intero, senza piegarsi (`src/legs.js`, `ALTO` e `RIGIDI`).

- Chi porta un'arma non sta a braccia conserte: Righetti e l'Umarell si infilavano l'asta nell'altro avambraccio (5,3 cm). Ora Righetti riposa con `Idle_Loop`, l'Umarell appoggiato al bastone.

Prova: `node tools/test/bucati.cjs [nomi]` disegna il modello con lo shader vero da quattro lati, in cinque animazioni, e conta i punti dove uno strato interno buca quello esterno. Limite 3 per mille nel fotogramma peggiore. Le coppie volute dal disegno (mani di Nando, dread di Wanda, monete di Ornella, tasti della cassiera) sono elencate in `VOLUTI`. Un personaggio per minuto circa con `CLIP=` di cinque animazioni; non lanciarla insieme all'ottimizzatore.

## 2 bis. Catena di una stanza

| # | Passo | Dove |
|---|---|---|
| 1 | Riferimenti e misure vere di ogni attrezzatura, citati | ricerca |
| 2 | Pezzi modellati: smussi, viti, usura. Origine a terra al centro, fronte +Z | `tools/blender/{ambiente,merce,negozio,vendita,deposito,uffici,raccolta}.py` |
| 3 | Cottura di occlusione, usura e sporco nei vertici: `python tools/blender/ambiente.py [nomi]` | `assets/ambiente.bin` |
| 4 | Superfici fotografate CC0: `python tools/superfici.py [nomi]` | `assets/sup` |
| 5 | Disposizione, ingombri (`block`), ombre semplici (`ombre`), luci | `src/reparti.js`, `src/arredo.js` |
| 6 | Foto (`vista.cjs`), pesi (`pesi.cjs`, `conta.cjs`), posti liberi (`posti.cjs`), limiti (`bilancio.cjs`) | `tools/test` |

Regole imparate:
- Un pezzo che si ripete accostato si dichiara con `Pezzo(fila=(asse, passo))`, altrimenti l'occlusione lascia una macchia a ogni modulo.
- Chi si ripete molto ha una versione leggera `nome_l` e passa da `Schiere`.
- Un mobile pesante o a filo di muro non fa ombra da solo: si usa `{ lieve: 1 }` o l'elenco `SENZA`, più una scatola in `ombre`.
- Oltre una porta si disegna solo ciò che il vano lascia vedere. Ante e stipiti appartengono a tutte e due le stanze.
- La merce è aperta dietro; chi ha un vuoto accanto si chiude da solo (`SCOPERTO` in `merce.py`).
- I panni appesi si simulano con la fisica del tessuto (`tools/blender/appesi.py`), non si modellano a mano.
- Le vedute fisse ingannano: conta la peggiore. `giro.cjs` prova punti a caso in otto direzioni; con `PERCHE=1` dice chi pesa.
- `visible` vuole un booleano vero: three.js nasconde solo con `false`, con `undefined` disegna.
- La luce delle plafoniere ha una direzione: `bakeLight` la scrive nei canali b e a di `light.pv`, `lit()` la usa per volume, riflesso e rimbalzo. Le facce verticali leggono la mappa 55 cm davanti a sé.
- `fog()` guarda da che parte girano u e v: una faccia girata al contrario non si vede da fuori. Un pezzo nuovo si fotografa anche dall'alto.
- Smussi sotto il millimetro non si vedono e costano quattro volte i triangoli.

### Oggetti da raccogliere

- Modelli in `tools/blender/raccolta.py`, stampe in `src/cose.js` (posizioni in `src/cose.json`), posa, luccichio e gesto in `src/raccolta.js`.
- Ogni oggetto si riconosce dalla sagoma: nastro col tendinastro, ore con sveglia e cartellini, caffè in cialde, spilla sulla felpa piegata, fogli sul portablocco. Le ore perse sono cartellini sparsi con la luce rossa.
- Da lontano si vede l'alone, sotto i tre metri solo l'oggetto. Ci si gira attorno (`ostacoli` in `src/world.js`). Niente sporco né brina: `modello()` li spegne.
- Pochi e motivati: ogni oggetto sta dove qualcuno l'avrebbe lasciato (`su` in `LOOT`, `src/data.js`), e nel magazzino iniziale non ci sono potenziamenti. Nastro in tutto il gioco: 10 a terra, 5 dai colleghi, 3 dal Direttore.
- Dopo ogni spostamento: `tools/test/appoggio.cjs` (niente sotto o dentro), `raccolta.cjs` (foto da vicino), `presa.cjs` (il gesto). Le figure dell'interfaccia si rifanno con `figurine.cjs`.

### Armi, scudi e armature

- Tutto in `src/data.js`: `WEAPONS` (danno, portata, fiato, quanto contano forza e furbizia), `SHIELDS`, `ARMORS`, `DUE` (vantaggi a due mani). Le lettere da S a E sono `LETTERE(x)`, non si scrivono a mano.
- Premi dei boss nel campo `drop`: Nando mannaia e corpetto di maglia, Wanda taglierino, Ornella cartello, Righetti penna, Direttore timbro. Passano nella partita successiva.
- Arma nuova: modello, presa (`tools/blender/prese.py`), punta in `src/critici.js`, distanza fra le mani in `ARMI` di `src/duemani.js`. Poi `node tools/test/duemani.cjs arma [scudo] [corazza]` (la mano sinistra non si stacca mai dal manico) e `critici.cjs foto`.
- Due mani: senza scudo, tranne le armi con `una: 1`. La sinistra usa la presa della destra allo specchio; se non arriva, è l'arma ad avvicinarsi al corpo.
- Armature: `src/veste.js` gonfia la felpa stessa lungo le normali dentro una sagoma. Nessun triangolo in più, nessuno strato che possa bucare quello sotto.

### Snodi e compenetrazioni

- Schiena e fianchi che si stirano nei colpi larghi: `tools/blender/ammorbidisci.py` distende i pesi sul modello cotto (scaffalista da 5,0 a 2,2 per mille). Pezzi rigidi sull'avambraccio: `p.intero` in `kit.py`, o `tools/blender/rigidi.py` su un modello gia' cotto; senza, le ossa di torsione li piegano.

- Dopo la posa della clip passa `Rig.braccia`: scudo, poi arma. `src/ingombro.js` tiene oggetti e mani fuori dal corpo (capsule misurate sulla maglia vera), `src/snodi.js` risolve il braccio dentro i limiti di un braccio vero. A due mani lo stesso lavoro lo fa `src/duemani.js`.
- Limiti usati, in gradi, con i valori clinici di riferimento ([WikEM](https://wikem.org/wiki/Joint_ROM_(Table)), [PMC1713230](https://pmc.ncbi.nlm.nih.gov/articles/PMC1713230/table/T2)):

| Snodo | Limite nel gioco | Riferimento |
| --- | --- | --- |
| Gomito, flessione | 0-145 | 0-150 |
| Avambraccio, pronazione e supinazione | 82 e 82 | 80 e 80 |
| Polso, flessione ed estensione | 66 e 62 | 80 e 70 |
| Polso, verso il mignolo e verso il pollice | 34 e 24 | 30 e 20 |
| Omero, rotazione interna ed esterna | 85 e 80 | 70 e 90 |

- Anziani (`Rig.anziano`): il gomito resta quello dell'animazione, con al massimo 35 gradi di scarto, e ogni correzione ha una velocita' massima. Il risolutore generale, sul busto curvo, portava i gomiti dentro il petto.
- Deambulatore: manopole a `MANOPOLA`, la piega del polso di chi sta curvo, gomiti appena piegati ([AAFP](https://www.aafp.org/pubs/afp/issues/2011/0815/p405.html)). Le mani possono girare attorno al tubo, non staccarsi.
- Aste in mano ai boss: presa verso il fondo (`CODA` in `src/actors.js`), altrimenti la coda attraversa il busto. Nel rovescio lo scudo va basso a sinistra e libera la strada al braccio.
- Colpi a due mani: regole ricavate studiando le clip di KayKit Adventurers (Kay Lousberg, CC0), nessun file copiato. Busto inclinato al massimo 18-20 gradi, il colpo nasce da bacino e spalle, il fondo dell'asta passa accanto all'anca e mai davanti alla pancia.
- Prova: `node tools/test/snodi.cjs due|una arma,...` e `snodi.cjs nemici chi,...` (scudo con `SCUDO=vassoio`). Tolleranza 3 cm, lo spessore dei vestiti; `~` segnala da 3 a 6 cm, `NO` oltre. Poi sempre una foto da vicino: i numeri da soli non vedono un gomito dal lato sbagliato.

## 2 ter. Catena di un fotogramma

Una sola regola: si carica quello che sta per servire, si disegna quello che si vede.

| # | Passo | Dove |
|---|---|---|
| 1 | File compressi, immagini della misura giusta per telefono e computer (`hd/`), decodifica in un filo separato | `tools/pubblica.mjs`, `src/scarica.js`, `src/fili.js`, `src/filo.js`, `src/misure.js` |
| 2 | Avvio: ogni effetto e ogni materiale disegnato una volta in un'immagine minuscola, così giocando non si compila niente | `Scorta.scalda`, `Atmosfera.scalda` |
| 3 | Immagini ricompresse in ASTC 4x4 dalla scheda grafica, solo sul telefono; una prova all'avvio decide se fidarsi, altrimenti restano intere | `src/compatta.js` |
| 4 | Personaggi: chiesti a 32 metri, liberati oltre 42, un'immagine per fotogramma | `popola` in `src/main.js`, `src/scorta.js` |
| 5 | Fuori: ciò che è oltre un vano, dietro un muro, dietro uno scaffale o fuori inquadratura | `scopri` in `src/world.js`, `src/vista.js`, `src/schiere.js` |
| 6 | Scena a risoluzione variabile, poi occlusione e riflessi a metà, nebbia a un quarto, bagliori, colore, e ingrandimento nitido alla misura dello schermo | `src/atmosfera.js` |
| 7 | Regolatore: guarda 50 fotogrammi, scende sopra 21,5 ms e risale sotto 18; prima toglie risoluzione, poi effetti (`livello` 3 occlusione e riflessi, 2 nebbia, 1 bagliori, 0 solo colore, -1 diretto) | `GRADI`, `regola` in `src/main.js` |

Regole imparate:
- Un materiale nuovo o un effetto nuovo va in `campioni()` (`src/fx.js`) o nella scena prima di `scalda`: altrimenti compila al primo sguardo e il gioco si ferma.
- I programmi dipendono dal bersaglio su cui si disegna: si compila con quello della scena legato.
- I modelli arrivano con i vertici intrecciati; `stendi` li separa, o three.js li manda fino a cinque volte.
- Copre solo ciò che è pieno e alto: muri e schienali degli scaffali. Le scaffalature del magazzino si vedono attraverso. Nel dubbio si disegna.
- Nelle prove i personaggi lontani non ci sono: `G.tutti()` li chiama tutti, `G.prova.chiama(chi)` ne porta uno.
- Il pavimento bagnato sta in `BAGNATO` (`src/data.js`), stanza per stanza.

### Materiali, luce propria, nebbia e colpi

- `src/superfici.js`: il rilievo sta nell'alfa del colore (`tools/superfici.py`); sporco, ombra e acqua si raccolgono nelle fughe. I metalli sono metalli pieni o niente.
- `src/sonde.js`: riflesso d'ambiente per stanza, proiettato sulla scatola della stanza. `ACCESI` e `TUBI` in `src/world.js` dicono che cosa e' acceso: insegne, frigo e schermi colorano la nebbia e il pavimento attorno.
- `src/atmosfera.js`: la nebbia legge la mappa d'ombra (fasci), diffonde in avanti verso chi guarda la luce e tiene uno strato basso che il protagonista sposta camminando.
- `CONTATTO` in `src/actors.js`: istante in cui la punta dell'arma passa davanti a chi colpisce. Una clip d'attacco nuova va misurata e aggiunta li', altrimenti il fermo congela l'arma dietro la spalla.
- `src/fx.js`: scintille, gocce, macchie, scia e taglio. Scossa, lampi rossi e sangue si spengono dal menu di pausa.

### Impatti, merce e arene

- Ogni colpo accende la scena per pochi istanti (`FX.lampo`): usa la lampada della timbratrice, quindi non costa altre luci. Con l'opzione dei lampi ridotti vale un terzo.
- Durante un colpo critico la luce attorno cala (`G.buio` in `tone()`), così restano leggibili i due corpi.
- Merce che cade: `src/merce.js`. I prodotti sciolti `s_<famiglia>_<i>` si fanno in `tools/blender/merce.py`; cosa contengono (colore, larghezza della pozza, vetro, plastica o polvere) sta nella tabella `DENTRO`. Al massimo 64 pezzi e 26 pozze insieme, i più vecchi si riusano.
- Un'arena nuova: stanza in `ROOMS`, porta con lo stesso nome, boss in `ARENA` (`src/main.js`), arredo solo ai bordi in `src/arene.js`. Poi `node tools/test/arene.cjs`.
- Dopo aver toccato le corsie o la merce: `node tools/test/corsie.cjs`.

### Combattimento

- Battere solo Colpo non deve bastare contro un boss; difendersi bene sì. Lo misura `tools/test/duelli.cjs avversari stili`, con un giocatore automatico impreciso di 40-110 ms e senza caffè.
- Equilibrio (`src/actors.js`): mentre un nemico porta il colpo passa il 30% dell'urto (`SCORZA`); dopo uno sbilanciamento per 1,5 s non lo si sbilancia di nuovo (`RIALZO`); i colpi leggeri valgono il 55% contro boss e colleghi (`LEGGERO`); un colpo largo cala al 65% e al 45% sul secondo e sul terzo (`FILA`).
- Chi incassa due colpi di fila (tre per i boss) smette di aspettare e risponde. Un boss che manca o viene parato resta scoperto più a lungo di uno che ha colpito.
- Parata perfetta: contro i clienti apre il contrattacco; contro i tre boss spezza la serie e toglie il 36% dell'equilibrio, quindi tre aprono la guardia.
- In gruppo attaccano al massimo due alla volta; gli altri girano al largo dal lato libero (`largo`).
- Fiato a zero: la ripresa parte dopo 1,15 s invece di 0,55.

### Telecamera

Con le spalle al muro l'occhio sale e guarda dall'alto. La griglia da 25 cm decide l'ingombro, un raggio contro i triangoli veri ha l'ultima parola. `tools/test/telecamera.cjs [stanze] [passo]` prova ogni punto calpestabile in otto direzioni; limite 2% di vedute cattive per stanza.

### Urti contro il mondo

- `src/urto.js`: a ogni colpo la lama si segue da un fotogramma all'altro contro muri, arredi e merce. Il materiale (`FAMIGLIE`) decide suono, schegge, segno e se la superficie cede. Un prodotto nuovo va aggiunto a `MERCE`.
- Spazio per colpire: con un bersaglio davanti, chi attacca scivola di al massimo 90 cm durante il caricamento verso il punto da cui la traiettoria non tocca niente (`posto` in `src/actors.js`, `spazio` in `src/urto.js`). Le traiettorie stanno in `src/traiettorie.json`: dopo un'arma o una clip nuova si riscrivono con `node tools/traiettorie.cjs`. Senza bersaglio il rimbalzo resta pieno: serve per gli scaffali finti. Se la lama tocca il muro dopo aver preso il nemico, la serie continua.
- Un nemico nuovo si mette dove chi lo affronta ha almeno il 75% dei colpi liberi: `node tools/test/postazioni.cjs 0/2` e `1/2` lo misurano e propongono il punto vicino migliore. `tools/test/colpi.cjs` prova i colpi veri in posti a caso. Chi cambia la misura del mondo (`H` in `src/world.js`) ricuoce la luce: `tools/luce/esporta.cjs`, poi `tools/luce/cuoci.py`.
- Chi rimbalza torna alla posa di partenza ripercorrendo il caricamento all'indietro, e solo da lì alla guardia: dissolvere da metà colpo piega polso e avambraccio in modo innaturale (misurato: fino a 126 gradi in un fotogramma).
- Dopo aver toccato urti o armi: `node tools/test/urti.cjs`, `node tools/test/snodi.cjs`.

### Salvataggi e avvio

- `src/salvataggi.js`: un posto per dipendente, due copie alternate con somma di controllo, copia privata nel profilo di chi gioca quando la pagina offre `db`. Vince la copia più recente; le cancellazioni lasciano una traccia, così non tornano da un altro dispositivo.
- `punto()` in `src/main.js` è lo stato esatto (posizione, sguardo, vita, caffè, caduti, nemici e boss). Uno stato nuovo del mondo che deve sopravvivere alla chiusura va aggiunto lì e riletto in `begin()`. Ore e premi entrano in `S` nell'istante in cui si guadagnano, le scritte arrivano dopo. Merce caduta e pozze non si salvano.
- Rete: ogni file passa da `rete()` in `src/scarica.js` (pochi alla volta, abbandono se fermo venti secondi, fino a cinque nuovi tentativi). Niente `fetch` diretti. Al titolo sono indispensabili solo animazioni e protagonista; due avvii interrotti di fila portano alla grafica leggera.

## 3. Cancelli

| Cosa | Limite | Oggi | Strumento |
|---|---|---|---|
| Avvio, boss, porte, due finali | tutto ok, zero errori | ok | `npm run prova` |
| Mano dentro l'oggetto | 0,3 mm | 0,3 mm | `tools/blender/prese.py` |
| Vestiti: punti coperti che sbucano, media | 1,5% | 0,73% (Direttore) | `tools/blender/compenetra.py --ott` |
| Vestiti: fotogramma peggiore | 4% | 3,94% (protagonista); Direttore 1,46% | come sopra |
| Maglia stirata nelle animazioni che il personaggio usa | 4 su mille, 40 cm | anziani al massimo 1,4, protagonista 0,7; eccezioni scritte nello strumento, guardate in foto: Direttore 6,8 (ascella della camicia, sotto il gilet), scaffalisti 5,0, Wanda 3,5. Fuori limite di poco, da rivedere: Nando 5,1 (caduta in avanti) | `tools/test/maglie.cjs` (`DOVE=1` dice il punto, `TUTTE=1` prova ogni animazione) |
| Personaggi veri in posa, a ogni distanza | da guardare | | `tools/test/pose.cjs` (`MIRA=osso,distanza,angolo` da vicino, `LIVELLI=1` solo la versione fitta) |
| Luce, nebbia e colore prima e dopo | da guardare | | `tools/test/confronto.cjs` |
| Colpi: fermo, scossa, ritorno in posa, macchie | il fermo dura al massimo 0,17 s e tutto torna a zero | passa | `tools/test/colpi.cjs` (colpo, pesante, subito, guardia, parata) |
| Musica: avvio al primo tocco, ciclo, pausa, cambi | nessun silenzio al giro | passa | `tools/test/musica.cjs` |
| Personaggio da vicino, immagini da telefono | da guardare | | `tools/test/vicino.cjs` |
| Teste da vicino: capelli, attaccatura, occhi, pelle | da guardare | | `tools/test/teste.cjs cartella nomi viste` (`TELEFONO=1`, `MODELLO=cartella`). Disegna senza il passaggio finale: puntini scuri fra i capelli chiari qui possono essere trasparenza della tela |
| Fluidita' camminando: tempi per fotogramma, spazzatura | nessun fotogramma oltre 16,7 ms per colpa del codice | corsie 6,7-6,9 ms (mediana), 1-2 oltre | `tools/test/fluido.cjs` |
| Giunti: triangoli rovinati, media per giunto | 3,5% | **8,0%** (ginocchio sotto le gonne) | `tools/blender/giunti.py` |
| File di un personaggio | 3,5 MB | 3,47 MB | `ls -la assets` |
| Nemici, bottino, personaggi, orologi e porte liberi e raggiungibili | tutti | tutti | `tools/test/posti.cjs` |
| Oggetti da raccogliere su pavimento libero | tutti | tutti | `tools/test/appoggio.cjs` |
| Chiamate di disegno, veduta peggiore di ogni stanza | 300 | 158, più una quindicina per la catena finale | `tools/test/giro.cjs stanza [punti]` |
| Triangoli per fotogramma, telefono: scena | 300 mila | 288 mila (prima 616) | `tools/test/costo.cjs` |
| Triangoli per fotogramma, telefono: ombre | 40 mila | 25 mila (prima 102) | `tools/test/costo.cjs` |
| Scaricato prima del titolo, telefono | 20 MB | **21,9 MB** (superficie curva da vicino) | `npm run pubblica`, poi `tools/test/telefono.cjs` |
| Mandato alla scheda grafica in un fotogramma, giocando | 6 MB | 5,9 MB (prima 110) | `tools/test/scatti.cjs 0`, `1`, `2` |
| Programmi compilati giocando | 1, e prima di mostrarlo | 1 (prima 15) | come sopra |
| Memoria delle immagini in gioco, telefono | 150 MB | 129 MB, picco all'avvio 256 | `tools/test/tempi.cjs [x z]` |
| Triangoli disegnati ma del tutto coperti | da guardare | 16-35% (prima 33-65) | `tools/test/coperti.cjs` |
| Pezzi in vista scartati per errore | macchie sotto i 15 punti su 145 mila | 11 | `tools/test/ciechi.cjs [punti] [seme]` |
| Interfaccia: testi tagliati, bersagli sotto i 44 punti, scorrimenti | 0 | 0 | `CONTROLLI=1 tools/test/vetrina.cjs`; regole in `docs/INTERFACCIA.md` |
| Interfaccia: voci irraggiungibili senza mouse | 0 | 0 | `tools/test/menu.cjs` |
| Fluidità su telefono vero | 30 al secondo | **mai misurata** | prova dell'utente |

Le misure di oggi vengono dai cinque personaggi rifatti e da un browser simulato.

## 4. Fasi

### Fase 0. Base
- [x] Il gioco si avvia e si finisce, con controfigure al posto degli 8 modelli mancanti.
- [x] Strumenti e prove dentro il repository.
- [ ] Pagina privata da aprire sul telefono e prima misura di fluidità.
- [ ] Ginocchio sotto gonne e cappotto entro il limite.

### Fase 1. Fetta verticale: dal magazzino a Nando
Un giro completo a qualità finale: magazzino, corsie, freschi, primo mini boss, chiave, serranda.
- [x] Clienti: umarell, vedova, volantinaio, gattara, anguria, assaggiatore (`tools/blender/anziani2.py`).
- [x] Scaffalista, Wanda e Nando con divisa, mani e prese nuove.
- [x] Cella frigorifera e scorciatoia verso il magazzino ([mappa](MAPPA.md)).
- [x] Ambienti modellati in tutte le zone già aperte: magazzino, corsie, freschi, cella, casse, corridoio, personale, direzione.
- [ ] Nemici che puniscono chi beve il caffè vicino. Attacchi ritardati.

Si esce quando l'utente gioca la fetta sul telefono e approva aspetto, comandi e difficoltà.

### Fase 2. Alfa: tutto dentro
- [x] Cassiera, Ivo, Ornella, Righetti, Direttore, Samira, Gino.
- [x] Arene per i sei scontri principali: laboratorio, baia di carico, serra, casse, personale, direzione.
- [x] Fossa del compattatore, mensa, tetto, parcheggio ([mappa](MAPPA.md)): `src/luoghi.js`, pezzi in `tools/blender/luoghi.py`, prova `tools/test/luoghi.cjs`.
- [x] Viaggio rapido solo dopo il badge di Ornella.
- [x] Nessuna controfigura: ogni personaggio ha il suo modello.
- [x] Animazioni proprie per colpo alle spalle e contrattacco dopo la parata perfetta: clip in `tools/clip_critiche.py` (rilanciarlo dopo `clip_stanche.py`), regole e tempi in `src/critici.js`, distanze di contatto in `src/contatti.js`, misurate e fotografate da `tools/test/critici.cjs`. Un nemico nuovo va misurato: `misura <nome> scrivi`.
- [ ] Peso dell'equipaggiamento, attacco in caduta.
- [ ] Modelli caricati e scaricati per zona: a lavoro finito i file peseranno circa 68 MB.

### Fase 3. Beta: niente di nuovo
- [ ] Bilanciamento di danni, vita e ricompense, zona per zona.
- [x] Suoni a strati con varianti a rotazione, posizionati nella scena; annunci e battute parlati (docs/SUONI.md).
- [ ] Musiche definitive (richieste per Suno in docs/SUONI.md).
- [ ] Partite intere sul telefono, correzione dei difetti.

### Fase 4. Uscita
- [ ] Crediti e licenze (MakeHuman CC0, Quaternius CC0, ambientCG CC0, Poly Haven CC0, suoni), README, pagina pubblica.

## 5. Ordine di lavoro nella fase 1

Prima chi riusa di più ciò che esiste.

1. Umarell: bastone, come il pensionato.
2. Vedova: bastone e gonna.
3. Volantinaio: cestino, come Reclamo.
4. Gattara: deambulatore, come la pensionata.
5. Anguria e assaggiatore: corporature grosse, mani nude.
6. Scaffalista: prima divisa rossa su un nemico, taglierino.
7. Wanda: spazzolone, prima collega deformata.
8. Nando: chiude la fetta.

## Teste

- `tools/blender/teste.py` lavora sul modello fitto prima di `optimize` (passo gia' dentro `tools/personaggio.sh`). Parte sempre dall'originale in `assets/hi/base`.
- Occhi: iride e pupilla sono calcolate nel materiale, non dipinte. Lo sguardo e' uno solo per i due occhi e parte dal centro dell'apertura delle palpebre: cosi' non c'e' strabismo.
- Orbite: l'ombra non va contata piu' volte (dipinta, cotta e di nuovo nel materiale). La zona e' marcata in `_cloth.y` = 25.
- Pelle: pori in una trama a parte che svanisce di taglio e da lontano, due riflessi, fronte naso e labbra piu' lucidi.
- Lobi delle orecchie legati solo a testa e collo, altrimenti restano indietro quando la testa si piega.

## Carico grafico, nebbia, ombre, corsa

- Un pezzo nuovo in `ambiente.bin` passa da `tools/gradini.mjs`: aggiunge due elenchi di triangoli leggeri sugli stessi vertici. Sulla merce le cuciture dell'etichetta non si toccano, altrimenti l'etichetta sparisce.
- I quadrati di mondo scelgono la versione dalla distanza (`gradua` in `src/world.js`); le ombre usano sempre la piu' leggera.
- Nebbia: ogni gradino automatico la tiene. Gli effetti tolti non tornano nella stessa partita, perche' l'accendersi e spegnersi si nota piu' della mancanza.
- Ombre vere solo entro 7 m dal giocatore (telefono), rifatte un fotogramma si' e uno no. Oltre, ombra calcolata (`src/ombre.js`), con dissolvenza fra le due.
- Corsa: comanda il ritmo. Protagonista 165 passi al minuto a 4,7 m/s, circa 200 a 6,9 m/s; la falcata si accorcia di conseguenza e il piede d'appoggio resta fermo. Prove: `passi`, `colleghi`.
- Contatore dei fotogrammi in Pausa: fps, fotogramma piu' lungo, processore, gradino (`g`), livello effetti (`L`), punti, triangoli, chiamate.

## Animazioni degli anziani

- Attese, passi e caduta vengono da catture di persone vere che recitano un anziano (CMU Graphics Lab Motion Capture Database, mocap.cs.cmu.edu; database creato con fondi NSF EIA-0196217). `tools/catture/estrai.py` ritaglia i tratti, `tools/clip_anziani.py` li porta sullo scheletro e aggiunge i colpi a pose chiave. Ordine: `clip_stanche.py`, `clip_critiche.py`, `clip_anziani.py` (l'ultimo richiama gli altri).
- Il bastone tocca terra con il piede opposto e resta piantato (`appoggia` in `src/rig.js`); alla morte cade (`lascia`). Il deambulatore riparte sempre da dove e' stato tirato indietro: un salto di pochi centimetri diventa uno scatto dei polsi.
- A terra le gambe si distendono, altrimenti la gonna resta su come un tubo. Il rovescio dei vestiti sta in ombra (`src/cloth.js`).
- Prova: `tools/test/anziani.cjs`, misura e foto. Limiti: piede d'appoggio sotto 12 cm/s di mediana, nessun piede sotto il pavimento nella caduta, scatti sotto 25 gradi per fotogramma.

## Luce indiretta

- Un volume di punti (uno al metro, sei quote) dice quanta luce rimbalzata arriva, di che colore e da che parte. E' calcolato prima, con i raggi, sulla geometria vera: `node tools/luce/esporta.cjs cartella`, poi `python tools/luce/cuoci.py cartella` (circa un minuto e mezzo). Solo i toni: `python tools/luce/tinta.py cartella`.
- Va rifatto quando cambiano muri, scaffali grandi, plafoniere o insegne. Le cose che si muovono ricevono i rimbalzi ma non ne producono.
- La media di ogni stanza resta quella decisa a mano: il calcolo sposta luce e colore dentro la stanza. `CONTRASTO` e `COLORE` in `tinta.py` accentuano il risultato fisico.
- Costo: due letture per punto di schermo, 111 KB. Attenzione alle immagini per programma: l'iPhone ne ammette 16, il corpo del protagonista ne usa 15 (`tools/test/campioni.cjs`).
- Prova: `tools/test/luce.cjs`, stessa inquadratura senza e con.

## Mostrificazione dei boss

- Secondo passaggio, dopo il modello umano: `tools/blender/mostro.py nome` parte da `assets/hi/umano/<nome>.glb`, cambia le proporzioni (`muta.py`, tabella `FORMA`) e fonde i pezzi mostruosi (`pezzi`) in una primitiva a parte col materiale `mostro`. Poi `node tools/optimize.mjs nome`, `prese.py nome:oggetto:lato`, `giunti.py`, `compenetra.py --ott`, `critici.cjs misura nome scrivi` (le distanze vanno riportate in `src/contatti.js`).
- Ogni boss ha una sola idea, leggibile dalla sagoma nera, e nasce dal suo lavoro: Nando arrosto legato e rastrelliera di prosciutti, Wanda frangia di mocio e lance a coda di scorpione, Ivo carrello elevatore col bancale sulla schiena, Ornella dieci braccia di manichino e raggiera, Righetti ali di carta e faldoni, il Direttore i timbri di una vita che gli crescono dalla schiena curva, in gilet, camicia bianca e pantaloni arancioni, l'orologio nel ventre e le mani nere d'inchiostro. Le sue proporzioni sono quelle di un uomo robusto vero: la mole la dà la scala. Niente corna, niente mani appese, niente cappotto.
- Taglia (`scale` in `FOES`): 1,40-1,68 i colleghi e i responsabili, 2,0 il Direttore. `reach`, `max` e `waveR` seguono la stessa proporzione; l'ingombro segue `scale`.
- La mesh a riposo sta in posa "A", i nodi in posa a T: le posizioni delle ossa per lavorare sulla mesh si leggono da `legata(g)`, non dai nodi.
- I pezzi rigidi pesano su un osso solo. Quelli alti (rastrelliera, bancale, ali) vanno sul busto e devono lasciare passare braccia e forche: il montante di Ivo e' largo 1,78 volte per questo.
- Viste veloci: `guarda.py uscita.jpg file.glb`. In gioco, nell'arena e col protagonista accanto: `node tools/test/boss.cjs uscita nando,ivo idle:1 atk0:.85 walk:1`.

## Combo dei boss

Regole, dalle analisi dei souls ([Anatomy of an Enemy Attack in Dark Souls 3](https://www.gamedeveloper.com/game-platforms/anatomy-of-an-enemy-attack-in-dark-souls-3), [Enemy attacks and telegraphing](https://gamedeveloper.com/design/enemy-attacks-and-telegraphing)):

- Ogni combo è una sequenza fissa. Il seguito non si tira a sorte. La seconda fase allunga le combo note (`next2` in `src/data.js`) o ne aggiunge, non cambia i tempi di quelle già viste.
- Ogni colpo ha carica, pausa, colpo, posa finale e ritorno. La posa di carica è diversa per ogni tipo di colpo. Il ritorno dopo l'ultimo colpo è la finestra per rispondere.
- Il rintocco e il luccichio arrivano sempre 0,42 s prima del contatto (`segna`). Chiaro: il colpo si para. Rosso: onda o carica, si schiva.
- La mira si ferma 0,10 s prima del contatto, dopo essere calata negli ultimi 0,32 s: chi schiva sul tempo non viene inseguito.
- La scelta va a turno: fra le combo adatte alla distanza parte quella ferma da più tempo.
- Le parti cresciute addosso (braccia, ali, tubi, prosciutti) si caricano col corpo e frustano sul colpo. Il perno e le ampiezze stanno in `ali`, il movimento in `Foe.ali` e nello shader di `src/cloth.js`.

Le clip nascono da `tools/clip_boss.py`: una serie di pose per combo, tagliata in una clip per colpo, così ogni colpo riparte dalla posa esatta del precedente. Lo script scrive anche `src/mosse.json` con i tempi di contatto che il gioco legge, quindi animazione e danno non possono divergere. Va rilanciato per ultimo, dopo `clip_stanche.py`, `clip_critiche.py` e `clip_anziani.py`.

Prove: `snodi.cjs nemici nando,wanda,ivo,ornella,righetti,direttore` esegue le combo intere nelle due fasi; `duelli.cjs` misura la difficoltà.
