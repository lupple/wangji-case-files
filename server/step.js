// Minimal Step 5 client (OpenAI-compatible Chat Completions). Server-side only.
const BASE_URL = process.env.STEP_BASE_URL || 'https://api.stepfun.ai/v1';

async function callOnce(messages, { temperature = 0.7, timeoutMs = 45000 } = {}) {
  const key = process.env.STEP_API_KEY;
  if (!key) throw new Error('NO_KEY');
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), timeoutMs);
  try {
    const res = await fetch(`${BASE_URL}/chat/completions`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${key}` },
      body: JSON.stringify({
        model: process.env.STEP_MODEL || 'step-5',
        messages,
        temperature,
        stream: false,
      }),
      signal: ctrl.signal,
    });
    if (!res.ok) {
      const body = await res.text();
      throw new Error(`HTTP ${res.status}: ${body.slice(0, 200)}`);
    }
    const data = await res.json();
    return data.choices?.[0]?.message?.content ?? '';
  } finally {
    clearTimeout(timer);
  }
}

// Timeout + retry once, as described in the README.
async function chat(messages, opts) {
  try {
    return await callOnce(messages, opts);
  } catch (e) {
    if (e.message === 'NO_KEY') throw e;
    return await callOnce(messages, opts);
  }
}

// Pull the first JSON object out of a model reply.
function parseJson(text) {
  const start = text.indexOf('{');
  const end = text.lastIndexOf('}');
  if (start === -1 || end === -1) throw new Error('No JSON in reply');
  return JSON.parse(text.slice(start, end + 1));
}

async function chatJson(messages, opts) {
  const text = await chat(messages, { temperature: 0.2, ...opts });
  return parseJson(text);
}

module.exports = { chat, chatJson, parseJson };
