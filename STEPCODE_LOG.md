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

- Merge (Hark, outside Step Code): ported Step 5 examiner grading and
  fact-tagged case notes from the earlier Node prototype into this build;
  added `live_test.py`. The earlier fictional teahouse case was dropped.
  This change was not made in Step Code and is recorded here as such.

## Open item

- Re-run development through `step -p` once Step Code inference responds
  (check Step Plan status on platform.stepfun.ai, or switch login method to
  Step Platform Oversea API key). Until then this log records the attempt
  honestly rather than claiming Step Code wrote the code.
