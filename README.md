# Wangji Case Files

**An interrogation mystery game where Step 5 plays every suspect, keeps their secrets straight, and catches your bad reasoning.**

[Watch the walkthrough](https://youtu.be/VIDEO_ID)

Category: Games & Interactive Experiences · Team Qibo (solo) · StepUp Hackathon 2026

---

## The problem

Text mystery games have two failure modes:

1. **Scripted suspects** (dialogue trees, keyword matching) break the moment you ask something the writer didn't anticipate. Players learn to "guess the keyword" instead of thinking like a detective.
2. **Plain chatbot suspects** improvise freely, forget what they said three turns ago, contradict the hidden truth, and confess when pushed. There is no real case to solve.

Players want suspects they can question in their own words **and** a mystery that stays fair and solvable.

## What Wangji Case Files does

You are the detective. Each case has a hidden **Truth Ledger** (who did what, where, when) and three suspects. You question them in free text, collect contradictions in your notebook, and make an accusation that must cite evidence.

Step 5 drives three runtime decisions:

| Step 5 role | Input | Decision it makes | Result in the game |
|---|---|---|---|
| **Suspect actor** | Your question + that suspect's private slice of the Truth Ledger + conversation so far | What this suspect would say: tell the truth, evade, or lie (only the culprit lies about the crime) | In-character answer that never breaks the hidden facts |
| **Contradiction checker** | The new answer + everything every suspect has said | Whether the answer conflicts with an earlier statement or a known clue | A notebook entry: "Lin said she left at 9:00, but the guard saw her at 9:40" |
| **Case judge** | Your accusation + the evidence you cite | Whether your reasoning actually proves guilt, not just whether you named the right person | Verdict with a short explanation; a lucky guess without evidence does not win |

One more use that improves the experience: when you are stuck, Step 5 gives a **graded hint** that points to an unexplored contradiction without revealing the answer.

## Example

**Input 1 (question to a suspect):**
> "Ms. Lin, where were you when the tea house lights went out?"

Step 5 (as Lin, who is innocent but hiding an affair) evades about *who* she was with but stays truthful about *where*. The contradiction checker flags nothing new.

**Input 2 (accusation):**
> "It was the accountant Zhou. He said he never entered the storeroom, but his ink is on the ledger page found there."

The case judge checks the cited statement and clue against the Truth Ledger and returns: **Solved**, with why the evidence holds.

**Same accusation with no evidence** ("It was Zhou, he seems nervous") returns: **Not proven**, plus a hint.

## With vs. without Step 5

| | Scripted baseline (no Step 5) | Wangji Case Files (Step 5) |
|---|---|---|
| Free-text questions | Keyword match, falls back to "I don't know" | Answers any question in character |
| Consistency | Fixed lines, consistent but rigid | Bound to the Truth Ledger; contradictions are logged, not invented |
| Accusations | Correct name = win | Judged on the evidence cited |
| Stuck players | No help | Graded hints from unexplored contradictions |

The repo includes the baseline mode (`MODE=baseline`) so judges can run both side by side on the same case.

## How success is measured

- **Consistency:** suspects must not contradict their Truth Ledger slice. Tested by replaying a fixed set of questions and checking every answer against the ledger.
- **Fairness:** a correct accusation with valid evidence is accepted; a correct name with no evidence is rejected. Tested with two accusation inputs per case.
- **Playability:** a second case and feedback from test players. Results are recorded in `docs/test-results.md`.

## Setup

Requirements: Node.js 20+, a StepFun API key with Step 5 access.

```bash
git clone https://github.com/lupple/wangji-case-files
cd wangji-case-files
npm install
cp .env.example .env
# put your key in .env as STEP_API_KEY=...  (server-side only, never in the browser)
npm run dev
# open http://localhost:3000
```

Environment variables:

| Variable | Purpose |
|---|---|
| `STEP_API_KEY` | StepFun API key, read only on the server |
| `STEP_MODEL` | Step 5 model ID from the StepFun platform |
| `MODE` | `step5` (default) or `baseline` |

If the API call fails or times out, the game shows a clear in-world message ("The suspect falls silent. Try asking again.") and keeps your notebook intact. Empty questions are rejected before any API call.

## How to play

1. Pick a case and read the case file.
2. Question any suspect in your own words.
3. Watch the notebook fill with contradictions.
4. Ask for a hint if stuck.
5. Accuse a suspect and cite your evidence.

## Built with Step Code

The main build was done in Step Code (Desktop/CLI) with Step 5 selected. For each feature I wrote the task and acceptance criteria first, let Step Code implement it, then tested and retested edge cases. Highlights:

| Task | Acceptance criteria | Change & rationale | Test / retest |
|---|---|---|---|
| Suspect actor | Never reveals facts outside its ledger slice | Moved the ledger into a structured system section instead of free prose, so the model treats it as ground truth | Replay a fixed set of probing questions; retest after the change |
| Contradiction checker | Flags real conflicts, no false alarms on paraphrases | Required it to quote both conflicting lines | Test a true conflict and a paraphrase |
| Case judge | Rejects a right name with no evidence | Judge scores evidence, not the name | Test evidence vs. no-evidence accusations |
| Failure handling | Game survives API errors and empty input | Added timeout, retry once, in-world error text | Remove the key and retest |

Session logs are kept privately and can be shared redacted on request.

## Project structure

```
server/   API routes, Step 5 calls, Truth Ledger logic
web/      game UI (case file, interrogation, notebook, accusation)
cases/    case definitions with Truth Ledgers
docs/     test results
```

## Roles

Solo project by Team Qibo: design, writing, engineering and testing.

## License

MIT
