# Case Files of Wang Ji

**Interrogate a real patient from a 1531 case record. Step 5 plays the patient and grades your diagnosis against the physician's own reasoning.**

[Watch the walkthrough](https://youtu.be/VIDEO_ID)

Category: Games & Interactive Experiences · Team Qibo (solo) · StepUp Hackathon 2026

A historical case-record teaching
game: interrogate a patient played by **Step 5** from a real case in Wang
Ji's 《石山醫案》 (1531), then submit your diagnosis and be scored against
Wang Ji's own reasoning, quoted from the source. Not medical advice.

## Run

```sh
cd wangji-case-files
python3 server.py          # http://127.0.0.1:8765
python3 test_game.py       # offline tests, no API calls
python3 live_test.py       # live Step 5 checks (needs a key)
```

Python 3 stdlib only, no dependencies.

## What Step 5 does at runtime

1. **Plays the patient.** Bound to the patient card (Truth Ledger): answers only
   recorded facts, says "that wasn't noted" for anything else, deflects leading
   and diagnosis questions.
2. **Keeps your case notes.** Each reply also tags which recorded facts it
   disclosed, so the notebook fills in as you interview ("5 of 12 facts uncovered").
3. **Examines your diagnosis.** Step 5 grades meaning against Wang Ji's
   reasoning and rubric, in English or 中文, and explains each criterion.
   Baseline mode uses keyword matching instead.

## Step 5 vs baseline (live run, 2027-01-02)

| Player's diagnosis | Keyword baseline | Step 5 examiner |
|---|---|---|
| Correct, in English paraphrase | 75 | 100 |
| Trap: "Kidneys are fine. Purge him, no need for tonify and descend." | 45 | 0 |
| Correct, in 中文 | 100 | 100 |

Patient replies took 1.2 to 3.1 s; grading 2.7 to 3.5 s. Reproduce with
`python3 live_test.py` (about 10 small calls).

## How to play

1. Pick the patient engine: **Step 5 patient** or **Baseline (no Step 5)**.
   Same case, same questions — the baseline is a deterministic keyword mock,
   so judges can see exactly what Step 5 adds (natural multi-fact answers,
   graceful "not recorded" instead of canned lines).
2. Ask the patient questions. He answers only from the case record
   (Truth Ledger): facts not in the record get "that wasn't noted", and he
   will not name his illness — leading/diagnosis questions are deflected.
3. Take tiered hints if stuck (costs 0 / 5 / 10 / 15 points, capped at 25).
4. Submit your diagnosis (English or 中文). Step 5 grades it server-side
   against Wang Ji's reasoning (keyword scoring in Baseline, or if Step 5 is
   unreachable); the reveal quotes the original text with its source.

## Step 5 configuration

- Model: `STEPFUN_MODEL` env, default `step-5`, via
  `https://api.stepfun.ai/v1/chat/completions`.
- Auth: `STEPFUN_API_KEY` env if set; for local development the server
  otherwise uses the Step Code OAuth bearer token
  (`step auth print-bearer-token --provider step`). No key is stored in
  this repo. If neither is available, Step 5 mode returns a clear error
  and Baseline still plays — Step 5 is never faked.
- The patient system prompt is built only from the patient card
  (persona + facts + unknown policy). The scoring card and source text
  never leave the server before submission (`/api/case` is player-facing
  only; `case01.json` itself is not served).

## Status (2027-01-02)

- Case 01 playable end-to-end: ask (Step 5 + baseline) → hints → submit →
  scored reveal with quoted source. Source-verified against
  https://jicheng.tw/tcm/book/石山醫案/index.html (明嘉靖祁门陈氏刊本）;
  the book's section name is withheld from the player — it leaks the answer.
- Verified live: Step 5 patient answers multi-fact questions from the
  record, refuses to invent unrecorded details, tags disclosed facts for the
  case notes, and grades diagnoses by meaning (see table above). Offline
  suite covers leak guards, hint costs, notes, and keyword scoring.
- Development workflow evidence: `STEPCODE_LOG.md`.

## Next

1. Expand to 10 cases from the verified shortlist.
2. Demo video (≤3 min, English narration/subtitles, showing two Step 5
   inputs) — link at the top of this README by 2027-01-06 23:00 Beijing.
3. Keep the repo public through 2027-01-08 15:00 UTC.
