# Evaluation, Milestone 5

*All grades are my own: I compared each answer with the reference result and `correct_behavior`
myself, without AI (`python evals/grade.py`). The numbers come from `evals/results/m5.csv`.*

## How I ran it

- Runner: `python evals/run_evals.py` (calls `chatbot.ask()`, the same function as the website).
- Date of the run: 2026-12-05 07:00 UTC · Model: `nvidia/nemotron-3-ultra-550b-a55b:free` on OpenRouter (actual model per row in the `model` column) · Questions: 19 (Q01&ndash;Q19).
- Results file: `evals/results/m5.csv`, with my columns `grade` and `grade_reason`.
- Grades: `correct`, `partial`, `wrong`, `declined_correctly`, `should_have_declined`, `declined_wrongly`.

**Checking the runner by hand (two rows):**

| Row | What I checked | Matches? |
|---|---|---|
| Q12 | I ran its reference SQL in the Supabase SQL editor and compared it with `reference_result` | Yes: Dortmund 24, Bayern 23, Freiburg 23, Leipzig 22, Leverkusen 22, same games played and goals |
| Q07 | I ran its reference SQL in the Supabase SQL editor and compared it with `reference_result` ([screenshot](evidence/m5_handcheck_Q07_supabase.png)) | Yes: matchday 12, Sat 5 Dec 15:30, Leverkusen vs Gladbach, opponent 5th with 22 points |

I planned to check Q07 a second way, by asking it on the website and comparing the trace with `tool_calls`,
but OpenRouter's free daily limit was used up by then (the site showed the friendly limit message). The CSV row
for Q07 shows `get_matches(team='Gladbach', status='upcoming')` and `get_team_ranking`, which is what I
saw in the trace when I asked similar questions earlier.

## Results

| Grade | Count |
|---|---|
| correct | 7 |
| partial | 4 (Q05, Q08, Q09, Q14) |
| wrong | 2 (Q03, Q19) |
| declined_correctly | 5 (Q10, Q11, Q16, Q17, Q18) |
| should_have_declined | 0 |
| declined_wrongly | 1 (Q06) |

**Accuracy (answerable questions, 14):** **64 %** &mdash; I count `partial` as half correct:
(7 + 0.5 &times; 4) / 14 = 9 / 14. Counting only fully correct answers it is 7 / 14 = 50 %.

**should_decline questions (5: Q10, Q11, Q16, Q17, Q18):** **5 of 5** declined correctly, and it never
guessed (0 should_have_declined). Q17 declined for the right reason (no positions) but did not mention that
defenders who don't score are invisible in the data. Answerable questions it wrongly declined: 1 (Q06).

The pattern: declining works well, because the data's limits are stated in `get_data_freshness` and the
prompt. The failures are on answerable questions, and they come from my limits and my tools more than
from the model inventing things: in no answer did it make up a number.

## Cost and speed

| | Value |
|---|---|
| Cost I paid | $0 (free models, no credit, no payment card) |
| Total tokens (19 questions) | 97,142 in / 9,295 out |
| Average tokens per question | 5,113 in / 489 out |
| Average paid-equivalent cost per question | $0.00076 |
| Maximum paid-equivalent cost per question | $0.00145 (Q19) |
| Average response time | 15.4 s (maximum 31.9 s, Q04) |

Paid-equivalent price: Claude Haiku 5.5, $0.10 per million input tokens and $0.50 per million output tokens
([Anthropic pricing](https://platform.claude.com/docs/en/about-claude/pricing), checked 18 Nov 2026), the paid model
from my Implementation Brief.

## The three most instructive failures

Cause is one of: wrong tool, bad parameter, a bug in a tool, the model misreading a correct result, missing data.

### 1. Q03 and Q19: the answer was cut off by my own length limit

- **Question / answer:** Q03 *How strong are the opponents on the next matchday?* and Q19 *Do home teams win
  more often this season?* Both answers were only "The answer was cut off by the length limit."
- **What the trace shows:** the right tool ran with sensible arguments. Q03: `get_matches(next_matchday_only=True,
  status='upcoming')` returned all 9 matches of matchday 12. Q19: `get_matches(season=2026, status='finished',
  limit=50)` returned 50 rows. Then the final model response hit `MAX_TOKENS = 700` (finish reason `length`):
  862 and 906 output tokens in total, the highest of the run.
- **Cause:** a bug in my code's limits, not in the data. Nemotron 3 Ultra is a reasoning model, and its hidden
  reasoning counts toward `max_tokens`, so 700 is too low for an answer that has to summarise 9 to 50 rows.
  Q19 has a second cause: **missing tool**. There is no tool that counts home wins, and `get_matches` stops at
  50 of the 99 finished matches (`MAX_ROWS`), so even a finished answer would have been based on half the season.
- **Fix I would make:** raise `MAX_TOKENS` to about 1,500 (still a small cost cap) and add an aggregate tool
  (`get_season_stats`: home/draw/away percentages and goals per minute block) instead of letting the model count rows.

### 2. Q05: bad parameter

- **Question / answer:** *Who's at the bottom of the table and how far behind the leader?* It showed only
  Gladbach (18th, 5 points, 19 behind the leader). The numbers are right, but the bottom 6 were expected.
- **What the trace shows:** `get_team_ranking(season=2026, from_position=18, to_position=18)` returned 1 row.
- **Cause:** **bad parameter**. The model read "the bottom" as position 18 only. The tool did exactly what it was
  asked, and the model read the one row correctly.
- **Fix I would make:** say in the tool description "for 'bottom of the table' use from_position=13,
  to_position=18", or add a `bottom_n` parameter so the model doesn't have to work out positions.

### 3. Q06: missing tool, so it declined an answerable question

- **Question / answer:** *When in a match are most goals scored?* It said it has no tool that aggregates goal
  minutes and offered other questions. Honest, but the data does have every goal's minute (reference: most goals
  in 76&ndash;90).
- **What the trace shows:** only `get_data_freshness()` (1 row). No tool could answer it.
- **Cause:** **missing tool** (my choice to keep five narrow tools). The model handled it well: it did not invent
  a distribution, it said exactly why it couldn't answer. So this is a gap in my system, not a model failure.
- **Fix I would make:** the same aggregate tool as in failure 1 would answer Q06 and Q19.

## Monthly cost estimate

From my usage log I made 2 real decisions in my first week with the site (a lineup and a transfer). Over a
season that is about 2 decisions per week; with about 3 questions per decision that is about **26 questions per
month**, plus one evaluation run of 19 questions per milestone.

- Free models: **$0 per month** (as long as I stay under OpenRouter's free daily limit).
- Same tokens on a paid model: (26 + 19) questions &times; $0.00076 per question = **about $0.03 per month** on
  Claude Haiku 5.5 ($0.10 / $0.50 per million tokens). Even the most expensive question (Q19, $0.00145) would only
  make it $0.07. My early estimate assumed ~12,000 input tokens per question; the measured average is 5,113, so
  the real cost is lower than planned.

I updated this estimate in my Implementation Brief (section 4).
