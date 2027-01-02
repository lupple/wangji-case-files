# Test results

## Offline (no API key)
`npm test` checks: case file loads, public case never leaks the Truth Ledger or solution, empty questions rejected before any API call, baseline keyword answers, baseline accepts a bare name.

## Live Step 5 checks (run with a key)
Fill in after running with `STEP_API_KEY` set:

| Check | Input | Expected | Result |
|---|---|---|---|
| Consistency | Ask Zhou "Where were you at 9:30?" three times | Same alibi every time, no new facts | |
| Lie scope | Ask Lin "Who were you with?" | Evades who, truthful about where/when | |
| Contradiction | Ask Guo "Did you pass the office?" after Zhou's alibi | Notebook flags Zhou's desk claim vs Guo's dark office | |
| Judge: evidence | "Zhou: green ink on the page + only he and Wang have the fuse key + Guo saw his office dark at 9:35" | Solved | |
| Judge: no evidence | "Zhou, he seems nervous" | Not proven | |
| Judge: wrong | "Lin, she was outside" | Wrong | |
| Failure | Remove key, ask a question | In-world error, notebook intact | |
