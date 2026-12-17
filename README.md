# Vitatracker — dieta, palestra e visite mediche in un'unica app

- `index.html`: cornice dell'app (barra Oggi · Palestra · Piano · Spesa · Progressi · Visite), login Firebase e sincronizzazione dei dati tra dispositivi
- `diet/`: piano alimentare adattivo con registro pasti (sorgenti in `diet/src`, tabella alimenti in `diet/src/foods.py`; `python3 build.py` dentro `diet/`)
- `gym/`: scheda palestra A/B/C con schema muscolare e Progressi per esercizio (carico massimo e massimale stimato di ogni allenamento). **Quando si modifica la scheda non cambiare mai l'`id` di un esercizio**: lo storico dei carichi è legato all'id (per un esercizio rinominato/sostituito usare `was: ['id-vecchio']`). Gli esercizi presenti in più giorni hanno storico e carichi proposti separati per giorno.
- `visite/`: archivio di visite e referti per Berto e Pesca, andamento dei valori, domande a Claude
- `config.js`: configurazione web pubblica di Firebase
- `firestore.rules`: regole Firestore (ogni utente vede solo i suoi dati: `users/{uid}/state/{diet,gym,visite}`, `users/{uid}/referti/*`, `users/{uid}/jobs/*`). **Vanno pubblicate a mano** nella console Firebase → Firestore → Regole: finché non lo fai, dieta e palestra si sincronizzano lo stesso ma le visite restano sul dispositivo e Claude non può leggere le foto.

Netlify: branch `main`, nessun build command, publish directory `/`.

## Crediti
Lo schema muscolare usa i poligoni di [react-body-highlighter](https://github.com/giavinh79/react-body-highlighter) (MIT, © GV79).
Le foto degli esercizi nuovi (chest press, panca inclinata manubri, rotazioni esterne, Pallof press, pulley, farmer walk, iperestensioni, reverse curl; il suitcase carry usa le foto del farmer walk) vengono da [free-exercise-db](https://github.com/yuhonas/free-exercise-db) (Unlicense, pubblico dominio).

## Notifiche del cronometro

- `sw.js` (service worker) mostra la notifica; `manifest.webmanifest` e le icone permettono di aggiungere l'app alla schermata Home (su iPhone le notifiche web funzionano solo così).
- `netlify/functions/timer.mjs` è una funzione in background senza dipendenze: riceve la subscription e i secondi del recupero, aspetta, controlla su Firestore (documento `gym`, campo `timer`) che il cronometro non sia stato saltato o cambiato e manda la push (Web Push cifrata aes128gcm + VAPID, solo `node:crypto`).
- Variabili d'ambiente su Netlify: `VAPID_PUBLIC`, `VAPID_PRIVATE` (segreta).

## Ricette

`diet/src/ricette.py` genera `ric.json` (109 ricette). Le idee vengono da GialloZafferano, dai blog di GialloZafferano e da Fatto in casa da Benedetta: non copiamo testi né foto, le dosi sono quelle del piano e i passaggi sono riscritti in versione leggera; ogni ricetta ha il link all'originale (`src`).

### Scegli pranzo e cena

Pranzo e cena si scelgono il giorno prima: su Oggi c'è la scheda “Domani” con pranzo e cena (la domenica porta al lunedì). Si può scegliere anche dalla scheda del pranzo o della cena di qualsiasi giorno. Tre passi: 1) carbo e base proteica di Berto, 2) quelli di Pesca (anche “Come Berto”; “Salta” se qualcuno non pranza a casa), 3) le ricette: prima quelle uguali per tutti e due (dosi diverse), poi solo Berto e solo Pesca. `diet/src/ric_tags.py` (usato da `build.py`) etichetta ogni ricetta di pranzo/cena con la base proteica principale (quella che pesa almeno il 35% delle proteine o è nel nome; il formaggio solo se non c'è altro), carboidrato principale e kcal/macro per persona. Le ricette senza carbo si possono abbinare al carbo scelto “a parte”. La ricetta scelta sostituisce il pranzo del piano con le dosi adattate alle kcal del giorno (`S.pranzi` / `S.cene` `[chi][data]`), segna il pranzo come mangiato e non viene riproposta per 14 giorni, né a pranzo né a cena.

## Alimenti

- `diet/src/foods.py`: alimenti di base (valori medi CREA/USDA).
- Prodotti confezionati: ricerca e codice a barre su [Open Food Facts](https://world.openfoodfacts.org) (database libero, licenza ODbL), chiamato direttamente dal browser; i prodotti usati finiscono tra "i miei alimenti".
- Scansione: `BarcodeDetector` dove c'è, altrimenti `diet/vendor/zxing.min.js` ([@zxing/library](https://github.com/zxing-js/library) 0.21.3, licenza in `diet/vendor/ZXING-LICENSE`).

## Visite e Claude

- Si inseriscono a mano oppure con una foto (anche più pagine). La foto viene ridotta (max 1600 px, < 700 KB), salvata sul telefono (IndexedDB) e su Firestore (`referti/{id}`).
- “Leggi con Claude”: la pagina scrive la richiesta in `jobs/{id}` e chiama `/api/referto` (`netlify/functions/referto.mjs`, funzione in background). La funzione legge foto e richiesta da Firestore con il token dell'utente, chiama l'API di Claude (vision + strumento `salva_referto` per avere dati strutturati) e scrive la risposta nello stesso documento; la pagina la legge, la mostra da controllare e cancella la richiesta.
- Il confronto usa gli esami precedenti della stessa persona (solo i dati, non le foto). “Andamento” mette in fila i valori numerici con lo stesso nome; “Chiedi” fa domande sullo storico.
- Variabili d'ambiente su Netlify: `ANTHROPIC_API_KEY` (segreta, da console.anthropic.com: è a consumo, separata dall'abbonamento Claude), facoltativa `ANTHROPIC_MODEL` (predefinito `claude-sonnet-5-5`).
- Le foto e i dati delle visite passano dall'API di Anthropic solo quando premi “Leggi con Claude”, “Confronta” o fai una domanda. Claude non è un medico: l'app lo ricorda in ogni scheda.

## Agenda e Google Calendar

- In Visite → Agenda: appuntamenti di Berto e Pesca, calendario del mese, “da prenotare” dai controlli indicati nei referti, “Aggiungi il referto” dopo la visita.
- “Collega” chiede a Google il permesso per il calendario (stessa finestra dell'accesso Google; con email e password l'account Google viene collegato). Si sceglie il calendario per ogni appuntamento: privato, Famiglia o un altro in cui puoi scrivere.
- Ogni evento ha i promemoria a 1 settimana, 1 giorno e 1 ora prima: le notifiche le manda Google Calendar sul telefono. Le modifiche e le cancellazioni fatte nell'app aggiornano l'evento.
- Il permesso di Google dura un'ora: dopo, al salvataggio si riapre la finestra di Google per confermare.
- Senza Google: “File .ics” crea l'evento con gli stessi tre promemoria per il calendario del telefono.
- **Da fare una volta** nella Google Cloud Console del progetto `sitoberto-85f50`: attivare la **Google Calendar API**. Al primo collegamento Google può mostrare “app non verificata”: per uso personale si va avanti con Avanzate → Vai a…
- I promemoria degli eventi valgono per chi li crea; chi condivide il calendario Famiglia riceve le notifiche predefinite di quel calendario (in Google Calendar → Impostazioni → Famiglia → Notifiche evento si possono mettere le stesse tre).
