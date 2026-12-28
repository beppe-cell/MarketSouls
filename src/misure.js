// Lato massimo delle immagini: sul telefono i pavimenti, che si guardano da vicino, restano a 1024, il resto scende. Le stesse misure le usa tools/pubblica.mjs per preparare i file del telefono.
const PAVIMENTI = /^(piastrelle|cemento|cella|moquette)_|^(sporco|ritratti)$/;
export const latoSuperficie = (f, tel) => tel && !PAVIMENTI.test(f) ? 512 : 1024;
// immagini dei modelli: quella di ruvidita' e occlusione e' morbida, basta la meta'
export const latoModello = (max, orm, tel) => tel && orm ? max / 2 : max;
