// Testi letti ad alta voce. tools/voci.py li registra: dopo una modifica va rilanciato, altrimenti si sente la frase vecchia.
// Gli annunci escono dagli altoparlanti del soffitto; s = voce femminile, n = maschile.
export const ANNUNCI = [
  ['s', 'Si avvisa la gentile clientela che il supermercato chiude tra cinque minuti.'],
  ['s', 'Il dipendente zero quattro uno sette è atteso in direzione. Con le sue cose.'],
  ['s', 'Oggi in offerta: tre ore di straordinario al prezzo di zero.'],
  ['n', 'Ricordiamo ai collaboratori che il sorriso è parte integrante della divisa.'],
  ['s', 'La pentola in omaggio è momentaneamente esaurita. Continuate a raccogliere.'],
  ['s', 'Cassa quattro in apertura. Cassa quattro in chiusura.'],
  ['s', 'Un bambino di nome Gino attende i genitori al banco informazioni. Ha settantanove anni.'],
  ['n', 'Si ricorda che le pause sono un diritto. I diritti sono momentaneamente esauriti.'],
  ['s', 'La gentile clientela è pregata di non nutrire i dipendenti.'],
  ['n', 'Il turno di notte è confermato. Anche quello di giorno. Anche quello di notte.'],
];
// la prima volta che si entra in un reparto
export const ENTRATE = {
  corsie: ['s', 'Benvenuti. Siamo aperti da sempre. Per uscire, chiedere al personale.'],
  freschi: ['s', 'Al reparto freschi si serve il numero quarantuno. Il numero quarantuno non risponde.'],
  cella: ['n', 'Si prega di chiudere la porta della cella frigorifera. Chi è dentro resti dentro.'],
  casse: ['s', 'Si invitano i clienti a mettersi in fila. La fila è una sola, ed è molto lunga.'],
  personale: ['n', 'Ufficio del personale. La sua domanda è stata ricevuta. La risposta è no.'],
  direzione: ['n', 'Il direttore la riceve subito. Si accomodi. Non tocchi niente.'],
};
// frasi dette da chi ti ha visto: escono dalla bocca, a rotazione
export const BATTUTE = {
  clientef: ['C’ero prima io, giovanotto.', 'Mi scusi, lei lavora qui?', 'Ai miei tempi costava la metà.', 'Voglio parlare con il direttore.', 'Dove avete spostato il latte?', 'Mi manca solo un bollino.'],
  clientem: ['Guardi che c’è una fila.', 'Mi apre un’altra cassa?', 'Ieri era in offerta.', 'Ho soltanto due cose.', 'Mi faccia passare, per cortesia.', 'Io lo scontrino non ce l’ho.'],
  collegaf: ['Sei di nuovo in ritardo.', 'Torna subito al tuo posto.', 'Qui siamo una famiglia.', 'Sorridi, ci guardano.'],
  collegam: ['Il turno non è finito.', 'Non hai timbrato il cartellino.', 'Lo facciamo per la squadra.', 'Hai finito di riposare?'],
};
