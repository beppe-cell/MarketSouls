// npm run pubblica -> dist/ pronta da pubblicare: senza sorgenti pesanti (hi), senza modelli che nessuno carica, con modelli e pezzi compressi.
import { build } from 'vite'; import fs from 'node:fs'; import path from 'node:path'; import { gzipSync } from 'node:zlib';
await build({ logLevel: 'error', build: { outDir: 'dist', emptyOutDir: true } });
const D = 'dist', tutti = d => fs.readdirSync(d, { withFileTypes: true }).flatMap(e => e.isDirectory() ? tutti(path.join(d, e.name)) : [path.join(d, e.name)]);
fs.rmSync(`${D}/hi`, { recursive: true, force: true }); for (const n of ['pensionata2', 'pensionato2']) fs.rmSync(`${D}/${n}.glb`, { force: true });
if (!fs.existsSync(`${D}/custom/elenco.json`)) { fs.mkdirSync(`${D}/custom`, { recursive: true }); fs.writeFileSync(`${D}/custom/elenco.json`, '[]'); }
let prima = 0, dopo = 0; for (const f of tutti(D)) { const b = fs.readFileSync(f); if (/\.woff$/.test(f)) { fs.rmSync(f); continue; } prima += b.length; let z = b; if (/\.(glb|bin)$/.test(f)) { z = gzipSync(b, { level: 9 }); fs.writeFileSync(f, z); } dopo += z.length; }
console.log(`${tutti(D).length} file, ${(prima / 1e6).toFixed(1)} -> ${(dopo / 1e6).toFixed(1)} MB`);
