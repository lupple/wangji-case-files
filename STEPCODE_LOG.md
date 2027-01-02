# Step Code workflow log — Case Files of Wang Ji

Evidence of Step Code use in development (StepUp workflow criterion).
All times Beijing (UTC+8). No API keys or tokens recorded here.

## 2027-01-02

- Installed Step Code CLI 0.3.1 via official installer
  (`curl -fsSL https://static-openapi.stepfun.com/stepcode/install.sh | bash`,
  script inspected before running) → `~/.stepcode/bin/step`.
- OAuth login (Step Plan Oversea, platform.stepfun.ai) completed by the
  account owner in browser; verified:
  `step auth check --provider step --json` → `{"status":"ready","authType":"oauth"}`.
- Attempted main development via Step Code non-interactive mode:
  `step -p --approval-mode auto --non-interactive-approval allow --name wangji-case01-playable @case01.json @index.html @README.md "<full Case 01 spec: server.py, UI rewrite, tests, README>"`
  — no output and no files written after 15 minutes (timeout). Minimal
  probes (`step -p --no-tools "Reply OK"`, `--model step-5`, `--mode json`)
  also produced no inference output. Conclusion: OAuth login is ready but
  Step Code agent inference does not respond on this account/plan route yet
  (likely Step Plan subscription vs API-credit account mismatch).
- Verified the same Step Code login at runtime instead:
  `step auth print-bearer-token --provider step` → token accepted by
  `https://api.stepfun.ai/v1/models` (200; model list includes `step-5`)
  and by `POST /v1/chat/completions` with `model: step-5` (200).
  The game server uses this login-state route for local development
  (or `STEPFUN_API_KEY` when the owner creates one later — not created yet,
  per owner instruction).
- Case 01 playable build completed and verified the same day
  (`server.py`, `index.html`, `test_game.py` — see README "Status").
  Live Step 5 patient checks: multi-fact question answered from the record;
  unrecorded-detail question answered "wasn't noted" (no fabrication).
  Test API usage kept minimal (3 small calls total incl. model list).
- Step Code CLI (API route, provider `stepapi`, model `step-5`) added
  Case 02 and multi-case selection: new `case02.json`, per-case leak guards,
  `/api/cases` plus `case` parameters on all case APIs (default `case01`),
  case dropdown with conversation/hint/score reset, expanded offline tests,
  and updated README. `python3 test_game.py` → ALL PASS (76 checks);
  `node --check` on the page script also passed. No keys or tokens recorded.

- Merge (Hark, outside Step Code): combined this v2 (Case 02 + multi-case,
  written in Step Code) with the Step 5 examiner grading and fact-tagged case
  notes already on GitHub main. Offline suite 83 checks ALL PASS; live run
  in `live_test.py`. This merge was not made in Step Code.
+- Step Code CLI v3 follow-up (API route `step-5`; existing `server.py` and
+  `index.html` already implemented) extended `test_game.py` with offline
+  checks for all eleven served JPEGs, encoded and literal traversal attempts,
+  good/partial/bad and purgative-trap endings, prohibitions that are not
+  traps, `/api/submit` ending fields, and the client vitality/question-limit
+  constants. Updated README gameplay rules, art provenance and audio notes,
+  and appended this log entry. `python3 test_game.py` → ALL PASS (146 checks).
+  No keys, tokens, account identifiers or new live API calls were used.

## Open item

- Done 2027-01-02: Step Code inference via API route (provider `stepapi`,
  model `step-5`) wrote Case 02 (see above). Remaining: merge this v2 into
  GitHub main (Hark), upload demo video, replace README VIDEO_ID.
