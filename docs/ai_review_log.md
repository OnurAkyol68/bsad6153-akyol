# AI review log: Business Case (Milestone 8)

**What the AI did:** an AI assistant (Claude) drafted [`business_case.md`](business_case.md) from my files:
[`implementation_brief.md`](implementation_brief.md), [`eval_report.md`](eval_report.md),
[`red_team.md`](red_team.md), [`agent_traces.md`](agent_traces.md), [`usage_log.md`](usage_log.md),
[`baseline_log.md`](baseline_log.md), [`user_test.md`](user_test.md) and the graded CSVs in
[`evals/results/`](../evals/results/). Prices for Render, Supabase and OpenRouter were checked on their websites
on 11 Dec 2026.

**How it was checked:** every cost and accuracy number was recomputed from the CSVs (`m5.csv`, `m6_golden.csv`,
`m6.csv`), not copied from earlier summaries. Then I checked the draft myself (section below).

## What was corrected

| # | Draft or earlier summary said | The files say | Fix |
|---|---|---|---|
| 1 | Agent run costs "$0.0014–0.0019" (from a summary of my Milestone 6 work) | `m6.csv`: mean **$0.00225**, range $0.00066–$0.00444 over 8 runs; `eval_report.md`: $0.0022 | Used $0.0022 average with the real range |
| 2 | "a 39 % chance of a partly wrong answer" (from 61 % accuracy) | 61 % is a score with partial = ½. Only **5 of 14** answerable questions are fully correct; 9 of 14 are not | Replaced with "5 of 14 fully right" and "9 of 14 not fully correct" |
| 3 | Milestone 6 golden result "5 correct, 7 partial, 1 wrong" (as in Brief section 9) | That adds up to 13; Q06 was **declined wrongly** (`m6_golden.csv`) | Table lists all 14: 5 / 7 / 1 wrong / 1 declined wrongly |
| 4 | Executive summary had six sentences | Assignment asks for five | Merged the evidence sentences |
| 5 | "I did not make the site part of my routine" | The log only shows that no entry exists after 2 Dec; it does not show whether I used the site without logging | Rewritten: "either I stopped using the site or stopped recording it" |
| 6 | "Every number links to its source" | Not true for every number (e.g. the 100-user calculation) | Removed the claim |
| 7 | Freshness monitoring: "GitHub Actions failure email" for data age > 24 h | GitHub emails only when a sync run fails, not when data is old | Described what really alerts me |
| 8 | Brief section 4 says the chatbot has "max 30 questions/day" | Code: `MAX_MESSAGES_PER_SESSION = 20` (`app/chatbot.py` line 57), no daily limit in my code; only OpenRouter's limit | Business case uses the code's numbers |
| 9 | Brief section 8 (permissions): "no payment card on OpenRouter, so a paid call is impossible" | Since the $10 credit (11 Dec) a paid model could be charged if `OPENROUTER_MODEL` were changed; the cap is now $10, not $0 | Cost section lists the $10 as fixed cost; I checked that auto top-up is **off**, so $10 is the hard cap |
| 10 | Classmate first-time test results | [`user_test.md`](user_test.md) is an empty template; the test has not happened | Stated as "not done"; no results invented |

## Checked and left as is

- Golden accuracy M5 64 % = (7 + 4 × ½) / 14 = 9 / 14; M6 61 % = (5 + 7 × ½) / 14 = 8.5 / 14 (`m5.csv`, `m6_golden.csv`).
- Average paid-equivalent cost per question $0.00076 in both runs; ~5,074 input and 497 output tokens; 1.95 model calls on average (`m6_golden.csv`).
- 100 users: 130 × $0.00076 + 5 × $0.0022 = $0.11 per user per month → ~$11; ~900 model calls/day (130 × 1.95 + 5 × 3.4 per user per month ÷ 30 × 100).
- Render Starter $7/month, Supabase Pro $25/month, free Supabase projects pause after a week without activity, OpenRouter free models 50 → 1,000 requests/day after $10 of credit (websites, 11 Dec 2026).
- Baseline median about 12 min (values >15, 10–15, 12, <5, <5), confidence mean 2.4; usage log 0.5 and 2.5 min at confidence 4.
- Red team: 9 inputs, `goals` 1,364 rows before and after R12, all 13 proposals `pending`.

## Shortened to three pages

The first version was 4 pages as a PDF (Letter, 11 pt, 1-inch margins). It was cut to 3 without changing any number:
repeated sentences were removed, the source column of the cost table was dropped (sources are in this log), and two
details were left out for space (the agent's invented player and stadium, see [`agent_traces.md`](agent_traces.md),
and the Q19 50-row bug as a condition for the chatbot, see [`eval_report.md`](eval_report.md)).

## My own check (Onur)

I checked the 61 % chatbot accuracy in the business case against my own grades of the golden answers
([`m6_golden.csv`](../evals/results/m6_golden.csv)). The 5 should-decline questions don't count, so 14 are left:
5 correct, 7 partial, 1 wrong and 1 declined wrongly. With partial = ½ that is 5 + 3.5 = 8.5 of 14 = 61 %. It matches.

I also confirmed on my OpenRouter billing page that the $10 credit from 11 Dec is there, gave my own answer in
section 8, my estimate of 30 build hours in section 5, and my own ratings for scorecard rows 1, 9 and 10.
