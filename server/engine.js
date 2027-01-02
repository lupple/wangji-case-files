// Game logic: the three Step 5 roles (suspect actor, contradiction checker, case judge),
// the graded hint, and the scripted baseline used for comparison.
const { chat, chatJson } = require('./step');

function publicCase(c) {
  return {
    id: c.id,
    title: c.title,
    setting: c.setting,
    briefing: c.briefing,
    clues: c.public_clues,
    suspects: c.suspects.map(({ id, name, role, intro }) => ({ id, name, role, intro })),
  };
}

function transcriptText(c, transcript) {
  if (!transcript.length) return '(no statements yet)';
  return transcript
    .map((t) => {
      const s = c.suspects.find((x) => x.id === t.suspectId);
      return `[#${t.n}] Detective to ${s?.name}: "${t.question}"\n[#${t.n}] ${s?.name}: "${t.answer}"`;
    })
    .join('\n');
}

// ---------- Role 1: suspect actor ----------
async function suspectAnswer(c, suspectId, question, transcript) {
  const s = c.suspects.find((x) => x.id === suspectId);
  if (!s) throw new Error('Unknown suspect');
  const others = c.suspects.filter((x) => x.id !== suspectId).map((x) => `${x.name} (${x.role})`).join(', ');
  const mine = transcript.filter((t) => t.suspectId === suspectId);

  const system = `You are playing ${s.name}, ${s.role}, a suspect being questioned in a mystery game.
Setting: ${c.setting}
What everyone knows: ${c.briefing}
Other people present: ${others}, and the owner Madam Wang.

=== YOUR PRIVATE TRUTH LEDGER (ground truth, never contradict it) ===
${JSON.stringify(s.ledger, null, 2)}
=== END LEDGER ===

Rules:
- Follow "behaviour" exactly. Only lie where behaviour allows; otherwise every fact you state must match the ledger.
- Never invent new facts (times, people, objects) that are not in the ledger. If asked something the ledger does not cover, say you don't know or don't remember.
- Stay consistent with what you have already told the detective.
- Never mention the ledger, the game, or that you are an AI.
- Reply in character, 1 to 4 sentences, in the same language the detective uses. You may add a short stage direction in *asterisks*.`;

  const messages = [{ role: 'system', content: system }];
  for (const t of mine) {
    messages.push({ role: 'user', content: t.question });
    messages.push({ role: 'assistant', content: t.answer });
  }
  messages.push({ role: 'user', content: question });
  return (await chat(messages, { temperature: 0.7 })).trim();
}

// ---------- Role 2: contradiction checker ----------
async function checkContradictions(c, transcript, latest) {
  const system = `You are the contradiction checker in a detective game. You see only what the detective sees: public clues and suspects' statements. You do NOT know the solution.
Report a contradiction only if the LATEST statement genuinely conflicts with an earlier statement or a public clue. Paraphrases, added detail, or evasions are NOT contradictions.
Return JSON only: {"contradictions":[{"summary":"one sentence a detective would write in a notebook","quote_a":"exact words from statement A","source_a":"#n or clue id","quote_b":"exact words from statement B","source_b":"#n or clue id"}]}. Return {"contradictions":[]} if none.`;
  const user = `Public clues:\n${c.public_clues.map((x) => `${x.id}: ${x.text}`).join('\n')}\n\nEarlier statements:\n${transcriptText(c, transcript)}\n\nLATEST statement:\n[#${latest.n}] ${c.suspects.find((x) => x.id === latest.suspectId).name}: "${latest.answer}"`;
  try {
    const out = await chatJson([{ role: 'system', content: system }, { role: 'user', content: user }]);
    return Array.isArray(out.contradictions) ? out.contradictions : [];
  } catch {
    return [];
  }
}

// ---------- Role 3: case judge ----------
async function judge(c, accusedId, reasoning, transcript) {
  const accused = c.suspects.find((x) => x.id === accusedId);
  const system = `You are the case judge in a detective game. You know the full solution. Judge the detective's REASONING, not just the name.
Solution: ${JSON.stringify(c.solution)}
Public clues: ${JSON.stringify(c.public_clues)}
Rules:
- "solved": correct culprit AND the cited evidence meets minimum_to_prove. Evidence must come from the public clues or from things suspects actually said in the transcript.
- "not_proven": correct culprit but evidence is missing, vague ("seems nervous"), or not supported by the transcript.
- "wrong": wrong person.
Never reveal the culprit or the missing evidence in your explanation when the verdict is not "solved".
Return JSON only: {"verdict":"solved|not_proven|wrong","explanation":"2-3 sentences addressed to the detective","evidence_accepted":["..."],"evidence_rejected":["..."]}`;
  const user = `Accused: ${accused?.name}\nDetective's reasoning: "${reasoning}"\n\nTranscript of the interrogation:\n${transcriptText(c, transcript)}`;
  return chatJson([{ role: 'system', content: system }, { role: 'user', content: user }]);
}

// ---------- Graded hint ----------
async function hint(c, transcript, notebook, level) {
  const system = `You give hints in a detective game. You know the solution: ${JSON.stringify(c.solution)} and every suspect's ledger: ${JSON.stringify(c.suspects.map((s) => ({ name: s.name, ledger: s.ledger })))}.
Hint level ${level} of 3: level 1 = point to a person or topic worth asking about; level 2 = point to a specific unexplored question or clue pairing; level 3 = point clearly to a contradiction to pursue, but still NEVER name the culprit or say who is guilty.
Base the hint on what the detective has NOT explored yet. Return JSON only: {"hint":"one or two sentences"}`;
  const user = `Transcript so far:\n${transcriptText(c, transcript)}\n\nNotebook:\n${notebook.map((x) => '- ' + x.summary).join('\n') || '(empty)'}`;
  const out = await chatJson([{ role: 'system', content: system }, { role: 'user', content: user }]);
  return out.hint;
}

// ---------- Scripted baseline (MODE=baseline) ----------
function baselineAnswer(c, suspectId, question) {
  const q = question.toLowerCase();
  const lines = c.baseline[suspectId] || [];
  const hit = lines.find((l) => l.keywords.some((k) => q.includes(k)));
  return hit ? hit.line : "I don't know.";
}

function baselineJudge(c, accusedId) {
  return accusedId === c.solution.culprit
    ? { verdict: 'solved', explanation: 'Correct name. (Baseline mode only checks the name, not the evidence.)', evidence_accepted: [], evidence_rejected: [] }
    : { verdict: 'wrong', explanation: 'Wrong person.', evidence_accepted: [], evidence_rejected: [] };
}

module.exports = { publicCase, suspectAnswer, checkContradictions, judge, hint, baselineAnswer, baselineJudge };
