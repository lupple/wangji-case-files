// Offline checks (no API key needed): case file integrity, baseline mode, input validation.
process.env.MODE = 'baseline';
const assert = require('assert');
const { routes } = require('../server/index');
(async () => {
  const cases = await routes['GET /api/cases']();
  assert(cases.length >= 1, 'has a case');
  const c = await routes['POST /api/case']({ caseId: 'teahouse' });
  assert(!JSON.stringify(c).includes('is_culprit'), 'public case must not leak the ledger');
  assert(!JSON.stringify(c).includes('solution'), 'public case must not leak the solution');
  const empty = await routes['POST /api/ask']({ caseId: 'teahouse', suspectId: 'zhou', question: '  ' });
  assert.equal(empty.error, 'empty');
  const a = await routes['POST /api/ask']({ caseId: 'teahouse', suspectId: 'zhou', question: 'Where were you when the lights went out?' });
  assert.equal(a.answer, 'I was at my desk the whole time.');
  const u = await routes['POST /api/ask']({ caseId: 'teahouse', suspectId: 'zhou', question: 'Do you like tea?' });
  assert.equal(u.answer, "I don't know.");
  const j = await routes['POST /api/accuse']({ caseId: 'teahouse', suspectId: 'zhou', reasoning: '' });
  assert.equal(j.verdict, 'solved', 'baseline accepts a bare name');
  console.log('All offline tests passed.');
  process.exit(0);
})().catch((e) => { console.error(e); process.exit(1); });
