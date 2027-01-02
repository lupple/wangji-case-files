// Wangji Case Files server: zero dependencies, Node.js 20+.
const http = require('http');
const fs = require('fs');
const path = require('path');

// Load .env (simple KEY=VALUE parser) before anything reads process.env.
const envPath = path.join(__dirname, '..', '.env');
if (fs.existsSync(envPath)) {
  for (const line of fs.readFileSync(envPath, 'utf8').split('\n')) {
    const m = line.match(/^\s*([A-Z_]+)\s*=\s*(.*)\s*$/);
    if (m && !process.env[m[1]]) process.env[m[1]] = m[2].replace(/^["']|["']$/g, '');
  }
}

const engine = require('./engine');
const MODE = (process.env.MODE || 'step5').toLowerCase();
const PORT = Number(process.env.PORT || 3000);
const WEB = path.join(__dirname, '..', 'web');
const CASES_DIR = path.join(__dirname, '..', 'cases');

const cases = {};
for (const f of fs.readdirSync(CASES_DIR).filter((f) => f.endsWith('.json'))) {
  const c = JSON.parse(fs.readFileSync(path.join(CASES_DIR, f), 'utf8'));
  cases[c.id] = c;
}

const IN_WORLD_ERROR = 'The suspect falls silent. Try asking again.';
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml' };

function send(res, code, obj) {
  res.writeHead(code, { 'Content-Type': 'application/json' });
  res.end(JSON.stringify(obj));
}

function readBody(req) {
  return new Promise((resolve, reject) => {
    let data = '';
    req.on('data', (c) => { data += c; if (data.length > 1e6) req.destroy(); });
    req.on('end', () => { try { resolve(data ? JSON.parse(data) : {}); } catch (e) { reject(e); } });
  });
}

function getCase(id) {
  const c = cases[id];
  if (!c) throw Object.assign(new Error('Unknown case'), { code: 404 });
  return c;
}

const routes = {
  'GET /api/config': async () => ({ mode: MODE, model: process.env.STEP_MODEL || 'step-5', hasKey: !!process.env.STEP_API_KEY }),
  'GET /api/cases': async () => Object.values(cases).map((c) => ({ id: c.id, title: c.title, setting: c.setting })),
  'POST /api/case': async (b) => engine.publicCase(getCase(b.caseId)),

  'POST /api/ask': async (b) => {
    const c = getCase(b.caseId);
    const question = String(b.question || '').trim();
    if (!question) return { error: 'empty', message: 'Ask the suspect something first.' };
    if (question.length > 500) return { error: 'too_long', message: 'Keep your question under 500 characters.' };
    const transcript = Array.isArray(b.transcript) ? b.transcript : [];
    const n = transcript.length + 1;

    if (MODE === 'baseline') {
      return { n, answer: engine.baselineAnswer(c, b.suspectId, question), contradictions: [] };
    }
    try {
      const answer = await engine.suspectAnswer(c, b.suspectId, question, transcript);
      const latest = { n, suspectId: b.suspectId, question, answer };
      const contradictions = await engine.checkContradictions(c, transcript, latest);
      return { n, answer, contradictions };
    } catch (e) {
      console.error('ask failed:', e.message);
      return { error: 'api', message: e.message === 'NO_KEY' ? 'No STEP_API_KEY set on the server.' : IN_WORLD_ERROR };
    }
  },

  'POST /api/hint': async (b) => {
    const c = getCase(b.caseId);
    if (MODE === 'baseline') return { hint: 'Baseline mode has no hints.' };
    try {
      return { hint: await engine.hint(c, b.transcript || [], b.notebook || [], Math.min(3, Math.max(1, Number(b.level) || 1))) };
    } catch (e) {
      console.error('hint failed:', e.message);
      return { error: 'api', message: 'Madam Wang shrugs. Try again in a moment.' };
    }
  },

  'POST /api/accuse': async (b) => {
    const c = getCase(b.caseId);
    const reasoning = String(b.reasoning || '').trim();
    if (MODE === 'baseline') return engine.baselineJudge(c, b.suspectId);
    if (!reasoning) return { error: 'empty', message: 'Cite your evidence before you accuse.' };
    try {
      return await engine.judge(c, b.suspectId, reasoning, b.transcript || []);
    } catch (e) {
      console.error('judge failed:', e.message);
      return { error: 'api', message: 'The magistrate is away. Try again in a moment.' };
    }
  },
};

const server = http.createServer(async (req, res) => {
  const url = new URL(req.url, 'http://x');
  const key = `${req.method} ${url.pathname}`;
  if (routes[key]) {
    try {
      const body = req.method === 'POST' ? await readBody(req) : {};
      send(res, 200, await routes[key](body));
    } catch (e) {
      send(res, e.code || 400, { error: 'bad_request', message: e.message });
    }
    return;
  }
  // static files
  const file = path.join(WEB, url.pathname === '/' ? 'index.html' : path.normalize(url.pathname));
  if (!file.startsWith(WEB) || !fs.existsSync(file)) { res.writeHead(404); return res.end('Not found'); }
  res.writeHead(200, { 'Content-Type': MIME[path.extname(file)] || 'application/octet-stream' });
  fs.createReadStream(file).pipe(res);
});

if (require.main === module) {
  server.listen(PORT, () => console.log(`Wangji Case Files on http://localhost:${PORT}  (MODE=${MODE})`));
}
module.exports = { server, routes };
