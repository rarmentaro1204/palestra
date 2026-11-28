// Claude dentro Vitatracker: legge le foto dei referti e risponde sullo storico delle visite.
// Funzione in background (fino a 15 minuti, nessuna libreria): la pagina scrive su Firestore
//   users/{uid}/jobs/{id}      → richiesta (campo "req", testo JSON) e, a lavoro finito, "status" + "res"
//   users/{uid}/referti/{id}   → foto compressa (campo "b64")
// e qui arriva solo {uid, token, job}. La funzione legge e scrive su Firestore con il token dell'utente,
// quindi vale la stessa protezione delle regole: un token non valido non apre nulla.
// Variabili d'ambiente su Netlify: ANTHROPIC_API_KEY (segreta), facoltativa ANTHROPIC_MODEL.

const PROJECT = 'sitoberto-85f50';
const FS = `https://firestore.googleapis.com/v1/projects/${PROJECT}/databases/(default)/documents`;
const MODEL = process.env.ANTHROPIC_MODEL || 'claude-sonnet-5-5';
const ID = /^[A-Za-z0-9_-]{6,64}$/;
const clip = (s, n) => String(s == null ? '' : s).slice(0, n);

const SYSTEM = `Sei l'assistente di Vitatracker, un diario personale della salute di due persone (Berto e Pesca).
Leggi referti e visite, li archivi e li confronti con quelli precedenti.
Regole:
- Non sei un medico: non fare diagnosi, non cambiare terapie, non rassicurare né allarmare. Riporta ciò che c'è scritto e spiegalo in italiano semplice.
- Trascrivi i numeri fedelmente. Se un dato non si legge, metti null e dillo in "leggibilita". Mai inventare valori.
- Se più foto sono pagine dello stesso referto, uniscile in un solo referto.
- Il confronto usa solo gli esami precedenti della stessa persona che ti vengono passati: indica cosa è migliorato, peggiorato o stabile, con i numeri. Se non c'è nulla di confrontabile, scrivilo.
- In "da_chiedere_al_medico" metti domande concrete e utili per la prossima visita.
- Rispondi sempre in italiano.`;

const TOOL = {
  name: 'salva_referto',
  description: 'Salva il referto letto dalle foto, già strutturato.',
  input_schema: {
    type: 'object',
    properties: {
      tipo: { type: 'string', description: 'Es. "Esami del sangue", "Visita cardiologica", "Ecografia addominale"' },
      categoria: { type: 'string', enum: ['sangue', 'urine', 'cuore', 'imaging', 'visita', 'pelle', 'denti', 'vista', 'altro'] },
      data: { type: 'string', description: 'Data del referto/prelievo in formato AAAA-MM-GG, stringa vuota se non si legge' },
      paziente: { type: 'string', description: 'Nome del paziente come scritto sul referto, se presente' },
      struttura: { type: 'string' },
      medico: { type: 'string' },
      riassunto: { type: 'string', description: '2-4 frasi in italiano semplice' },
      valori: {
        type: 'array',
        items: {
          type: 'object',
          properties: {
            nome: { type: 'string', description: 'Nome canonico in italiano, uguale tra referti diversi (es. "Colesterolo LDL", "Emoglobina glicata")' },
            valore: { type: ['number', 'null'] },
            testo: { type: 'string', description: 'Solo per risultati non numerici (es. "negativo")' },
            unita: { type: 'string' },
            rif_min: { type: ['number', 'null'] },
            rif_max: { type: ['number', 'null'] },
            stato: { type: 'string', enum: ['nella_norma', 'basso', 'alto', 'fuori_range', 'n/d'] }
          },
          required: ['nome']
        }
      },
      conclusioni: { type: 'string', description: 'Conclusioni/diagnosi come scritte dal medico' },
      indicazioni: { type: 'array', items: { type: 'string' }, description: 'Terapie, controlli o esami consigliati' },
      prossimo_controllo: { type: 'string', description: 'AAAA-MM-GG se il referto indica quando ripetere, altrimenti vuoto' },
      confronto: { type: 'string', description: 'Confronto con gli esami precedenti della stessa persona' },
      da_chiedere_al_medico: { type: 'array', items: { type: 'string' } },
      leggibilita: { type: 'string', description: 'Quanto si legge bene e cosa manca' }
    },
    required: ['tipo', 'categoria', 'riassunto', 'valori', 'confronto']
  }
};

async function fsGet(uid, token, path) {
  const r = await fetch(`${FS}/users/${encodeURIComponent(uid)}/${path}`, { headers: { Authorization: 'Bearer ' + token } });
  if (!r.ok) throw new Error('firestore ' + r.status);
  return (await r.json()).fields || {};
}

async function fsFinish(uid, token, id, status, res, err) {
  const mask = ['status', 'res', 'err'].map((f) => 'updateMask.fieldPaths=' + f).join('&');
  const body = { fields: { status: { stringValue: status }, res: { stringValue: res || '' }, err: { stringValue: err || '' } } };
  await fetch(`${FS}/users/${encodeURIComponent(uid)}/jobs/${id}?${mask}`, {
    method: 'PATCH', headers: { Authorization: 'Bearer ' + token, 'content-type': 'application/json' }, body: JSON.stringify(body)
  });
}

async function claude(payload) {
  if (!process.env.ANTHROPIC_API_KEY) throw new Error('chiave_mancante');
  const r = await fetch('https://api.anthropic.com/v1/messages', {
    method: 'POST', signal: AbortSignal.timeout(5 * 60 * 1000),
    headers: { 'x-api-key': process.env.ANTHROPIC_API_KEY, 'anthropic-version': '2023-06-01', 'content-type': 'application/json' },
    body: JSON.stringify(payload)
  });
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error('claude ' + r.status + ' ' + clip(j.error && j.error.message, 160));
  return j;
}

async function analyze(uid, token, req) {
  const ids = (Array.isArray(req.imgs) ? req.imgs : []).filter((i) => ID.test(i)).slice(0, 6);
  if (!ids.length) throw new Error('nessuna foto');
  const content = [];
  for (const id of ids) {
    const f = await fsGet(uid, token, 'referti/' + id);
    const b64 = f.b64 && f.b64.stringValue;
    if (!b64) throw new Error('foto mancante');
    content.push({ type: 'image', source: { type: 'base64', media_type: 'image/jpeg', data: b64 } });
  }
  const prev = clip(JSON.stringify(req.prev || []), 40000);
  content.push({ type: 'text', text:
    `Persona: ${clip(req.who, 20)}. Oggi è ${clip(req.today, 10)}.\n` +
    (req.hint ? `Nota dell'utente: ${clip(req.hint, 300)}\n` : '') +
    `Le ${ids.length} foto sono pagine dello stesso referto o visita. Leggi tutto e chiama salva_referto.\n` +
    `Esami precedenti di ${clip(req.who, 20)} (JSON, dal più recente):\n${prev}` });
  const j = await claude({ model: MODEL, max_tokens: 6000, system: SYSTEM, tools: [TOOL], tool_choice: { type: 'tool', name: TOOL.name }, messages: [{ role: 'user', content }] });
  const t = (j.content || []).find((b) => b.type === 'tool_use');
  if (!t) throw new Error('risposta senza dati');
  return JSON.stringify(t.input);
}

async function ask(req) {
  const hist = (Array.isArray(req.history) ? req.history : []).slice(-8).map((m) => ({ role: m.r === 'a' ? 'assistant' : 'user', content: clip(m.t, 2000) }));
  while (hist.length && hist[0].role !== 'user') hist.shift();
  const ctx = `Persona: ${clip(req.who, 20)}. Oggi è ${clip(req.today, 10)}.\nStorico delle visite e degli esami (JSON, dal più recente):\n${clip(JSON.stringify(req.ctx || []), 60000)}`;
  const j = await claude({
    model: MODEL, max_tokens: 2000,
    system: SYSTEM + '\nStai rispondendo a una domanda sullo storico. Sii concreto e breve (una decina di righe al massimo), cita date e numeri. Se i dati non bastano, dillo.',
    messages: [{ role: 'user', content: ctx }, { role: 'assistant', content: 'Ho letto lo storico. Dimmi pure.' }, ...hist, { role: 'user', content: clip(req.q, 1500) }]
  });
  return (j.content || []).filter((b) => b.type === 'text').map((b) => b.text).join('\n').trim();
}

export default async (request) => {
  let uid = '', token = '', id = '';
  try {
    const b = await request.json();
    uid = String(b.uid || ''); token = String(b.token || ''); id = String(b.job || '');
    if (!/^[A-Za-z0-9]{10,40}$/.test(uid)) return;
    if (!token || !ID.test(id)) return;
    const f = await fsGet(uid, token, 'jobs/' + id);
    const kind = f.kind && f.kind.stringValue, req = JSON.parse((f.req && f.req.stringValue) || '{}');
    const res = kind === 'analyze' ? await analyze(uid, token, req) : kind === 'ask' ? await ask(req) : null;
    if (res === null) throw new Error('richiesta sconosciuta');
    await fsFinish(uid, token, id, 'done', res, '');
  } catch (e) {
    console.log('referto non riuscito', e && e.message);
    if (uid && token && ID.test(id)) { try { await fsFinish(uid, token, id, 'error', '', clip(e && e.message, 200)); } catch (x) {} }
  }
};

export const config = { background: true, path: '/api/referto' };
