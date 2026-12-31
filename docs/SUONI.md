# Suoni

- `tools/voci.py` registra annunci e battute da `src/voci.js` e li riascolta con un riconoscitore vocale.
- `tools/suoni.py` monta colpi, passi, versi e fondi a strati e scrive `assets/suoni/suoni.mp3` e `src/suoni.js`.
- `node tools/test/suoni.cjs` controlla nomi, allineamento, rotazione delle varianti, colpi e annunci veri, e registra il mix.
- `src/audio.js`: ogni suono parte da un punto della scena (lato, distanza, muri, riverbero del reparto). Annunci e musichetta escono dagli altoparlanti del soffitto.

## Provenienza

Annunci: Kokoro-82M (Apache 2.0), con `tools/voci.py`. Battute di clienti e colleghi, lamenti compresi: Qwen3-TTS 1.7B VoiceDesign (Apache 2.0), con `tools/battute.py`: ogni riga ha una persona descritta a parole (età, fiato, umore, accento), si registrano più prese e si tiene la più comprensibile e più viva.

Registrazioni di base, tutte CC0, da opengameart.org: *37 hits/punches*, *8 wet squish/slurp impacts*, *35 wooden cracks/hits/destructions* (Independent.nu), *50 RPG sound effects* (Kenney), *100 CC0 SFX* 1 e 2, *100 CC0 metal and wood SFX*, *80 CC0 RPG SFX*, *80 CC0 creature SFX* (rubberduck), *Different steps* (TinyWorlds).

Materiali, passi, fendenti, vetri, lattine e serrande vengono da registrazioni vere di freesound.org raccolte in FSD50K, solo quelle CC0. Autori e numeri: 14FPanskaKremenakova_Marie 418523; akennedybrewer 389170; Alteration 191489; Anthousai 398983, 398988, 406071, 406073, 406074, 406076, 406274, 406275, 406277, 406278; bdunis4 271456; Bexhillcollege 272065; C_Rogers 203370; cabled_mess 352066; chrillz3r 336541; Clurky 426266; daboy291 138058, 138093, 138095; dansotak 137708; deleted_user_6479820 395264, 395265, 395266; Dinsfire 169628; DJ Burnham 141680; djtiii 218821; Glitchedtones 322407; guamorims 391362; hmilleo 412542; humanoide7000 329744; ihitokage 395336, 395339, 395341, 395342, 395353, 395423; inseedee 394732; JarredGibb 263905; JoeNovice 215472, 215473, 215476; jsbarrett 321139; juanj105 430702; KieranKeegan 418229; kijjaz 378867, 378868; kyles 406197; ldezem 386222, 386226; Link-Boy 414848; lwdickens 269004; megashroom 391492, 391493, 391494; meggiepie 389690; memuse 280205; mickyman5000 340493, 340494, 340583; newagesoup 369073, 369074, 369075, 369085, 369106, 369109, 369123; opriema 400188; OwlStorm 320139; Reitanna 343955; Roxis_Boy 401619; RutgerMuller 51161; s-cheremisinov 402194, 402195, 402196, 402197, 402203, 402209, 402238, 402262; SachSmythe 425824; Soundscape_Leuphana 209656; SoundsForHim 412857; Spankous 245410; SpliceSound 156578; ssierra1202 391948, 391949; vmgraw 235615; wormer2 415668, 417752.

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
