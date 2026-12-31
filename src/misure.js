// Lato massimo delle immagini: sul telefono i pavimenti, che si guardano da vicino, restano a 1024, il resto scende. Le stesse misure le usa tools/pubblica.mjs per preparare i file del telefono.
const PAVIMENTI = /^(piastrelle|cemento|cella|moquette)_|^(sporco|ritratti|manifesti|volantino)$/;
export const latoSuperficie = (f, tel) => f == 'prodotti' ? 2048 : tel && !PAVIMENTI.test(f) ? 512 : 1024;
// immagini dei modelli: quella di ruvidita' e occlusione e' morbida, basta la meta'
// lato di partenza: il protagonista riempie sempre lo schermo e ha immagini piu' fitte degli altri
export const latoBase = (chi, tel) => chi == 'tobia' ? (tel ? 1536 : 3072) : tel ? 1024 : 2048;
export const latoModello = (max, orm, tel) => tel && orm ? max / 2 : max;
