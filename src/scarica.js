// Modelli e pezzi: nella versione pubblicata sono compressi (tools/pubblica.mjs) ma tengono lo stesso nome; si riconoscono dai primi due byte.
export async function scarica(url) {
  const r = await fetch(url); if (!r.ok) throw Error(`${url} ${r.status}`); const b = await r.arrayBuffer(), u = new Uint8Array(b, 0, 2);
  return u[0] == 0x1f && u[1] == 0x8b ? new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer() : b;
}
