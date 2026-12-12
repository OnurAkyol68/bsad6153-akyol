# Evaluation report, Milestone 6 (whole system: chatbot + agent)

*Golden-question grades are my own: I typed every grade and reason myself in `EVAL_RESULTS=m6_golden.csv python evals/grade.py`.
This time I compared my judgement with an AI assistant while grading (my instructor said in class that this is allowed);
in Milestone 5 I graded without AI.
Agent-task success is checked in code against the database (`evals/run_agent_evals.py`); the failure causes are
my own classification.*

## Milestone 5 versus now

| Metric | Milestone 5 (5 Dec) | Now (11 Dec) | Why it changed |
|---|---|---|---|
| Golden-question accuracy (partial = ½, 14 answerable) | 64 % (7 correct, 4 partial) | **61 %** (5 correct, 7 partial, 1 wrong) = 8.5 / 14 | **worse**, see below |
| Should-decline handling (5 questions) | 5 / 5 | **5 / 5** | unchanged: the data's limits are in `get_data_freshness` and the prompt |
| Agent task success (4 tasks × 2 runs) | n/a (no agent) | **7 / 8** (6 / 8 before the content check) | Content check in code, commit `49e14a1` |
| Agent consistency (same outcome in both runs) | n/a | **3 / 4** tasks | A1: one run stopped by the time limit, one proposed |
| Average cost per question (paid-equivalent, Claude Haiku 5.5) | $0.00076 | $0.00076 | unchanged; max rose from $0.00145 to $0.00168 because Q03/Q19 now finish instead of being cut off |
| Average cost per agent run | n/a | $0.0022 | 2–5 model calls per run with ~13,600 input tokens on average |
| Median / max response time, golden questions | 13.7 s / 31.9 s | 13.4 s / 41.7 s | longer answers now that `MAX_TOKENS` is 1,500 (commit `b12cad3`) |
| Median / max time per agent run | n/a | 80 s / 121 s | reasoning model; A1 run 16 hit the 120 s limit |
| Answers cut off by the length limit | 2 (Q03, Q19) | 0 | chatbot `MAX_TOKENS` 700 → 1,500 (commit `b12cad3`) |

**What got worse:** the maximum response time (31.9 s → 41.7 s) and the maximum cost per question
($0.00145 → $0.00168). Both are the price of the `MAX_TOKENS` fix: answers that used to be cut off now run to
the end.

**Golden-question accuracy got worse (64 % → 61 %, fully correct 7 → 5).** Per question:
- Better: Q03 wrong → partial and Q19 now finishes (both from the chatbot `MAX_TOKENS` fix, commit `b12cad3`);
  Q09 partial → correct and Q14 partial → correct (same tools as in M5, so model variance, not a change of mine).
- Worse: Q12 and Q15 correct → partial only because the answer came in **German** although the question was
  English. The language rule is prompt-only, and the free model broke it this time.
- Worse: Q04 correct → partial: the counts are right but the matchday/match/minute per goal is missing.
  `get_player_goals` changed in this milestone (commits `f34a997`, `dcfd592`), and the model summarised instead of listing.
- Worse: Q02 correct → partial: it no longer says how many matches the form is based on. Same ranking tool as in
  M5 (it added a `get_data_freshness` call this time), so most likely model variance.

So two of the four drops are the free model not following a prompt-only rule, one may be caused by my tool change
for the agent, and one is variance. The chatbot was not the focus of this milestone; the agent was.

## Classifying every failure of this run

Causes: missing data, stale data, wrong tool, bad parameters, bug in a tool or its SQL, model misread a correct
result, should have declined, answered beyond the data.

| Where | Failure | Cause |
|---|---|---|
| Agent A1 run 8 (before fix) | output cut off at 2,500 tokens, nothing proposed | bug in my limits (reasoning tokens count toward `max_tokens`) |
| Agent A1 run 9 (before fix) | "Sven Michel (Paderborn)" – the cited ID is S. Marino; "Signal Iduna Park"; all 39 goal IDs cited | **answered beyond the data** |
| Agent A1 run 16 (after fix) | first proposal rejected by the content check ("park", goals of other players), then the 120 s limit stopped the run | answered beyond the data (caught by code) |
| Agent A2 runs 18, 19 (after fix) | first proposal rejected ("striker", "park"), model fixed it and saved | answered beyond the data (caught by code, then fixed) |
| Earlier agent runs 3, 4, 5 (Part D) | positions, stadium, Burkardt at Mainz, Nmecha 4 instead of 2 | answered beyond the data (3×), model misread (1×) |
| Golden Q19 (wrong) | home-win rate "based on the 50 finished matches" – there are 108 | **bug in a tool** (`get_matches` stops at `MAX_ROWS` = 50) |
| Golden Q06 (declined wrongly) | no tool aggregates goal minutes | **wrong tool** (no suitable tool exists) |
| Golden Q05 (partial) | bottom 4 instead of bottom 6 (`from_position=15, to_position=18`) | **bad parameters** |
| Golden Q03 (partial) | calls some home games away trips | **model misread a correct result** |
| Golden Q08 (partial) | ignores that 2026/27 is unfinished | **model misread a correct result** |
| Golden Q02, Q04 (partial) | leaves out the match count / per-goal details | **model misread a correct result** (incomplete summary) |
| Golden Q12, Q15 (partial) | answer in German | model ignored a prompt-only rule (closest: model misread) |

**Most common cause: answered beyond the data** (7 of the agent's failures across all runs; on the golden questions
it is "model misread", 4–6 of the 9 failures). I fixed the agent's, because the agent is what writes to my database.
The model fills gaps in my data (team, position, stadium, even a player's name) with its own football knowledge,
although the prompt forbids it.

## Fixing the most common cause

**Fix:** the rule moved from the prompt into code (commit `49e14a1`). Before `save_proposal` writes anything,
`check_content()` in `app/agent.py` rejects a proposal if:
- it uses a word for facts my data doesn't have (stadium, park, arena, striker, goalkeeper, defender, injury,
  market value, price ...), or
- a cited player's name is not in the text (catches "Sven Michel" for S. Marino's ID), or
- a cited goal belongs to a player who is not recommended.
The model gets the reason back and can fix the text within the step, cost and time limits.

**Before and after (affected tasks A1 and A2, 2 runs each):**

| | Before (`m6_before_fix.csv`) | After (`m6.csv`) |
|---|---|---|
| A1 runs passed | 0 / 2 | 1 / 2 |
| A2 runs passed | 2 / 2 | 2 / 2 |
| Saved proposals with words beyond the data (BANNED_WORDS regex or wrong name) | 2 of 3 (proposal 6: "Sven Michel", "park"; proposal 7: "forward") | 0 of 3 |
| Proposals rejected by the content check | n/a | 3 (2 then fixed by the model) |
| All task runs | 6 / 8 | 7 / 8 |

The remaining A1 failure is a stop, not a wrong proposal: the check rejected the first draft, and the 120 s limit
ended the run before the model could fix it. I kept the limit, because a stopped run costs nothing and shows
nothing false.
