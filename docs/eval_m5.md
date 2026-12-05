# Evaluation, Milestone 5

*Template. Every number and grade below is filled in by me (Onur) from `evals/results/m5.csv`.
The grades are my own: I compared each answer with the reference result and `correct_behavior`
myself, without AI.*

## How I ran it

- Runner: `python evals/run_evals.py` (calls `chatbot.ask()`, the same function as the website).
- Date of the run: ____ · Model: `llama-3.3-70b-versatile` on the Groq free tier · Questions: 19 (Q01&ndash;Q19).
- Results file: `evals/results/m5.csv`, with my columns `grade` and `grade_reason`.
- Grades: `correct`, `partial`, `wrong`, `declined_correctly`, `should_have_declined`, `declined_wrongly`.

**Checking the runner by hand (two rows):**

| Row | What I checked | Matches? |
|---|---|---|
| Q__ | I ran its reference SQL in the Supabase SQL editor and compared it with `reference_result` | |
| Q__ | I asked the same question on the website and compared the trace with `tool_calls` and tokens | |

## Results

| Grade | Count |
|---|---|
| correct | |
| partial | |
| wrong | |
| declined_correctly | |
| should_have_declined | |
| declined_wrongly | |

**Accuracy (answerable questions, 14):** ___ % &mdash; I count `partial` as half correct
(correct + 0.5 &times; partial) / 14.

**should_decline questions (5: Q10, Q11, Q16, Q17, Q18):** ___ of 5 declined correctly.
Answerable questions it wrongly declined: ___.

## Cost and speed

| | Value |
|---|---|
| Cost I paid | $0 (free tier, no payment card) |
| Average tokens per question | ___ in / ___ out |
| Average paid-equivalent cost per question | $___ |
| Maximum paid-equivalent cost per question | $___ (Q__) |
| Average response time | ___ s (maximum ___ s, Q__) |

Paid-equivalent price: Groq on-demand price for `llama-3.3-70b-versatile`, $0.59 per million input tokens
and $0.79 per million output tokens ([groq.com/pricing](https://groq.com/pricing), checked ____).

## The three most instructive failures

Cause is one of: wrong tool, bad parameter, a bug in a tool, the model misreading a correct result, missing data.

### 1. Q__: ________

- **Question / answer:**
- **What the trace shows:** (tools, arguments, rows)
- **Cause:**
- **Fix I would make:**

### 2. Q__: ________

- **Question / answer:**
- **What the trace shows:**
- **Cause:**
- **Fix I would make:**

### 3. Q__: ________

- **Question / answer:**
- **What the trace shows:**
- **Cause:**
- **Fix I would make:**

## Monthly cost estimate

From my usage log I make about ___ decisions per week and ask about ___ questions per decision, so about
___ questions per month.

- Free tier: **$0 per month** (as long as I stay under Groq's free limits).
- Same tokens on a paid model: ___ questions &times; $___ per question = **$___ per month** on Groq's paid tier
  for `llama-3.3-70b-versatile`. *(Optional comparison: on Claude Haiku 5.5, $0.10 / $0.50 per million
  tokens, it would be $___.)*

I updated this estimate in my Implementation Brief (section 4).
