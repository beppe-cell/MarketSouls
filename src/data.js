// Testi, armi, spille, nemici e disposizione del mondo. {nome} diventa il nome scelto da chi gioca (src/nome.js).
import MOSSE from './mosse.json';
export const LORE = {
  intro: [
    'Ipermercato ETERNA. Sempre aperti. Per sempre.',
    'Nel 1998 il Direttore Bonifazi firmò con qualcuno, ai piani alti, il contratto perfetto: a tempo indeterminato. Nessuno lesse la clausola.',
    'Da allora l’orologio segna le 19:55. Mancano cinque minuti alla chiusura. Mancano sempre cinque minuti.',
    'I clienti aspettano in fila da così tanto che hanno dimenticato cosa dovevano comprare. Raccolgono bollini per una pentola che non arriverà. I colleghi sorridono. Hanno imparato a non smettere.',
    'Tu sei {nome}, matricola 0417. Part-time venti ore. Ne hai fatte sessantamila.',
    'Oggi hai chiesto le ferie.',
  ],
  liberta: [
    'La serranda scende con un urlo di ruggine. Il primo rumore onesto da ventotto anni.',
    'L’orologio scatta. Diciannove e cinquantasei.',
    'I pensionati si guardano le mani, poi l’un l’altro. Qualcuno chiede scusa a qualcuno. Gino appallottola il numero quarantasette e lo mette in tasca, per ricordo.',
    'Samira spegne le insegne, corsia per corsia. I colleghi provano a smettere di sorridere: fa male, poi passa.',
    'Fuori piove. Nel parcheggio ci sono tutte le vostre macchine, coperte di foglie.',
    'Nessuno timbra l’uscita.',
  ],
  contratto: [
    'La penna è già calda. Sul contratto c’è già scritto {nome}, con la tua grafia.',
    'La giacca del Direttore ti va larga. Poi, piano piano, ti va giusta.',
    'Le luci si riaccendono tutte insieme. L’orologio torna indietro di un minuto, educatamente.',
    'Convochi Samira in ufficio. Le parli di famiglia, di squadra, di sacrificio. Le parole ti vengono benissimo.',
    'In magazzino, un ragazzo nuovo allaccia le scarpe antinfortunistiche. Vorrebbe chiederti le ferie.',
    'Sempre aperti. Per sempre.',
  ],
};

// Armi. dmg: danno di base; for e fur: quanto rendono Forza e Furbizia (LETTERE); sta: fiato; reach e arc: portata e ampiezza; poise: quanto sbilancia; crit: moltiplica colpi alle spalle e contrattacchi; una: non si tiene a due mani
export const WEAPONS = {
  pugni: { name: 'Mani nude', dmg: 13, for: .8, fur: .2, sta: 13, reach: 1.25, arc: 1.0, speed: 1.0, poise: 9, una: 1, desc: 'Quelle con cui hai firmato. Meglio trovare qualcosa da impugnare.' },
  spazzolone: { name: 'Spazzolone', dmg: 30, for: 1.0, fur: .35, sta: 17, reach: 2.25, arc: 1.25, speed: 1.0, poise: 26, desc: 'Lungo, onesto, sottopagato. Tiene i clienti alla distanza prevista dal regolamento.' },
  baguette: { name: 'Baguette rafferma', dmg: 23, for: .3, fur: 1.4, sta: 12, reach: 1.75, arc: 1.15, speed: 1.24, poise: 16, desc: 'Sfornata nel 1998. Più dura dell’acciaio, e ha una crosta migliore.' },
  mannaia: { name: 'Mannaia del banco salumi', dmg: 42, for: 1.45, fur: .2, sta: 23, reach: 1.7, arc: 1.05, speed: .88, poise: 38, desc: 'Ha affettato mortadella per ventotto anni. Vorrebbe cambiare reparto.' },
  taglierino: { name: 'Taglierino di Wanda', dmg: 18, for: .1, fur: 1.9, sta: 9, reach: 1.45, arc: .95, speed: 1.38, poise: 9, crit: 1.5, una: 1, desc: 'Apriva seicento scatole a turno. Alle spalle e dopo una parata perfetta fa il 50% di danni in più.' },
  penna: { name: 'Penna di Righetti', dmg: 33, for: .55, fur: 1.45, sta: 18, reach: 2.6, arc: .9, speed: 1.02, poise: 22, firma: 1.2, desc: 'Ogni licenziamento firmato con questa rende il 20% di ore in più.' },
  // para: come ferma i colpi tenuta a due mani (senza scudo); due: moltiplicatore a due mani; gelo: secondi di rallentamento; spara: arma a distanza, si punta e si tira camminando
  timone: { name: 'Timone di transpallet', dmg: 50, for: 1.7, fur: 0, sta: 30, reach: 2.2, arc: 1.15, speed: .76, poise: 58, desc: 'Un metro e venti di ferro con due ruote in fondo. Portata 2500 chili, e adesso li porta addosso a qualcuno.' },
  ombrello: { name: 'Ombrello smarrito', dmg: 25, for: .25, fur: 1.1, sta: 14, reach: 2.0, arc: .8, speed: 1.1, poise: 17, para: { sta: .9, passa: .2, tempo: .2 }, desc: 'Manico di noce, otto stecche. Senza scudo si apre per parare: ferma i colpi molto meglio delle altre armi.' },
  formaggio: { name: 'Coltello da forma', dmg: 26, for: .7, fur: .7, sta: 17, reach: 1.75, arc: 1.7, speed: .98, poise: 24, due: 1.45, desc: 'Due manici, una lama di quaranta centimetri: apre le forme intere. A due mani fa il 45% di danno in più, e taglia largo.' },
  merluzzo: { name: 'Merluzzo surgelato', dmg: 34, for: 1.15, fur: .3, sta: 19, reach: 1.85, arc: 1.15, speed: .96, poise: 34, gelo: 4, desc: 'Intero, meno ventidue gradi. Chi lo prende in faccia resta rallentato per quattro secondi.' },
  prezzatrice: { name: 'Prezzatrice', dmg: 9, for: 0, fur: 1.5, sta: 9, reach: 9, arc: .5, speed: 1, poise: 5, una: 1, spara: 'etichetta', desc: 'Spara etichette fino a nove metri; tenendo premuto, tre di fila. Con cinque addosso il bersaglio è SCONTATO: per sei secondi subisce il 30% in più.' },
  megafono: { name: 'Megafono di Ivo', dmg: 22, for: .2, fur: 1.2, sta: 26, reach: 4.5, arc: .75, speed: 1, poise: 44, una: 1, spara: 'urlo', desc: 'Un urlo a ventaglio che sbilancia tutti quelli davanti. Tenendo premuto si prende fiato, e arriva più lontano.' },
  timbro: { name: 'Timbro del Direttore', dmg: 60, for: 1.9, fur: 0, sta: 33, reach: 2.3, arc: 1.2, speed: .72, poise: 64, desc: 'APPROVATO. Lentissimo, e quando arriva non si discute.' },
};
export const LETTERE = x => x >= 1.8 ? 'S' : x >= 1.3 ? 'A' : x >= .9 ? 'B' : x >= .5 ? 'C' : x >= .2 ? 'D' : x > 0 ? 'E' : '–';
// Scudi. sta: fiato speso per punto di danno parato; passa: quota che ferisce lo stesso; tempo: finestra della parata perfetta. Senza scudo l'arma si tiene a due mani e si para con quella.
export const SHIELDS = {
  cestino: { name: 'Cestino della spesa', sta: .95, passa: .12, tempo: .22, desc: 'Plastica rossa, manico di ferro. Leggero: la parata perfetta riesce più facilmente.' },
  cartello: { name: 'Cartello di Ornella', sta: .68, passa: .04, tempo: .15, desc: 'Assorbe quasi tutto e stanca poco. È ingombrante: per respingere serve più tempismo.' },
  // lento: velocita' con lo scudo al braccio; peso: fiato della schivata
  coperchio: { name: 'Coperchio da quaranta', sta: .85, passa: .15, tempo: .27, desc: 'Alluminio da rosticceria. Un po’ di botta passa, ma la parata perfetta è la più facile di tutte.' },
  sponda: { name: 'Sponda di carrello', sta: .5, passa: 0, tempo: .11, lento: .86, peso: 1.15, desc: 'Copre dalla spalla al ginocchio e ferma tutto. Rallenta il passo e appesantisce la schivata.' },
  vassoio: { name: 'Vassoio della mensa', sta: 1.05, passa: .22, tempo: .24, peso: .85, desc: 'Leggerissimo: la schivata costa il 15% di fiato in meno. Per parare, è pur sempre un vassoio.' },
  mani: { name: 'Nessuno scudo', sta: 1.15, passa: .34, tempo: .17, desc: 'Arma a due mani: colpi più forti, che sbilanciano. Parare con l’arma ferma meno.' },
};
export const DUE = { danno: 1.25, urto: 1.35 };
// Armature: si portano sopra la felpa. difesa: quota di danno tolta; peso: fiato della schivata
export const ARMORS = {
  divisa: { name: 'Divisa Eterna', difesa: 0, peso: 1, desc: 'Felpa rossa, taglia unica. Protegge dal freddo e dalle ambizioni.' },
  gilet: { name: 'Gilet alta visibilità', difesa: .08, peso: 1, desc: 'Ti vedono tutti, tranne chi decide i turni. Non pesa niente.' },
  giubbotto: { name: 'Smanicato da cella', difesa: .16, peso: 1.12, desc: 'Imbottito per meno venti. Attutisce i colpi e un po’ anche te.' },
  grembiule: { name: 'Grembiule da macellaio', difesa: .13, peso: 1.05, desc: 'Righe blu e bianche, tela pesante. Le macchie non vengono via, e nessuno ha mai chiesto di chi fossero.' },
  tuta: { name: 'Tuta antifreddo', difesa: .22, peso: 1.22, desc: 'Completo trapuntato per celle a meno quaranta, maniche e pantaloni compresi. Attutisce quasi tutto, e fa sudare.' },
  giacca: { name: 'Giacca da caporeparto', difesa: .06, peso: 1, ore: 1.15, desc: 'Presa a uno che è stato promosso. Protegge poco, ma ogni avversario rende il 15% di ore in più.' },
  maglia: { name: 'Corpetto in maglia d’acciaio', difesa: .27, peso: 1.35, desc: 'Tagliato per il banco macelleria. Ferma le lame. Schivare costa caro.' },
};
export const PINS = {
  tredici: { name: 'Tredicesima', desc: '+25% ore non pagate da ogni avversario.' },
  pausa: { name: 'Pausa sindacale', desc: 'Il fiato si recupera il 25% più in fretta.' },
  bollino: { name: 'Bollino d’oro', desc: 'Ogni avversario abbattuto restituisce 9 punti salute.' },
  carrello: { name: 'Gettone del carrello', desc: 'La schivata costa il 30% di fiato in meno.' },
  mese: { name: 'Dipendente del Mese', desc: '+18% danni quando la salute è piena.' },
  cardio: { name: 'Certificato medico', desc: 'Il caffè cura il 30% in più.' },
  guanti: { name: 'Guanti da cella', desc: 'Parare costa il 35% di fiato in meno.' },
  sciopero: { name: 'Spilla dello Sciopero', desc: '+30% danni sotto metà salute.' },
  pressa: { name: 'Pressa idraulica', desc: 'I colpi pesanti spezzano la postura il 40% più in fretta.' },
  ferie: { name: 'Ferie approvate', desc: 'Un caffè in più a ogni timbrata.' },
};
export const STATS = {
  tempra: ['Tempra', 'Salute massima'], fiato: ['Fiato', 'Riserva di fiato'], forza: ['Forza', 'Armi pesanti'], furbizia: ['Furbizia', 'Armi rapide'],
};
export const NOTES = {
  n1: ['Biglietto sul bancale', '«Se leggi questo sei in turno. Un tocco colpisce, tenere premuto colpisce più forte. Le spille che trovi vanno appuntate a mano, nell’Equipaggiamento. Se ti siedi alla timbratrice, si rialzano tutti. Compresi loro.» — S.'],
  n2: ['Volantino del 1998', 'SOTTOCOSTO! Solo per oggi! La data è stata corretta a penna. Poi ricorretta. Poi qualcuno ha scritto: «oggi».'],
  n3: ['Regolamento interno, art. 9', '«Il collaboratore che si ferma è un collaboratore che si domanda. Il collaboratore che si domanda è un ex collaboratore.»'],
  n4: ['Lettera di Ornella', '«Gentile Direttore, sono Dipendente del Mese da trecentotrentasei mesi. Mi chiedevo se fosse previsto un premio.» Risposta, timbrata in rosso: «IL PREMIO È IL MESE.»'],
  n5: ['Contratto di Bonifazi, pag. 41', '«…e l’esercizio non chiuderà finché un Direttore lo dirige. In caso di vacanza della carica, il primo che firma subentra.» La penna è legata al foglio con una catenella.'],
  n7: ['Fascicolo 0417', '«{nome}. Carotaggio motivazionale: negativo. Ferie richieste: 1. Ferie concesse: vedi allegato. L’allegato non esiste. Si consiglia di far sorridere il soggetto.» — Dott. F. Righetti'],
  n8: ['Registro della cella', '«−18,0. −18,4. −19,1. Ore 19:55: −19,55. Il pulsante UOMO IN CELLA suona in Direzione. In Direzione hanno abbassato il volume. Ho contato le mezzene: sono sempre una in più.» — turno del 17/4/98'],
  n9: ['Quaderno di Renato', '«Giorno 212. Nessuno cerca dove c’è cartone. Ho messo le ruote alla barricata: da dentro si sposta con un dito, da fuori neanche in quattro. Giorno 213. Mi hanno chiamato all’altoparlante. Per nome. Giorno 214. Era la mia voce.» — R., n. 0398'],
  n11: ['Cartello sulla serranda', '«Chiuso per ferie. Dal 12 al 26 agosto 1979.» Sotto, un foglio della Direzione: «Errore irripetibile. Il piano va murato. Costruire il nuovo negozio sopra, senza interrompere le vendite.»'],
  n10: ['Volantino di Natale 1978', '«Chi compra oggi ritrova tutto domani.» Sotto, a penna: «La corsia non si smonta. Il Direttore dice che finché è Natale non è ancora finito l’anno, e se non finisce l’anno non si paga la tredicesima.»'],
  n12: ['Orario della linea 47', '«Ultima corsa: 19:56.» Sotto, a matita, trattini in gruppi di cinque. Riempiono il foglio, poi la plastica, poi il palo.'],
  n13: ['Manuale della pressa, pag. 3', '«La pressa aspetta quattro secondi, poi spinge. Chi recupera oggetti dal vano lo fa nei quattro secondi.» Aggiunto a penna: «Renzo, 1996. Quasi cinque.»'],
  n14: ['Foglietto sotto la sdraio', '«Da quassù si vede casa mia. La luce in cucina è accesa dal 1998: l’ho lasciata io. Se sali anche tu, siediti dieci minuti. Nessuno li conta.» — S.'],
  n6: ['Tessera fedeltà di Gino', 'Bollini raccolti: 11.204. Bollini necessari: 11.205.'],
};
export const TALK = {
  samira: {
    first: ['{nome}. Sei in piedi. Allora le ferie te le hanno negate davvero.', 'Io sono il sindacato. Tutto il sindacato: gli altri li hanno promossi.', 'Bonifazi sta in Direzione, in fondo a tutto. Qui si passa un reparto alla volta: Corsie, cella frigorifera, Freschi.', 'Dai Freschi si entra in Serra. Il turno di notte lo fa Wanda, e tiene lei la chiave del Laboratorio Carni. Nel laboratorio c’è Nando. Un tempo dava via gli assaggi. Adesso affetta e basta.', 'Dietro Nando ci sono le Casse, e alle Casse c’è Ornella. Sorride. Tu non fidarti.', 'Portami nastro da pacchi e ti rinforzo gli attrezzi. Non si vince da soli, ma ben attrezzati si perde più tardi.', 'E tieni il mio gilet. Non te lo infilo io: sei adulto, apri l’Equipaggiamento e scegli cosa metterti.'],
    after: ['Hai battuto Ornella? Vent’anni che le tenevo il posto in mensa. Adesso ci siedo io, finché non finisce.', 'Col suo badge entri nel corridoio di servizio. La chiave degli uffici è in Baia di Carico: chiedila a Ivo, se ti sente. Poi il Nulla Osta: Righetti archivia le persone. Letteralmente. Poi la Direzione. Ascolta: quando Bonifazi cade, non firmare niente. Niente.'],
    idle: ['Nastro da pacchi. Tanto nastro. È così che si tiene insieme questo posto.'],
  },
  gino: {
    first: ['Scusi, giovane. È lei il quarantasei?', 'Io ho il quarantasette. Dal novantotto. Due etti di crudo, tagliato sottile.', 'Gli altri hanno smesso di aspettare qualcosa e hanno cominciato ad aspettare e basta. Lì si diventa vuoti, sa? Io ripeto: due etti, sottile. Tutti i giorni.', 'Tenga questo. Me l’ha dato un’infermiera, ma la pressione qui non ce l’ha più nessuno.'],
    idle: ['Due etti. Sottile. Se passa il quarantasei, gli dica che lo saluto.'],
  },
};

// clip, r = velocita' dopo il caricamento, wu = secondi di caricamento, hit = finestra di colpo (tempo del clip), end = fine,
// reach/arc = portata e semiampiezza, rm = moto dell'animazione, push = spinta extra, min/max = distanza utile
const D = { // colpi dei clienti, per attrezzo
  graffio: { clip: 'Zombie_Scratch', r: .95, wu: .7, hit: [.56, .72], end: 1.6, reach: 1.5, arc: .8, dmg: 16, push: .5, min: 0, max: 1.7 },
  schiaffo: { clip: 'Melee_Hook', r: .7, wu: .5, hit: [.22, .34], end: .46, reach: 1.45, arc: .8, dmg: 13, push: .6, min: 0, max: 1.7 },
  pugno: { clip: 'Punch_Cross', r: .8, wu: .6, hit: [.17, .28], end: .9, reach: 1.6, arc: .6, dmg: 20, push: .9, min: 0, max: 1.9 },
  spallata: { clip: 'Sword_Dash_RM', r: .75, wu: .75, hit: [.20, .40], end: 1.4, reach: 1.4, arc: .7, dmg: 26, rm: .6, min: 1.8, max: 3.6 },
  bastonata: { clip: 'Sword_Attack', r: .85, wu: .75, hit: [.36, .50], end: 1.45, reach: 2.05, arc: .55, dmg: 24, push: .6, min: 0, max: 2.4 },
  rovescio: { clip: 'Sword_Regular_A', r: .62, wu: .62, hit: [.18, .30], end: .43, reach: 1.95, arc: 1.05, dmg: 16, rm: .5, min: 0, max: 2.2 },
  cestata: { clip: 'Sword_Attack', r: .8, wu: .8, hit: [.36, .50], end: 1.45, reach: 1.7, arc: .7, dmg: 22, push: .8, min: 0, max: 2 },
  cestino: { clip: 'Sword_Regular_B', r: .62, wu: .6, hit: [.20, .33], end: .53, reach: 1.65, arc: 1.1, dmg: 15, rm: .6, min: 0, max: 1.9 },
  spinta: { walker: 'spinta', wu: .7, dur: .38, end: .75, reach: 1.7, arc: .55, dmg: 18, v: 4.4, min: 0, max: 2.6 },
  sbarra: { walker: 'sbarra', wu: .85, dur: .22, end: .95, reach: 1.75, arc: .6, dmg: 27, v: 1.2, min: 0, max: 1.9 },
};
// Colpi degli anziani (tools/clip_anziani.py): stessi tempi di preavviso, danno e portata degli altri, ma con il loro corpo.
const V = {
  bastonata: { ...D.bastonata, clip: 'Anziano_Bastonata', r: 1, hit: [.58, .74], end: 1.55 }, rovescio: { ...D.rovescio, clip: 'Anziano_Rovescio', r: .95, hit: [.50, .66], end: 1.12, rm: 0 },
  cestata: { ...D.cestata, clip: 'Anziano_Bastonata', r: 1, hit: [.58, .74], end: 1.55 }, cestino: { ...D.cestino, clip: 'Anziano_Rovescio', r: .95, hit: [.50, .66], end: 1.12, rm: 0 },
  schiaffo: { ...D.schiaffo, clip: 'Anziano_Schiaffo', r: .95, hit: [.34, .48], end: .82 }, graffio: { ...D.graffio, clip: 'Anziano_Presa' }, pugno: { ...D.pugno, clip: 'Anziano_Presa', r: 1.05, hit: [.54, .70], end: 1.4 },
};
const poi = (a, next, chance = 1) => ({ ...a, next, chance }), solo = a => ({ ...a, wu: .34, min: 99, max: 99 });
const lancio = (proj, dmg, o) => ({ clip: 'OverhandThrow', r: .85, wu: .55, fire: .36, end: 1.2, proj, dmg, min: 3.2, max: 12, ...o });
// Colpi dei boss (tools/clip_boss.py): la clip ha gia' carica, pausa, colpo e ritorno ai suoi tempi, letti da mosse.json. Senza min e max e' il seguito di una combo.
// next: il colpo dopo, sempre quello. next2: al suo posto in seconda fase, che allunga le combo gia' note invece di cambiarle.
const M = (clip, o) => { const [d, a, b] = MOSSE[clip]; return { clip, mia: true, r: 1, wu: a, hit: [a, b], end: d, rm: 1, min: 99, max: 99, ...o, wu: o.fire ?? o.hit?.[0] ?? a }; };
const P_ = 'Anziano_Passo_Loop', C_ = 'Anziano_Curvo_Loop', S_ = 'Anziano_Svelto_Loop', Z_ = 'Anziano_Zoppo_Loop';
// ronda, svelto, quiete: ogni copia ne prende una secondo dove sta, cosi' due clienti uguali non camminano uguali
const vacuo = { ronda: [C_, P_], svelto: [S_, Z_], quiete: ['Anziano_Attesa_Loop', 'Anziano_Schiena_Loop'], idle: 'Anziano_Attesa_Loop', speed: 1.05, see: 9, poise: 30, scale: 1, vacuo: true, hunch: .34 };
export const FOES = {
  // ---- dieci clienti vacui: persone consumate, armate di quello che hanno in mano
  pensionato: { ...vacuo, name: 'Il Quarantasei', hp: 74, ore: 55, weapon: 'bastone', hunch: .44, atk: [V.bastonata, poi(V.rovescio, 2, .35), solo(V.bastonata)] },
  pensionata: { ...vacuo, gonna: .58, name: 'La Signora del Deambulatore', hp: 88, ore: 75, speed: 1.0, poise: 44, walker: true, hunch: .46, scale: .97, atk: [D.spinta, D.sbarra] },
  volantini: { ...vacuo, name: 'Il Volantinaio', hp: 66, ore: 60, speed: 1.2, weapon: 'cestino', idle: 'Idle_Talking_Loop', hunch: .36, atk: [poi(V.cestino, 1, .4), V.cestata] },
  bigodini: { ...vacuo, gonna: .58, name: 'La Permanente', hp: 70, ore: 60, speed: 1.55, scale: .96, atk: [poi(V.schiaffo, 1), poi(solo(V.schiaffo), 2, .7), solo(V.schiaffo), V.graffio] },
  umarell: { ...vacuo, name: 'L’Umarell', hp: 90, ore: 75, see: 17, poise: 36, idle: 'Idle_FoldArms_Loop', speed: 1.3, scale: 1.03, weapon: 'bastone', hunch: .34, atk: [poi(V.rovescio, 1, .55), V.bastonata] },
  anguria: { ...vacuo, name: 'Quello dell’Anguria', hp: 150, ore: 110, speed: .95, poise: 55, scale: 1.08, hunch: .24, atk: [V.pugno, { ...D.spallata, dmg: 30 }, { ...V.graffio, dmg: 22 }] },
  vedova: { ...vacuo, gonna: .58, name: 'La Vedova', hp: 56, ore: 60, speed: .8, see: 6, poise: 20, scale: 1.02, weapon: 'bastone', hunch: .52, atk: [{ ...V.bastonata, wu: 1.0, dmg: 29 }, poi(V.rovescio, 0, .3)] },
  reclamo: { ...vacuo, name: 'Il Reclamo', hp: 84, ore: 80, see: 12, poise: 36, speed: 1.6, weapon: 'cestino', hunch: .30, atk: [poi(V.cestino, 1, .7), solo(V.cestata), V.cestata] },
  gattara: { ...vacuo, gonna: .58, name: 'La Gattara', hp: 82, ore: 80, speed: 1.45, see: 11, poise: 40, walker: true, hunch: .46, scale: .98, atk: [poi(D.spinta, 1, .4), { ...D.sbarra, wu: .7 }] },
  assaggi: { ...vacuo, name: 'L’Assaggiatore', hp: 125, ore: 95, speed: 1.1, poise: 40, scale: 1.05, hunch: .28, atk: [V.graffio, poi(V.pugno, 2, .5), solo(V.schiaffo)] },
  // ---- dipendenti
  scaffalista: { model: ['scaffalista', 'scaffalista2'], name: 'Scaffalista Responsabile', glow: '#9ad4ff', hp: 115, ore: 120, speed: 3.4, walk: 'Jog_Fwd_Loop', idle: 'Sword_Idle', see: 11, poise: 44, weapon: 'taglierino', scale: 1, strafe: true,
    atk: [{ clip: 'Sword_Regular_A', r: .72, hit: [.18, .30], end: .43, reach: 1.7, arc: .8, dmg: 16, push: 1, rm: 1, min: 0, max: 2.1, next: 1 }, { clip: 'Sword_Regular_B', wu: .34, r: .85, hit: [.20, .33], end: .53, reach: 1.7, arc: .9, dmg: 16, rm: 1, push: .5, min: 99, max: 99, next: 2, chance: .7 }, { clip: 'Sword_Regular_C', r: .95, hit: [.58, .72], end: 1.9, reach: 1.9, arc: .7, dmg: 27, rm: .8, min: 99, max: 99 }, { clip: 'Sword_Dash_RM', r: .78, hit: [.20, .40], end: 1.5, reach: 1.7, arc: .5, dmg: 22, rm: .9, min: 3, max: 5 }] },
  cassiera: { model: ['cassiera'], name: 'Cassiera Sorridente', glow: '#ff5a3a', hp: 70, ore: 95, speed: 2.7, walk: 'Jog_Fwd_Loop', idle: 'Idle_No_Loop', see: 15, poise: 24, scale: .97, ranged: true,
    atk: [lancio('moneta', 14, {}), { clip: 'Melee_Hook', r: .62, hit: [.22, .34], end: .46, reach: 1.5, arc: .8, dmg: 14, push: .4, min: 0, max: 1.8 }] },
  // ---- mini boss: tre colleghi
  nando: { name: 'Nando, Banco Salumi', glow: '#ff7a4a', mini: true, hp: 430, ore: 650, speed: 1.9, walk: 'Walk_Loop', idle: 'Zombie_Idle_Loop', see: 12, poise: 85, scale: 1.55, passo: 1, // legato e col grembiule: niente affondi da atleta (src/stance.js)
    ali: { perno: [0, 2.05, -.28, 1.15], da: [.47, .60], carica: [0, -.34], colpo: [0, .55] }, // i prosciutti dondolano dalla rastrelliera
    atk: [
      M('Nando_Fette_1', { reach: 3, arc: 1.1, dmg: 21, min: 0, max: 3.3, next: 1 }), M('Nando_Fette_2', { reach: 3, arc: 1.1, dmg: 21, next: 2 }), M('Nando_Fette_3', { reach: 3.25, arc: .7, dmg: 34 }),
      M('Nando_Mannaia_1', { reach: 3.25, arc: .7, dmg: 40, wave: 'carne', waveR: 4.6, min: 1, max: 4.2 }),
      M('Nando_Carica_1', { reach: 2.9, arc: .7, dmg: 34, min: 3.3, max: 9 })] },
  wanda: { name: 'Wanda, Turno di Notte', glow: '#b7ff8a', mini: true, hp: 380, ore: 600, speed: 2.6, walk: 'Walk_Formal_Loop', idle: 'Sword_Idle', see: 11, poise: 55, scale: 1.4, weapon: 'spazzolone', strafe: true,
    ali: { perno: [.10, 1.40, -.30, 1.30], da: [.16, .36], carica: [.16, -.30], colpo: [-.05, .50] },
    atk: [
      M('Wanda_Passata_1', { reach: 3.19, arc: 1.1, dmg: 20, min: 0, max: 3.4, next: 1 }), M('Wanda_Passata_2', { reach: 3.19, arc: 1.1, dmg: 20, next: 2 }), M('Wanda_Passata_3', { hit: [.78, 1.22], giro: [.70, 1.32], reach: 3.3, arc: 3.2, dmg: 28, schizza: 1 }),
      M('Wanda_Candeggina_1', { fire: .985, hit: undefined, da: 1, proj: 'candeggina', lob: true, pool: true, n: 2, spread: .34, dmg: 14, min: 3.6, max: 11 }),
      M('Wanda_Straccio_1', { reach: 3.19, arc: .8, dmg: 28, wave: 'acqua', waveR: 6.1, min: 1, max: 4.9 }),
      M('Wanda_Manico_1', { reach: 3.3, arc: .5, dmg: 26, min: 3, max: 6.5 })] },
  ivo: { name: 'Ivo, il Carrellista', glow: '#ffb03a', mini: true, hp: 470, ore: 750, speed: 2.1, walk: 'Push_Loop', idle: 'Push_Loop', see: 12, poise: 110, scale: 1.5, beacon: true,
    atk: [
      { charge: true, mia: true, clip: 'Ivo_Rincorsa_1', corre: 'Push_Loop', wind: 1.12, dur: 1.9, v: 8.4, reach: 2.58, arc: .7, dmg: 42, min: 3.8, max: 14, rec: 1.7 },
      M('Ivo_Carico_1', { reach: 3.1, arc: .7, dmg: 26, min: 0, max: 3.6, next: 2 }), M('Ivo_Carico_2', { reach: 3.2, arc: .7, dmg: 36, wave: 'timbro', waveR: 4.2 }),
      M('Ivo_Cesoia_1', { reach: 2.95, arc: 1.15, dmg: 30, min: 0, max: 3 }),
      M('Ivo_Spinta_1', { reach: 3.2, arc: .6, dmg: 30, min: 1.5, max: 5 })] },
  ornella: { title: 'Responsabile di Reparto', glow: '#ffe28a', name: 'Ornella, Dipendente del Mese', hp: 760, ore: 1500, speed: 2.5, walk: 'Walk_Formal_Loop', run: 'Sprint_Loop', idle: 'Idle_Shield_Loop', see: 99, poise: 95, scale: 1.4, weapon: 'spazzolone', shield: 'cartello', boss: 1, strafe: true,
    ali: { perno: [.12, 1.30, -.22, -9], da: [.22, .55], carica: [.30, -.22], colpo: [-.28, .42] }, // dieci braccia: si aprono mentre carica, si chiudono sul colpo
    atk: [
      M('Ornella_Turno_1', { reach: 3.25, arc: 1, dmg: 22, min: 0, max: 3.8, next: 1 }), M('Ornella_Turno_2', { reach: 3.25, arc: 1, dmg: 22, next: 2, next2: 7 }), M('Ornella_Turno_3', { reach: 3.5, arc: .8, dmg: 38 }),
      M('Ornella_Scatto_1', { reach: 3.1, arc: .7, dmg: 32, min: 3.8, max: 10 }),
      M('Ornella_Cartello_1', { reach: 2.6, arc: .8, dmg: 18, min: 0, max: 2.4, next: 5 }), M('Ornella_Cartello_2', { reach: 3.4, arc: .55, dmg: 28 }),
      M('Ornella_Applauso_1', { reach: 3.37, arc: 3.2, dmg: 34, wave: 'acqua', min: 0, max: 6.25, ph: 2 }),
      M('Ornella_Straordinario_3', { reach: 3.5, arc: .8, dmg: 34, next: 8 }), M('Ornella_Straordinario_4', { hit: [.76, 1.20], giro: [.68, 1.30], reach: 3.4, arc: 3.2, dmg: 30, schizza: 1 })] },
  righetti: { title: 'Responsabile Risorse Umane', glow: '#cfe0ff', name: 'Dott. Righetti, Risorse Umane', hp: 900, ore: 2200, speed: 2.2, walk: 'Walk_Formal_Loop', run: 'Jog_Fwd_Loop', idle: 'Idle_FoldArms_Loop', see: 99, poise: 90, scale: 1.68, weapon: 'penna', boss: 1, blink: true,
    ali: { perno: [.14, 1.34, -.26, -9], da: [.30, .62], carica: [.34, -.30], colpo: [-.30, .45] },
    atk: [
      M('Righetti_Affondo_1', { reach: 3.9, arc: .38, dmg: 32, min: 3.5, max: 10.3 }),
      M('Righetti_Firma_1', { reach: 3.75, arc: .85, dmg: 20, min: 0, max: 4.1, next: 2 }), M('Righetti_Firma_2', { reach: 3.75, arc: .9, dmg: 20, next: 3 }), M('Righetti_Firma_3', { reach: 4.1, arc: .42, dmg: 31, next2: 6 }),
      M('Righetti_Pratiche_1', { fire: .96, hit: undefined, proj: 'pratica', dmg: 15, n: 5, spread: .2, min: 4, max: 16, next: 5 }), M('Righetti_Pratiche_2', { fire: .76, hit: undefined, proj: 'pratica', dmg: 12, n: 4, spread: .2 }),
      M('Righetti_Protocollo_1', { reach: 3.62, arc: .9, dmg: 32, wave: 'carta', min: 0, max: 6.4, ph: 2 }), { clip: 'Idle_TalkingPhone_Loop', r: 1.3, fire: .9, end: 1.8, summon: 'reclamo', min: 0, max: 20, ph: 2, cd: 24 }] },
  direttore: { title: 'Il Direttore', glow: '#ff3a1a', name: 'Direttore Comm. Ettore Bonifazi', hp: 1180, ore: 5000, speed: 2.3, walk: 'Walk_Formal_Loop', run: 'Jog_Fwd_Loop', idle: 'Sword_Idle', see: 99, poise: 170, scale: 2, weapon: 'timbro', boss: 2,
    ali: { perno: [.20, 1.30, -.30, -9], da: [.32, .62], carica: [.22, -.26], colpo: [-.16, .40] },
    atk: [
      M('Direttore_Approvato_1', { reach: 4.23, arc: .75, dmg: 42, wave: 'timbro', min: 1.4, max: 5.3 }),
      M('Direttore_Respinto_1', { reach: 4.11, arc: 1.05, dmg: 23, min: 0, max: 4.8, next: 2 }), M('Direttore_Respinto_2', { reach: 4.11, arc: 1.15, dmg: 23, next: 3 }), M('Direttore_Respinto_3', { reach: 4.4, arc: .85, dmg: 38, wave: 'timbro', next2: 0 }),
      M('Direttore_Licenziamento_1', { reach: 3.9, arc: .7, dmg: 42, min: 5, max: 13.7 }),
      M('Direttore_Cartellini_1', { fire: 1.02, hit: undefined, proj: 'cartellini', dmg: 20, n: 3, spread: .22, min: 4.5, max: 16, ph: 2 }),
      M('Direttore_Timbratura_1', { reach: 4.11, arc: .9, dmg: 30, wave: 'timbro', waveR: 4.4, min: 0, max: 5, ph: 2, next: 7 }), M('Direttore_Timbratura_2', { reach: 4.11, arc: .9, dmg: 30, wave: 'timbro', waveR: 5, next: 8 }), M('Direttore_Timbratura_3', { reach: 4.11, arc: .9, dmg: 36, wave: 'timbro', waveR: 5.8 })] },
};

// Mondo: +x est, +z nord. Le stanze sono rettangoli [x0,x1,z0,z1].
// tinta: colore delle ombre e delle luci, saturazione, contrasto, quanta aria si vede (aria) e quanta resta a terra (bassa)
export const ROOMS = {
  magazzino: { r: [-14, 14, 30, 54], tinta: { ombre: '#8f9a9d', luci: '#fff0da', sat: .92, con: .46 }, name: 'Magazzino', sub: 'Dove il turno ricomincia', fog: '#1d211f', sky: '#b9c4b8', hi: 1.45, gnd: '#746a58', key: '#ffd9a0', floor: 'cemento', wall: 'lamiera' },
  corsie: { r: [-26, 26, -14, 29], tinta: { ombre: '#929e9a', luci: '#fffaee', sat: .90, con: .46 }, name: 'Le Corsie', sub: 'Sempre aperti. Per sempre.', fog: '#2a312e', sky: '#dcebe0', hi: 1.55, gnd: '#96907c', key: '#fff1d2', floor: 'piastrelle', wall: 'intonaco' },
  freschi: { r: [27, 46, -10, 26], tinta: { ombre: '#7f9cb0', luci: '#f0f9ff', sat: .92, con: .44, aria: 1.15 }, name: 'Reparto Freschi', sub: 'La catena del freddo non si spezza', fog: '#1c2c33', sky: '#c0e2ec', hi: 1.5, gnd: '#7d8f92', key: '#d5efff', floor: 'piastrelle', wall: 'maiolica' },
  cella: { r: [15, 38, 30, 46], tinta: { ombre: '#7c98b0', luci: '#e8f4ff', sat: .86, con: .46, aria: 1.5, bassa: 2.4 }, name: 'Cella Frigorifera', sub: 'Conservare al fresco, colleghi compresi', fog: '#4a626d', sky: '#c4e2ee', gnd: '#8ea3ab', key: '#d8efff', floor: 'cella', wall: 'pannello', ceil: 'pannello', gelo: .85, nebbia: .058, faro: { p: [31, 3.0, 44.4], c: '#ff2a18', w: 6 } },
  casse: { r: [-26, 26, -31, -15], tinta: { ombre: '#8c93a4', luci: '#ffe6bc', sat: .96, con: .46 }, name: 'Barriera Casse', sub: 'Cassa quattro in chiusura', fog: '#33291f', sky: '#ecd8b4', hi: 1.45, gnd: '#8f7a5e', key: '#ffd9a0', floor: 'piastrelle', wall: 'intonaco' },
  corridoio: { r: [-33, -28, -31, 41], tinta: { ombre: '#8b939c', luci: '#ffdcac', sat: .86, con: .62, aria: 1.2 }, name: 'Corridoio di Servizio', sub: 'Solo personale sorridente', fog: '#1a1a1c', sky: '#b0b3a6', hi: 1.35, gnd: '#6e6254', key: '#ffc78a', floor: 'cemento', wall: 'lamiera' },
  raccordo: { r: [-28, -15, 35, 41], name: 'Corridoio di Servizio', sub: '', like: 'corridoio' },
  personale: { r: [-58, -34, 8, 30], tinta: { ombre: '#8a9ab0', luci: '#f4f6ff', sat: .76, con: .44, aria: .8 }, name: 'Ufficio del Personale', sub: 'La sua pratica è in lavorazione', fog: '#262c30', sky: '#c9d5d8', hi: 1.5, gnd: '#8b8d88', key: '#e6efff', floor: 'moquette2', wall: 'intonaco', ceil: 'controsoffitto', quota: 3.9, nebbia: .030 },
  direzione: { r: [-64, -34, -31, -3], tinta: { ombre: '#a08084', luci: '#ffdca8', sat: .96, con: .48, aria: 1.2 }, name: 'Direzione', sub: 'Bussare. Attendere. Per sempre.', fog: '#2c1714', sky: '#eec49a', hi: 1.7, nebbia: .026, gnd: '#8c5442', key: '#ffb872', floor: 'moquette', wall: 'boiserie', sole: [5.5, 8.5, 5.5], forza: 1.35 },
  // Arene dei mini boss: una stanza ciascuna, vuota al centro, con la sagoma piu' alta ai bordi e una luce sola che comanda (sole = da dove viene, forza = quanto)
  laboratorio: { r: [27, 46, -29, -11], tinta: { ombre: '#8a8c9c', luci: '#ffeedd', sat: .98, con: .52, aria: 1.3 }, name: 'Laboratorio Carni', sub: 'Lavarsi le mani. Prima e dopo.', fog: '#23181a', sky: '#c9cfd6', hi: 1.05, gnd: '#7a5a56', key: '#ffe9d6', floor: 'piastrelle', wall: 'maiolica', nebbia: .034, sole: [-5.5, 8, -5], forza: 1.6, faro: { p: [36.5, 3.2, -28.4], c: '#ff2412', w: 7 } },
  baia: { r: [-41, -15, 42, 62], tinta: { ombre: '#7f90a8', luci: '#ffe2b4', sat: .92, con: .54, aria: 1.5 }, name: 'Baia di Carico', sub: 'Le consegne arrivano. Gli autisti no.', fog: '#141b24', sky: '#8fa3ba', hi: .95, gnd: '#5a5148', key: '#ffc98c', floor: 'cemento', wall: 'lamiera', nebbia: .032, sole: [4.5, 7.5, 7], forza: 1.6, faro: { p: [-28, 3.6, 61], c: '#ff8a1c', w: 7 } },
  serra: { r: [47, 67, 6, 26], tinta: { ombre: '#7894b8', luci: '#eaf6ff', sat: .90, con: .52, aria: 1.5 }, name: 'Serra Stagionale', sub: 'Tutto a metà prezzo. Tutto morto.', fog: '#101c26', sky: '#86a6c4', hi: 1.15, gnd: '#4d6456', key: '#bcd8ff', floor: 'cemento', wall: 'fuori', ceil: 'fuori', nebbia: .030, sole: [7, 8, -4.5], forza: 2.3 },
  sotto: { r: [19, 63, 48.5, 62], quota: 3.1, tinta: { ombre: '#7d8a80', luci: '#ffe6bc', sat: .92, con: .54, aria: 1.6 }, name: 'Sottocosto', sub: 'Piano meno uno. Quello che c’era prima.', fog: '#1f211a', sky: '#c4bf9a', hi: 1.3, gnd: '#5a5442', key: '#ffcf94', floor: 'cemento', wall: 'maiolica', nebbia: .046, sole: [3.2, 10, 4.2], forza: .9 },
  // Spogliatoi: da qui si comincia. Un percorso solo, ripiegato: armadietti, docce, corridoio degli armadi, porta sul magazzino
  spogliatoi: { r: [1, 13, 61, 68], quota: 3, tinta: { ombre: '#7f959a', luci: '#f2f6e4', sat: .84, con: .50, aria: .9 }, name: 'Spogliatoi', sub: 'Il turno comincia prima di timbrare', fog: '#1b2221', sky: '#bfd0c6', hi: 1.2, gnd: '#737a70', key: '#e4f0dc', floor: 'piastrelle', wall: 'maiolica', ceil: 'controsoffitto', nebbia: .038 },
  docce: { r: [-9, 0, 61, 68], quota: 3, name: 'Spogliatoi', sub: '', like: 'spogliatoi' },
  armadi: { r: [-9, 10, 55, 60], quota: 3, name: 'Spogliatoi', sub: '', like: 'spogliatoi' },
  // Fuori dal giro dei reparti (src/luoghi.js): la mensa si apre dal corridoio, fossa e tetto si raggiungono dalla Baia con una scala, il parcheggio si vede dalle vetrine delle casse e si apre alla fine
  mensa: { r: [-46, -34, -2, 7], quota: 3, tinta: { ombre: '#8f9a8c', luci: '#fff0cc', sat: .90, con: .44, aria: .8 }, name: 'Mensa Aziendale', sub: 'Pausa: dalle 13:00 alle 13:00', fog: '#25261f', sky: '#d8d4b4', hi: 1.45, gnd: '#85795e', key: '#ffe6b4', floor: 'piastrelle', wall: 'maiolica', ceil: 'controsoffitto', nebbia: .026 },
  fossa: { r: [-54, -43, 33, 44], tinta: { ombre: '#7f8a80', luci: '#ffd9a0', sat: .86, con: .58, aria: 1.7, bassa: 1.4 }, name: 'Fossa del Compattatore', sub: 'Quello che avanza finisce qui', fog: '#15160f', sky: '#9a9c80', hi: .9, gnd: '#57503e', key: '#ffbf7a', floor: 'cemento', wall: 'lamiera', nebbia: .052, faro: { p: [-48.5, 4.0, 37.2], c: '#ff5a18', w: 7 }, zitto: 1 },
  tetto: { r: [-65, -43, 48, 63], tinta: { ombre: '#7488a6', luci: '#ffd8c8', sat: .92, con: .56, aria: 1.6 }, name: 'Il Tetto', sub: 'L’insegna si vede da tutta la provincia', fog: '#10151e', sky: '#8296b4', hi: 1.0, gnd: '#4c4a50', key: '#b9cdf0', floor: 'cemento', wall: 'fuori', ceil: 'fuori', nebbia: .026, sole: [5, 8, 4], forza: 1.3, faro: { p: [-56, 2.6, 52], c: '#ff3018', w: 9 }, zitto: 1 },
  parcheggio: { r: [-26, 26, -50, -32], tinta: { ombre: '#7488a6', luci: '#ffe0b8', sat: .90, con: .56, aria: 1.6 }, name: 'Parcheggio Clienti', sub: 'Massimo novanta minuti', fog: '#131922', sky: '#8296b4', hi: 1.0, gnd: '#504a48', key: '#ffc890', floor: 'cemento', wall: 'fuori', ceil: 'fuori', facciata: 'cemento', nebbia: .026, sole: [-4, 8, 5], forza: 1.2, zitto: 1 },
};
// varchi: rettangolo scavato e, se serve, cosa lo chiude
export const DOORS = [
  { id: 'strisce', r: [-2.5, 2.5, 29, 30], axis: 'x', kind: 'strisce' },
  { id: 'cellac', r: [22.5, 25, 29, 30], axis: 'x', kind: 'strisce', muto: true, wall: 'pannello' }, // dalle Corsie ai Freschi si passa dalla cella
  { id: 'cella', r: [29, 33, 26, 30], axis: 'x', kind: 'strisce', muto: true, wall: 'pannello' },
  { id: 'gelata', r: [14, 15, 36, 39], axis: 'z', kind: 'scorre', side: 1, msg: 'Bloccata dal ghiaccio. Si apre solo da dentro.' },
  { id: 'casse', r: [-3, 3, -15, -14], axis: 'x', kind: 'serranda', side: -1, msg: 'Il motore è dall’altra parte.' },
  { id: 'badge', r: [-28, -26, -25, -21], axis: 'z', kind: 'porta', need: 'badge', msg: 'Serve il badge della caporeparto.' },
  { id: 'retro', r: [26, 27, -27.75, -26.5], axis: 'z', kind: 'anta', alta: 2.15, need: 'chiave', msg: 'Chiusa. La chiave ce l’ha Nando.' }, // dal laboratorio al retro delle casse
  { id: 'personale', r: [-34, -33, 17, 21], axis: 'z', kind: 'nebbia', need: 'uffici', msg: 'Serve la chiave degli uffici. Le chiavi le tiene la Baia di Carico.' },
  { id: 'direzione', r: [-34, -33, -19, -15], axis: 'z', kind: 'nebbia', need: 'nullaosta', msg: 'Serve il Nulla Osta delle Risorse Umane.' },
  { id: 'laboratorio', r: [42, 45, -11, -10], axis: 'x', kind: 'nebbia', need: 'lab', msg: 'Serve la chiave del laboratorio. Di notte la tiene Wanda, in Serra.' },
  { id: 'baia', r: [-32, -29, 41, 42], axis: 'x', kind: 'nebbia' },
  { id: 'serra', r: [46, 47, 14.5, 17.5], axis: 'z', kind: 'nebbia' },
  { id: 'banchina', r: [-15, -14, 46, 50], axis: 'z', kind: 'porta', side: -1, msg: 'Chiusa dall’altro lato.' },
  { id: 'mensa', r: [-34, -33, 1.75, 3], axis: 'z', kind: 'anta', alta: 2.15 },
  { id: 'uscita', r: [-3.5, 3.5, -32, -31], axis: 'x', kind: 'serranda', ferma: 1, msg: 'Il comando è in Direzione. È sempre stato in Direzione.' },
  ...[-18, -10.2, 10.2, 18].map((x, i) => ({ id: 'vetrina' + i, r: [x - 2.4, x + 2.4, -32, -31], axis: 'x', kind: 'vetrina' })), // non si aprono: ci si guarda attraverso
  { id: 'uscitas', r: [6.75, 8, 54, 55], axis: 'x', kind: 'anta', alta: 2.15 }, { id: 'arco1', r: [0, 1, 63, 65], axis: 'z', kind: 'aperto', alta: 2.4 }, { id: 'arco2', r: [-7.5, -6, 60, 61], axis: 'x', kind: 'aperto', alta: 2.4 }, // spogliatoi
];
// pavimento bagnato: x, z, raggio, quanto (1 = pozza piena)
export const BAGNATO = [
  [-5.5, 66.4, 2.6, 1], [-2.4, 62.2, 1.7, .9], [-6.8, 60.3, 1.5, .8], // docce
  [-30.5, 31, 3.4], [-30.8, 14, 2.6, .9], [-29.6, -6, 3], [-31, -24, 2.6, .9], [-21, 38, 3], // corridoio: tubi che perdono
  [36.5, 9, 4.2, .85], [30, 21, 3, .8], [40, -4, 3.4, .85], // freschi: condensa dei banchi
  [5, 45, 3, .85], [-8, 38, 3.4], [10, 34, 2.4, .8], [22, 38, 4], [30, 41, 4.5], // magazzino e cella
  [-31, 58.5, 4.2], [-22, 57.5, 3.2], [-27, 49, 2.6, .85], [27, 53, 2.6], [36, 59, 3.4], [46, 60.5, 2.8], [57.5, 57, 3.6], [53, 11, 3.4], [60, 19.5, 3.8, .9], [36.5, -20, 3.2, .85], // arene: pioggia dai portoni, irrigazione che perde, pavimento lavato
  [-9, -38.5, 4.6], [5, -43, 3.8], [18, -40.5, 4.2, .9], [-20, -46, 3.6], [0, -35, 3.2, .9], [-54, 54, 3.8], [-60.5, 60, 2.8, .9], [-47.5, 55.5, 2.6, .85], [-50, 41, 2.6, .9], // fuori piove; in fossa cola
  [-7, 9, 2.4, .8], [12, 24, 2.8, .85], [21, -6, 2.4, .8], [-16, -24, 3, .75], // corsie e casse
];
export const RISVEGLIO = { id: 'c0', p: [12.7, 64.25], ry: -Math.PI / 2, esce: 2.1 }; // l'armadietto 0417: si ricomincia da qui finche' non si timbra
export const CLOCKS = [
  { id: 'c1', p: [0, 53.8], ry: Math.PI, room: 'Magazzino' }, { id: 'c2', p: [45.8, 22], ry: -Math.PI / 2, room: 'Reparto Freschi' }, { id: 'c3', p: [-35.8, -1.8], ry: 0, room: 'Mensa Aziendale' },
];
// Scaffali finti e scale: giu = vano dietro lo scaffale, su = la stessa scala vista dal piano interrato. d = verso in cui si entra nel vano.
export const SCALE = [ // solo: il lato da cui si apre la prima volta (giu = dallo scaffale, su = dalla scala); senza, da tutti e due
  { id: 'fintow', giu: { stanza: 'corsie', r: [-27.5, -26, -5, -3.5], d: [-1, 0], vicini: [-1.38, -2.63, -3.88, 1.38, 2.63] }, su: { r: [17.5, 19, 54.5, 56], d: [-1, 0] } },
  { id: 'finton', solo: 'giu', giu: { stanza: 'raccordo', r: [-17.75, -16.25, 33.5, 35], d: [0, -1], vicini: [] }, su: { r: [35, 36.5, 47, 48.5], d: [0, -1] } },
  { id: 'fintoz', giu: { stanza: 'corsie', r: [-27.5, -26, 20.75, 22.25], d: [-1, 0], vicini: [] }, su: { r: [46, 47.5, 62, 63.5], d: [0, 1] } },
  { id: 'fintom', solo: 'su', giu: { stanza: 'magazzino', r: [14, 15.5, 50.25, 51.75], d: [1, 0], vicini: [] }, su: { r: [63, 64.5, 54.5, 56], d: [1, 0] } },
];
// Passaggi lontani fra loro: si fa in un attimo di buio. p = dove si arriva, c = cosa si tocca, ry = verso d'arrivo.
export const PASSI = [
  { id: 'botola', da: { c: [-39.7, 60.5], p: [-38.6, 59.2], ry: 2.2, t: 'Scendi nella fossa' }, a: { c: [-45, 43.6], p: [-45, 42.3], ry: Math.PI, t: 'Risali in Baia' } },
  { id: 'scala', da: { c: [-18.6, 42.5], p: [-18.6, 43.8], ry: 0, t: 'Sali sulla scala' }, a: { c: [-45, 49.9], p: [-45, 51.5], ry: -.6, t: 'Scendi in Baia' } },
];
for (const s of SCALE) for (const [v, su] of [[s.giu, false], [s.su, true]]) DOORS.push({ id: s.id + (su ? '_su' : '_giu'), r: v.r, axis: v.d[0] ? 'z' : 'x', kind: 'scala', wall: 'maiolica' });
const PIG = Math.PI; // la fila guarda il banco
export const SPAWNS = [ // tipo, x, z, direzione, opzioni
  ['pensionato', -5, 63.6, -Math.PI / 2, {}], ['cassiera', 7.1, 57.5, -Math.PI / 2, {}], // spogliatoi: uno di spalle, una che tira da lontano
  ['pensionato', 3.5, 41, 2], ['vedova', -7, 34, 1],
  ['pensionato', -3.5, 14.6, PIG, { fila: 0 }], ['pensionata', -3.45, 16.0, PIG, { fila: 1 }], ['pensionato', -3.6, 17.5, PIG, { fila: 2 }], ['bigodini', -3.4, 19.0, PIG, { fila: 3 }], ['pensionata', -3.55, 20.5, PIG, { fila: 4 }], ['volantini', 3.6, 4, 3.1], ['bigodini', -11, 16, 1], ['pensionata', 10.5, 2.4, 0], ['umarell', 23.6, 24, 2], ['scaffalista', 10.8, 5, 3.6], ['assaggi', -17.5, 4, 0], ['gattara', -10.6, -5, 1], ['anguria', 23.6, 8, -2], ['reclamo', 2.6, -11, 0], ['bigodini', 9.6, -11.4, 4], ['pensionato', 10.4, 17, 3],
  ['wanda', 61, 16, -1.57, { mini: true, drop: { lab: 1, pin: 'sciopero', arma: 'taglierino', nastro: 1 } }],
  ['volantini', 30, 13, 1.6], ['gattara', 42.5, 13, -1.6], ['anguria', 33, 6, 0], ['assaggi', 43, 4, -1.5], ['vedova', 29.8, 0, 1],
  ['pensionato', 24.4, 34.8, 1.2], ['bigodini', 21.6, 42.3, .5], ['reclamo', 35.2, 42.4, 3.7], ['pensionata', 34.6, 34.8, 2.4], ['scaffalista', 18.8, 33.2, 1.6],
  ['vedova', 25, 57.5, 1.2], ['cassiera', 35.4, 56.8, 3.1], ['umarell', 43.6, 52.4, 0], ['scaffalista', 45, 59.2, 1.6], ['gattara', 57.4, 54, 3.1], ['pensionato', 59.4, 59, 3.6],
  ['nando', 36.5, -22, .0, { mini: true, drop: { chiave: 1, arma: 'mannaia', corazza: 'maglia' } }],
  ['scaffalista', -30.5, -12, 0], ['cassiera', -30.5, -2, 3.1], ['reclamo', -30.5, 15, 3], ['umarell', -30.5, 27.6, 3.1], ['cassiera', 15.4, -21.2, -1.6], ['scaffalista', -30.5, 24.2, 3.1],
  ['ivo', -28, 55, 3.14, { mini: true, drop: { uffici: 1, pin: 'mese', nastro: 4, arma: 'megafono' } }],
  ['umarell', -46.4, 39.2, -2.6], ['anguria', -49.6, 40.6, 2.4], // fossa: uno guarda la pressa lavorare
  ['gattara', -54.5, 58.5, .6], ['scaffalista', -61.4, 54.6, 1.2], // tetto
  ['ornella', -12, -23, 1.57, { boss: true, drop: { badge: 1, scudo: 'cartello' } }], ['righetti', -52, 19, 1.57, { boss: true, drop: { nullaosta: 1, arma: 'penna' } }], ['direttore', -55, -17, 1.57, { boss: true, drop: { arma: 'timbro', nastro: 3 } }],
];
// Ogni cosa sta dove qualcuno l'ha lasciata. su = [altezza del ripiano, verso]; senza su e' a terra. Regola del ritmo: nel primo reparto niente che potenzi gli attrezzi;
// il nastro comincia dalle corsie (1 rotolo per volta sulla via, 2 dietro un segreto o un rischio). Totale 10 rotoli piu' 5 dai colleghi: un attrezzo al massimo (9) e un secondo a +4.
export const LOOT = [
  // spogliatoi: prima l'arma, poi lo scudo
  { id: 'a1', p: [1.42, 61.75], su: [0, Math.PI / 2], it: { arma: 'spazzolone' } }, { id: 'a2', p: [-3.75, 59.2], su: [.456, Math.PI / 2], it: { scudo: 'cestino' } },
  // magazzino: si impara a leggere, a raccogliere e a spendere le ore
  { id: 'n1', p: [6.9, 47.6], su: [1.228, -.7], note: 'n1' }, { id: 'l2', p: [8.7, 41.6], su: [.146, -.8], it: { ore: 200 } },
  // corsie: il primo nastro sul bancale ancora da fasciare; la divisa accanto ai carrelli; le cialde vicino alla macchinetta
  { id: 'l4', p: [24.4, -11.3], su: [.146, -1.57], it: { nastro: 1 } }, { id: 'l5', p: [24.93, 1.0], su: [.946, -1.57], it: { pin: 'carrello' } }, { id: 'l6', p: [20.4, 28.2], it: { caffe: 1 } }, { id: 'l3', p: [-25.2, 25.15], su: [1.228, 3.14], it: { arma: 'baguette' } },
  { id: 'n2', p: [-3.6, 26.6], note: 'n2' }, { id: 'n3', p: [20.86, -11.95], su: [.795, 0], note: 'n3' },
  { id: 'n9', p: [18.4, 20.2], note: 'n9' }, { id: 'l25', p: [15.4, 13.4], it: { nastro: 2 } }, // il nastro con cui Renato ha chiuso la barricata
  { id: 'e1', p: [9.2, 22.8], su: [.528, .5], it: { arma: 'prezzatrice' } }, { id: 'e2', p: [-12.6, 27.05], su: [0, 3.14], it: { scudo: 'sponda' } },
  { id: 'n10', p: [-24.4, 16.6], note: 'n10' }, { id: 'l26', p: [-23.0, 14.3], it: { ore: 1000 } }, // sotto l'albero
  // freschi e cella
  { id: 'l8', p: [31, -9.45], su: [.901, 0], it: { pin: 'pausa' } }, { id: 'l7', p: [43.9, 24.6], su: [1.347, 3.14], it: { nastro: 1 } }, { id: 'n6', p: [39.2, 24.6], note: 'n6' },
  { id: 'l20', p: [17.9, 30.62], su: [.906, 0], it: { corazza: 'giubbotto' } }, { id: 'l19', p: [33.4, 43.9], it: { pin: 'guanti' } }, { id: 'n8', p: [22.2, 32], note: 'n8' },
  { id: 'e3', p: [33.4, 34.5], it: { arma: 'merluzzo' } }, { id: 'e4', p: [35.6, -8.62], su: [1.275, 0], it: { arma: 'formaggio' } }, { id: 'e5', p: [40.2, -8.62], su: [1.275, 0], it: { scudo: 'coperchio' } }, { id: 'e6', p: [44.98, -23.55], su: [.875, -1.57], it: { corazza: 'grembiule' } },
  { id: 'e7', p: [-6.4, -18.4], su: [.926, 1.57], it: { arma: 'ombrello' } }, // oggetti smarriti
  // casse
  { id: 'l15', p: [-12.7, -18.6], su: [.915, 0], it: { pin: 'bollino' } }, { id: 'n4', p: [6.2, -18.6], su: [.915, 0], note: 'n4' },
  // corridoio, baia, personale
  { id: 'l12', p: [-31.85, 11.4], su: [.459, 1.57], it: { pin: 'tredici' } }, { id: 'n5', p: [-28.5, -9.6], su: [1.228, -1.57], note: 'n5' }, { id: 'l23', p: [-22.4, 42.8], su: [1.166, 0], it: { nastro: 2 } },
  { id: 'l17', p: [-57.6, 27.6], su: [1.03, 1.57], it: { nastro: 2 } }, { id: 'l18', p: [-34.52, 14.4], su: [.457, -1.57], it: { caffe: 1 } }, { id: 'n7', p: [-46.9, 26.86], su: [.762, 3.14], note: 'n7' },
  { id: 'e8', p: [-22, 52], it: { arma: 'timone' } }, { id: 'e9', p: [-45.8, 26.4], su: [.745, 1.5], it: { scudo: 'vassoio' } }, { id: 'e10', p: [-56.1, 18.34], su: [.745, 1.57], it: { corazza: 'giacca' } },
  // fossa, tetto, parcheggio
  { id: 'l30', p: [-48.5, 34.95], it: { pin: 'pressa' }, mobile: 1 }, { id: 'n13', p: [-44.2, 37.4], note: 'n13' }, { id: 'l31', p: [-62.9, 61.9], it: { pin: 'ferie' } }, { id: 'n14', p: [-61.2, 61.9], note: 'n14' }, { id: 'n12', p: [2.4, -48.3], note: 'n12' },
  // il negozio sepolto
  { id: 'n11', p: [59.6, 50.6], note: 'n11' }, { id: 'l27', p: [55.2, 49.9], it: { caffe: 1 } }, { id: 'l29', p: [37.4, 54.8], su: [.915, 0], it: { nastro: 2 } }, { id: 'e11', p: [44, 57], it: { corazza: 'tuta' } },
];
export const NPCS = [{ id: 'samira', p: [8.6, 49.6], ry: -2.4, clip: 'Idle_FoldArms_Loop', poi: { se: 'ornella', p: [-39.0, 3.3], ry: 1.75 } }, { id: 'gino', p: [36.4, 22.6], ry: 2.6, clip: 'Idle_Talking_Loop' }];
export const levelCost = l => Math.round(90 + 45 * l + 7 * l * l);
export const upCost = l => ({ nastro: 1 + (l > 1) + (l > 3), ore: 150 + 220 * l });

// l'arma che arriva col tasto Cambia: la riserva scelta nell'equipaggiamento, altrimenti la prima diversa
export const prossimaArma = S => S.riserva && S.riserva != S.arma && S.armi.includes(S.riserva) ? S.riserva : S.armi.find(k => k != S.arma);
