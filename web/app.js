// Wangji Case Files front end. No framework; the API key never reaches the browser.
const state = { caseId: 'teahouse', caseData: null, suspectId: null, transcript: [], notebook: [], hintLevel: 1 };
const $ = (id) => document.getElementById(id);

async function api(path, body) {
  const res = await fetch(path, body ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) } : {});
  return res.json();
}

function el(tag, cls, text) { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }

async function init() {
  const cfg = await api('/api/config');
  $('mode').textContent = cfg.mode === 'baseline' ? 'Baseline (scripted, no Step 5)' : `Step 5 · ${cfg.model}`;
  if (cfg.mode === 'baseline') $('mode').classList.add('baseline');

  const cases = await api('/api/cases');
  state.caseId = cases[0].id;
  const c = (state.caseData = await api('/api/case', { caseId: state.caseId }));
  $('case-title').textContent = c.title;
  $('case-setting').textContent = c.setting;
  $('case-briefing').textContent = c.briefing;
  for (const cl of c.clues) $('clues').appendChild(el('li', '', `${cl.id}. ${cl.text}`));

  for (const s of c.suspects) {
    const b = el('button', '', s.name);
    b.onclick = () => selectSuspect(s.id);
    b.dataset.id = s.id;
    $('suspects').appendChild(b);
    const o = el('option', '', `${s.name} (${s.role})`); o.value = s.id; $('accused').appendChild(o);
  }
  selectSuspect(c.suspects[0].id);
}

function selectSuspect(id) {
  state.suspectId = id;
  const s = state.caseData.suspects.find((x) => x.id === id);
  document.querySelectorAll('#suspects button').forEach((b) => b.classList.toggle('active', b.dataset.id === id));
  $('suspect-intro').textContent = `${s.role}. ${s.intro}`;
  renderChat();
}

function renderChat() {
  const chat = $('chat'); chat.innerHTML = '';
  const s = state.caseData.suspects.find((x) => x.id === state.suspectId);
  for (const t of state.transcript.filter((t) => t.suspectId === state.suspectId)) {
    const q = el('div', 'msg q'); q.appendChild(el('span', 'who', `You · #${t.n}`)); q.appendChild(document.createTextNode(t.question)); chat.appendChild(q);
    const a = el('div', 'msg a'); a.appendChild(el('span', 'who', s.name)); a.appendChild(document.createTextNode(t.answer)); chat.appendChild(a);
  }
  chat.scrollTop = chat.scrollHeight;
}

function addNotes(list, n) {
  if (!list.length) return;
  const nb = $('notebook');
  nb.querySelector('.empty')?.remove();
  for (const c of list) {
    state.notebook.push(c);
    const li = el('li', 'note', `#${n}: ${c.summary}`);
    if (c.quote_a && c.quote_b) li.appendChild(el('span', 'quotes', `“${c.quote_a}” (${c.source_a}) vs “${c.quote_b}” (${c.source_b})`));
    nb.appendChild(li);
  }
}

$('ask-form').onsubmit = async (e) => {
  e.preventDefault();
  const question = $('question').value.trim();
  if (!question) return;
  const btn = e.submitter || document.querySelector('#ask-form button');
  btn.disabled = true;
  const r = await api('/api/ask', { caseId: state.caseId, suspectId: state.suspectId, question, transcript: state.transcript });
  btn.disabled = false;
  if (r.error) {
    $('chat').appendChild(el('div', 'msg err', r.message));
    return;
  }
  $('question').value = '';
  state.transcript.push({ n: r.n, suspectId: state.suspectId, question, answer: r.answer });
  renderChat();
  addNotes(r.contradictions || [], r.n);
};

$('hint-btn').onclick = async () => {
  $('hint-btn').disabled = true;
  const r = await api('/api/hint', { caseId: state.caseId, transcript: state.transcript, notebook: state.notebook, level: state.hintLevel });
  $('hint-btn').disabled = false;
  $('hint').textContent = r.error ? r.message : `Hint ${state.hintLevel}/3: ${r.hint}`;
  if (!r.error && state.hintLevel < 3) state.hintLevel++;
};

$('accuse-btn').onclick = async () => {
  $('accuse-btn').disabled = true;
  const r = await api('/api/accuse', { caseId: state.caseId, suspectId: $('accused').value, reasoning: $('reasoning').value, transcript: state.transcript });
  $('accuse-btn').disabled = false;
  const v = $('verdict'); v.innerHTML = '';
  if (r.error) { v.appendChild(el('div', 'v wrong', r.message)); return; }
  const label = { solved: 'SOLVED', not_proven: 'NOT PROVEN', wrong: 'WRONG SUSPECT' }[r.verdict] || r.verdict;
  const box = el('div', `v ${r.verdict}`);
  box.appendChild(el('strong', '', label));
  box.appendChild(el('p', '', r.explanation));
  v.appendChild(box);
};

init();
