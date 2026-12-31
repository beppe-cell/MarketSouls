// Testi letti ad alta voce. tools/voci.py registra gli annunci, tools/battute.py le battute: dopo una modifica va rilanciato, altrimenti si sente la frase vecchia.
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
  clientef: ['Eh, scusi... scusi! C’ero prima io, eh.', 'Scusi, eh... ma lei ci lavora, qui?', 'Ma quanto costa? Mamma mia... prima costava la metà.', 'No, no, no. Io voglio parlare col direttore.', 'Ma il latte... dove l’avete messo, il latte?', 'Mi manca un bollino. Uno solo, eh!', 'Piano, piano! Che ho l’anca nuova.', 'Eh, mio marito m’aspetta in macchina... da stamattina.', 'Ma non c’è nessuno che lavora, qua dentro?', 'Senta... ma la cassa, è aperta o no?'],
  clientem: ['Oh! Guardi che c’è la fila, eh.', 'Ma un’altra cassa... la aprite, o no?', 'Eh no, eh. Ieri era in offerta.', 'Ho due cose. Due! Mi fa passare?', 'Ma che scontrino... io non ce l’ho, lo scontrino.', 'Permesso... permesso! Devo passare.', 'Aspetti, aspetti... che conto le monetine.', 'Senta... il pane di ieri, ce l’ha?', 'Ma lei lo sa da quanto aspetto, io?', 'Eh, una volta, qui... era tutta campagna.'],
  lamentof: ['Aah! Ah... ahi ahi ahi.', 'Oh... oh, Madonna mia...', 'Uuh... basta, basta...', 'Ahi! Eeh... che male.'],
  lamentom: ['Aah! Uuh...', 'Oh... oh, mamma mia...', 'Eeh... no, no... basta.', 'Ahia! Ah... che botta.'],
  collegaf: ['Oh, sei in ritardo. Di nuovo.', 'Dai, torna al tuo posto... ti prego.', 'Qui siamo una famiglia, no?', 'Sorridi. Dai, sorridi... ci guardano.', 'Io il turno lo finisco. Lo finisco sempre.'],
  collegam: ['Guarda che il turno mica è finito.', 'Non hai timbrato. Ti ho visto, sai?', 'E dai, fallo per la squadra.', 'Hai finito di riposarti, eh?', 'Se lo sa il capo... se lo sa il capo è finita.'],
};
