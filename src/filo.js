// Gira in un filo a parte: scioglie i file compressi senza fermare il gioco.
import { sciogli, MAGIA } from './fili.js';
export async function apri(b) {
  const u = new Uint8Array(b, 0, 2); if (u[0] == 0x1f && u[1] == 0x8b) b = await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  return new DataView(b).getUint32(0, true) == MAGIA ? sciogli(b) : b;
}
if (typeof WorkerGlobalScope != 'undefined') onmessage = async e => { const [id, b] = e.data; try { const r = await apri(b); postMessage([id, r], [r]); } catch (x) { postMessage([id, null, String(x)]); } };
