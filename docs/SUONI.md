# Suoni

- `tools/voci.py` registra annunci e battute da `src/voci.js` e li riascolta con un riconoscitore vocale.
- `tools/suoni.py` monta colpi, passi, versi e fondi a strati e scrive `assets/suoni/suoni.mp3` e `src/suoni.js`.
- `node tools/test/suoni.cjs` controlla nomi, allineamento, rotazione delle varianti, colpi e annunci veri, e registra il mix.
- `src/audio.js`: ogni suono parte da un punto della scena (lato, distanza, muri, riverbero del reparto). Annunci e musichetta escono dagli altoparlanti del soffitto.

## Provenienza

Voci: Kokoro-82M (Apache 2.0). Registrazioni di base, tutte CC0, da opengameart.org: *37 hits/punches*, *8 wet squish/slurp impacts*, *35 wooden cracks/hits/destructions* (Independent.nu), *50 RPG sound effects* (Kenney), *100 CC0 SFX* 1 e 2, *100 CC0 metal and wood SFX*, *80 CC0 RPG SFX*, *80 CC0 creature SFX* (rubberduck), *Different steps* (TinyWorlds).

## Musica

I sei brani ci sono, in `assets/musica/`. Per cambiarne uno: `python tools/musica.py nome=file.mp3` taglia i silenzi, cerca i due punti piu' simili per il ciclo, lascia tre secondi di coda, porta il volume a -16 LUFS e aggiorna `MUSICHE` in `src/suoni.js`. Nel gioco il ciclo si chiude sovrapponendo la coda all'inizio (`gira` in `src/audio.js`). Controllo: `node tools/test/musica.cjs [inizio|muzak|vuoto|boss1|boss2|resto|rotti]`.

## Richieste usate per Suno

Se un file manca o non parte, il gioco usa un tema sintetizzato.
Per tutti: modalita' Custom, **Instrumental acceso**, casella del testo vuota, scaricare MP3. La licenza d'uso commerciale va controllata nel piano Suno in uso.

**muzak.mp3** (corsie, freschi, casse)
> 1978 Italian supermarket muzak, easy listening bossa nova, cheesy Hammond organ lead, soft vibraphone, nylon guitar, brushed drums, warm worn tape, slightly detuned, wow and flutter, polite and hollow, faintly unsettling, steady dynamics, no build-up, seamless loop, 92 bpm, C major, instrumental

**vuoto.mp3** (magazzino, cella, corridoi)
> dark ambient, empty supermarket at night, low electrical drone, distant detuned vibraphone notes, bowed metal, refrigerator hum, long reverb, very sparse, no percussion, no melody, dread and loneliness, seamless loop, 50 bpm, A minor, instrumental

**boss1.mp3** (colleghi e responsabili)
> gothic boss battle, aggressive low strings ostinato, distorted Hammond organ, pounding timpani and metal shelf percussion, cash register hits as rhythm, choir stabs without words, relentless, dark fantasy orchestral with 1970s Italian horror prog, no intro, seamless loop, 126 bpm, D minor, instrumental

**boss2.mp3** (Direttore e Righetti)
> epic tragic final boss, huge pipe organ, slow heavy brass, solo cello lament, wordless choir, tolling bell, a broken supermarket bossa nova melody returning in minor, 1970s Italian giallo horror influence, majestic and exhausted, no intro, seamless loop, 104 bpm, C minor, instrumental

**fine.mp3** (finali; non si ripete)
> bittersweet ending theme, solo upright piano, soft vibraphone, warm string quartet, tape hiss, dawn after an endless night shift, tired hope, 1970s Italian film score, slow, gentle ending, 66 bpm, F major, instrumental

**titolo.mp3** (schermata iniziale)
> melancholic title theme, lonely Hammond organ playing a slow supermarket jingle in minor, distant choir pad, deep sub drone, church-like reverb, 1970s Italian soundtrack, dark and dignified, seamless loop, 60 bpm, A minor, instrumental
