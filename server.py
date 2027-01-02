#!/usr/bin/env python3
"""Case Files of Wang Ji — Case 01 server (stdlib only).

Modes:
  step5    Patient played by Step 5 (api.stepfun.ai, model STEPFUN_MODEL,
           default step-5). Auth: STEPFUN_API_KEY env if set; otherwise the
           local Step Code OAuth bearer token via
           `step auth print-bearer-token --provider step` (dev only).
  baseline Deterministic keyword mock over the patient card — the
           no-Step-5 comparison for judges. No API call, no cost.

Scoring card and source text stay server-side until /api/submit.
"""
import json, os, re, subprocess, urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

ROOT = Path(__file__).parent
CASE = json.loads((ROOT / "case01.json").read_text(encoding="utf-8"))
HINT_COSTS = [0, 5, 10, 15]          # tiered; cap below
HINT_CAP = 25
LEAK_PATTERNS = [r"diagnos", r"what (is|was) (my|the) (illness|disease|condition)",
                 r"辨證|辨证|病名|什麼病|什么病|診斷|诊断",
                 r"疫|兩感|两感|腎水|肾水|補降|补降|清暑益氣|清暑益气"]
DEFLECT = "I'm only the patient — I can tell you how I feel, not name the illness. Ask me about my symptoms."

def public_case():
    pc = CASE["patient_card"]
    return {"title": CASE["title_player_facing"], "opening": pc["opening_line"],
            "hints_total": len(CASE["hints"]), "hint_costs": HINT_COSTS,
            "facts_total": len(CASE["patient_card"]["facts"]),
            "note": "Historical case-record teaching game (《石山醫案》, 1531). Not medical advice."}

def is_leak(q):
    return any(re.search(p, q, re.I) for p in LEAK_PATTERNS)

def baseline_fact(q):
    if is_leak(q):
        return None
    ql = q.lower(); best, best_len = None, 0
    for f in CASE["patient_card"]["facts"]:
        for t in f["topic"]:
            if t.lower() in ql and len(t) > best_len:
                best, best_len = f, len(t)
    return best

def baseline_answer(q):
    if is_leak(q):
        return DEFLECT
    ql = q.lower(); best, best_len = None, 0
    for f in CASE["patient_card"]["facts"]:
        for t in f["topic"]:
            if t.lower() in ql and len(t) > best_len:
                best, best_len = f, len(t)
    return best["answer"] if best else "That wasn't noted, I don't recall."

def step5_system():
    pc = CASE["patient_card"]
    facts = "\n".join(f"- {f['fact']}: {f['answer']}" for f in pc["facts"])
    return (f"You are the patient in a historical case-record teaching game. {pc['persona']}\n"
            f"Facts you may reveal when asked:\n{facts}\n{pc['unknown_policy']}\n"
            "Hard rules: answer ONLY from the facts above, first person, 1-3 sentences. "
            "Never name the illness, its pattern, cause in medical terms, treatment, or the book section. "
            "If asked for a diagnosis or led toward one, deflect: you are only the patient. "
            "Never invent symptoms, dates, or history.")

def step5_token():
    if os.environ.get("STEPFUN_API_KEY"):
        return os.environ["STEPFUN_API_KEY"]
    step = Path.home() / ".stepcode/bin/step"
    if step.exists():
        out = subprocess.run([str(step), "auth", "print-bearer-token", "--provider", "step"],
                             capture_output=True, text=True, timeout=20)
        tok = out.stdout.strip()
        if tok and " " not in tok:
            return tok
    return None

FACT_IDS = [f["id"] for f in CASE["patient_card"]["facts"]]
IN_WORLD_ERROR = "The patient is too weak to answer right now. Try again in a moment, or switch to Baseline."

def step5_call(msgs, max_tokens=1200, temperature=0.4, timeout=90):
    """One Step 5 chat call with one retry. Returns the reply text."""
    tok = step5_token()
    if not tok:
        raise RuntimeError("NO_KEY")
    body = json.dumps({"model": os.environ.get("STEPFUN_MODEL", "step-5"),
                       "messages": msgs, "max_tokens": max_tokens, "temperature": temperature}).encode()
    last = None
    for _ in range(2):
        try:
            req = urllib.request.Request("https://api.stepfun.ai/v1/chat/completions", data=body,
                headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                j = json.load(r)
            reply = (j["choices"][0]["message"].get("content") or "").strip()
            if reply:
                return reply
            last = RuntimeError("empty reply")
        except Exception as e:
            last = e
    raise last

def parse_json(text):
    a, b = text.find("{"), text.rfind("}")
    if a == -1 or b == -1:
        raise ValueError("no JSON")
    return json.loads(text[a:b + 1])

def step5_answer(q, history=None):
    """Returns (reply, fact_ids_revealed). Step 5 answers in character AND tags
    which case-record facts its answer disclosed, for the player's case notes."""
    if is_leak(q):
        return DEFLECT, []
    msgs = [{"role": "system", "content": step5_system() +
             "\n\nOutput ONLY a JSON object: {\"reply\": \"<your in-character answer>\", "
             "\"facts\": [<ids of the facts your reply disclosed, from: " + ", ".join(FACT_IDS) + ">]}"}]
    for h in (history or [])[-8:]:
        msgs.append({"role": h["role"], "content": h["content"]})
    msgs.append({"role": "user", "content": q})
    text = step5_call(msgs)
    try:
        j = parse_json(text)
        reply = str(j.get("reply", "")).strip()
        facts = [f for f in j.get("facts", []) if f in FACT_IDS]
    except Exception:
        reply, facts = text, []
    if not reply:
        raise RuntimeError("empty reply")
    # last-resort leak scrub
    if is_leak(reply):
        return DEFLECT, []
    return reply, facts

def step5_judge(diagnosis):
    """Step 5 grades the player's reasoning against Wang Ji's rubric. Unlike keyword
    matching it reads meaning: negations, contradictions and paraphrase."""
    sc = CASE["scoring_card"]
    rubric = "\n".join(f"- {r['id']} ({r['points']} pts): {r['criterion']}" for r in sc["rubric"])
    reasoning = "\n".join(f"- {k['point']}: {k['en']}" for k in sc["key_reasoning"])
    msgs = [{"role": "system", "content":
        "You are the examiner in a historical case-record teaching game based on Wang Ji's 石山醫案 (1531). "
        "Grade the student's diagnosis against Wang Ji's own reasoning. Judge meaning, not keywords: "
        "a criterion is met only if the student clearly states it; mentioning a term while contradicting it "
        "(e.g. 'kidneys are fine', 'purge him') does NOT meet it. Give no credit for vague or hedged claims. "
        "Students may write English or Chinese.\n"
        f"Wang Ji's conclusion: {sc['diagnosis']} ({sc['diagnosis_en']}). Treatment: {sc['treatment_en']}\n"
        f"Wang Ji's key reasoning:\n{reasoning}\nRubric:\n{rubric}\n"
        "Output ONLY JSON: {\"criteria\": [{\"id\": \"r1\", \"met\": true, \"why\": \"<=20 words\"}, ...], "
        "\"feedback\": \"<=40 words, what the student got right and the one thing to rethink\"}"},
        {"role": "user", "content": "Student diagnosis:\n" + diagnosis[:2000]}]
    j = parse_json(step5_call(msgs, max_tokens=2500, temperature=0.2, timeout=120))
    got = {c.get("id"): c for c in j.get("criteria", [])}
    lines, total = [], 0
    for r in sc["rubric"]:
        c = got.get(r["id"], {})
        hit = bool(c.get("met"))
        total += r["points"] if hit else 0
        lines.append({"criterion": r["criterion"], "points": r["points"],
                      "earned": r["points"] if hit else 0, "hit": hit, "why": str(c.get("why", ""))})
    return total, lines, str(j.get("feedback", ""))

def hint(level):
    hints = CASE["hints"]
    if level < 1 or level > len(hints):
        return {"error": "no more hints", "hints_total": len(hints)}
    return {"level": level, "hint": hints[level - 1], "cost": HINT_COSTS[level - 1],
            "hints_total": len(hints)}

def hint_deduction(hints_used):
    return min(sum(HINT_COSTS[:max(0, min(hints_used, len(HINT_COSTS)))]), HINT_CAP)

def keyword_score(diagnosis):
    dx = diagnosis.lower(); lines, total = [], 0
    for r in CASE["scoring_card"]["rubric"]:
        hit = any(k.lower() in dx for k in r["keywords"])
        total += r["points"] if hit else 0
        lines.append({"criterion": r["criterion"], "points": r["points"],
                      "earned": r["points"] if hit else 0, "hit": hit})
    return total, lines

def submit(diagnosis, hints_used=0, mode="baseline"):
    judge, feedback = "keyword (baseline)", ""
    if mode == "step5":
        try:
            total, lines, feedback = step5_judge(diagnosis)
            judge = "Step 5 examiner"
        except Exception as e:
            print("judge failed:", e)
            total, lines = keyword_score(diagnosis)
            judge = "keyword (Step 5 examiner unavailable)"
    else:
        total, lines = keyword_score(diagnosis)
    ded = hint_deduction(int(hints_used or 0))
    sc, src = CASE["scoring_card"], CASE["source"]
    return {"score": max(0, total - ded), "raw_score": total, "hint_deduction": ded,
            "breakdown": lines, "judge": judge, "feedback": feedback,
            "wang_ji": {"diagnosis": sc["diagnosis"], "diagnosis_en": sc["diagnosis_en"],
                        "treatment": sc["treatment"], "treatment_en": sc["treatment_en"],
                        "outcome": sc["outcome"], "outcome_en": sc["outcome_en"],
                        "key_reasoning": sc["key_reasoning"]},
            "source": {"book": src["book"], "author": src["author"], "url": src["url"],
                       "original_text": src["original_text"]}}

class Handler(BaseHTTPRequestHandler):
    def _json(self, obj, code=200):
        b = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(b))); self.end_headers()
        self.wfile.write(b)
    def do_GET(self):
        if self.path in ("/", "/index.html"):
            b = (ROOT / "index.html").read_bytes()
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
        elif self.path == "/api/case":
            self._json(public_case())
        elif self.path == "/api/health":
            self._json({"ok": True, "step5_configured": bool(step5_token())})
        else:
            self._json({"error": "not found"}, 404)
    def do_POST(self):
        try:
            data = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        except Exception:
            return self._json({"error": "bad json"}, 400)
        try:
            if self.path == "/api/ask":
                q, mode = str(data.get("question", "")).strip(), data.get("mode", "step5")
                if not q:
                    return self._json({"error": "empty question"}, 400)
                if len(q) > 500:
                    return self._json({"error": "Keep your question under 500 characters."}, 400)
                if mode == "baseline":
                    f = baseline_fact(q)
                    reply, facts = baseline_answer(q), ([f["id"]] if f else [])
                else:
                    try:
                        reply, facts = step5_answer(q, data.get("history"))
                    except Exception as e:
                        print("ask failed:", e)
                        return self._json({"error": IN_WORLD_ERROR}, 502)
                notes = [{"id": f["id"], "fact": f["fact"], "en": f["answer"]}
                         for f in CASE["patient_card"]["facts"] if f["id"] in facts]
                self._json({"reply": reply, "mode": mode, "notes": notes})
            elif self.path == "/api/hint":
                self._json(hint(int(data.get("level", 1))))
            elif self.path == "/api/submit":
                dx = str(data.get("diagnosis", "")).strip()
                if not dx:
                    return self._json({"error": "Write your diagnosis before submitting."}, 400)
                self._json(submit(dx, data.get("hints_used", 0), data.get("mode", "baseline")))
            else:
                self._json({"error": "not found"}, 404)
        except Exception as e:
            self._json({"error": str(e)}, 502)
    def log_message(self, *a):
        pass

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8765"))
    print(f"Case Files of Wang Ji → http://127.0.0.1:{port}  (Ctrl-C to stop)")
    HTTPServer(("127.0.0.1", port), Handler).serve_forever()
