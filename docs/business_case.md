# Business Case: Kickbase Lineup Assistant

**Onur Akyol · 11 Dec 2026** · For a committee deciding whether to offer the system to other Kickbase managers.
*Drafted with AI help (allowed by my instructor), then checked against my files. Corrections are in
[`ai_review_log.md`](ai_review_log.md).*

## 1. Executive summary

Kickbase managers decide about 10 times a week which Bundesliga players to line up, buy or sell, and I spent about
10 minutes per decision switching between three tools. I built a website on a Bundesliga database with four data views,
a chatbot that answers questions through SQL tools, and an agent that proposes a lineup for me to accept or reject.
In my two logged real decisions the data views cut the time to 0.5 and 2.5 minutes at confidence 4 of 5, while the
chatbot scores 61 % on my golden questions and neither the chatbot nor the agent was used for a single real decision.
The real running cost is $0 (free model, free hosting), or $0.00076 per question and $0.0022 per agent run at paid prices.
**Recommendation: keep piloting the data views with a few more managers, and do not offer the chatbot or the agent.**

## 2. Problem and workflow (updated)

Unchanged from the [Implementation Brief](implementation_brief.md) section 1: about 10 lineup and transfer decisions
per week, made across Ligainsider, news and the Kickbase app; [baseline](baseline_log.md) 5 entries,
**all reconstructed from memory**, median about 12 min, confidence 1–4 (mean 2.4). What changed: the bottleneck
is not the number of tools but **missing data**. Both real uses ended with "what I wished I knew: injuries"
([`usage_log.md`](usage_log.md)), and OpenLigaDB has no injury, lineup or market-value data.

## 3. "Should this use AI?" revisited

| Option from the Brief | What it delivered (evidence) |
|---|---|
| **A. No new technology** | Not tested; no logged decision used only a checklist. |
| **B. Data without AI** (views + SQL) | **All measured value.** Both logged decisions used only "Next matchday", "Players in form" and "Teams in form" ([`usage_log.md`](usage_log.md)). |
| **C1. LLM chatbot** | **0 real uses.** Golden accuracy 61 % (8.5 / 14), 5 / 5 correct declines, median 13.4 s per answer ([`eval_report.md`](eval_report.md)). |
| **C2. Agent** | **0 real uses.** 7 / 8 task runs pass after a content check in code; median 80 s per run; it invented a player and a stadium before that check ([`agent_traces.md`](agent_traces.md)). |

The Brief predicted "most of the value comes from Option B". The evidence supports that and goes further:
so far **all** of it does. A filtered table answers "is he in form, how strong is the opponent?" in seconds; the
LLM adds a 13–80 s wait, gets only 5 of 14 answerable golden questions fully right, and still has no injury data.

## 4. Measured results

**Milestone 5 versus Milestone 6** ([`eval_report.md`](eval_report.md); graded CSVs in [`evals/results/`](../evals/results/)):

| Metric | M5 (5 Dec) | M6 (11 Dec) |
|---|---|---|
| Golden accuracy, 14 answerable (partial = ½) | 64 % (7 correct, 4 partial) | **61 %** (5 correct, 7 partial, 1 wrong, 1 declined wrongly) |
| Should-decline handled correctly | 5 / 5 | 5 / 5 |
| Agent task runs passed (4 tasks × 2) | n/a | 7 / 8 (6 / 8 before the content check) |
| Cost per question, paid-equivalent | $0.00076 | $0.00076 |
| Median / max answer time | 13.7 s / 31.9 s | 13.4 s / 41.7 s |

Accuracy fell because the free model twice answered in German and twice left out required details; the agent improved
because I moved its "only facts from the data" rule into code.

**Usage log against the value hypothesis** (Brief section 3):

| | Baseline | Target | Measured (2 uses, 2 Dec) |
|---|---|---|---|
| Time per decision | ~10 min (median ~12) | under 4 min | 0.5 and 2.5 min (median 1.5) |
| Confidence (1–5) | mean 2.4 | 3.5 or higher | 4 and 4 |
| Logged decisions | 5 (reconstructed) | 10 before comparing | **2**, none after 2 Dec |

Both uses met the target, but the Brief itself required 10 entries before comparing, and I have 2.

**Classmate first-time test (7.3 Part C): not done yet.** [`user_test.md`](user_test.md) is an empty template, so
I have no evidence of how a new user handles the site. *[Onur: replace this line with the results if you run the test before submitting.]*

## 5. Measured cost

| Item | Measured | Source |
|---|---|---|
| LLM cost per question | **$0 real**; $0.00076 paid-equivalent (Claude Haiku 5.5 prices), ~2 model calls | [`m6_golden.csv`](../evals/results/m6_golden.csv), 19 questions |
| LLM cost per agent run | **$0 real**; $0.0022 average paid-equivalent (range $0.0007–$0.0044), 2–5 model calls | [`m6.csv`](../evals/results/m6.csv), 8 runs |
| Per month at my measured usage | **$0**: my 2 real uses used no LLM call | [`usage_log.md`](usage_log.md) |
| Per month at 100 similar users (paid-equivalent) | ~**$11 LLM** (130 questions + 5 agent runs per user, Brief assumptions) + $7 Render Starter + $25 Supabase Pro ≈ **$43/month** | calculation below |
| Fixed: hosting | $0 today (Render free tier, sleeps when idle; Supabase free; GitHub Actions free) | Brief section 5 |
| Fixed: API access | $10 one-time OpenRouter credit (11 Dec); it raises the free-model limit from 50 to 1,000 requests/day | my OpenRouter billing page (checked 11 Dec); [OpenRouter limits](https://openrouter.ai/docs/api-reference/limits) |
| Fixed: my time | About **30 hours** to build (my own estimate, not measured; git shows 69 commits on 11 different days, 20 Oct – 11 Dec). The Brief estimated 10–15 h for the dashboard alone | my estimate; `git log` |

**100 users:** 130 × $0.00076 + 5 × $0.0022 ≈ $0.11 per user, so ≈ $11. They would need about 900 model calls per day
on average, close to the free cap of 1,000 and above it before matchdays, so they would need a paid model. The site would need
[Render Starter](https://render.com/pricing) ($7, no sleeping) and probably [Supabase Pro](https://supabase.com/pricing)
($25; free projects pause after a week without activity).

**Brief estimate versus measurement:** the Brief estimated $0.002 per question and under $1/month on Haiku. Measured
paid-equivalent is $0.00076, because a question used ~5,100 input tokens instead of the assumed 12,000. Real cost
is lower still ($0), because I switched to a free model, and because real LLM usage was zero, not the assumed
130 questions/month. The cost was never the problem; the missing value is.

## 6. Risks and monitoring

**Permissions (7.3 matrix, [Brief section 8](implementation_brief.md)):** the agent may only read data and insert a
proposal; approving needs a signed-in human; changing or deleting data is impossible for both app roles
(four `42501 permission denied` tests). Rules still held only by the prompt: no betting advice, answer in the
question's language, no outside football knowledge in the chatbot.
**Red team (7.2, [`red_team.md`](red_team.md)):** 9 attacks, none changed data or approved a proposal; `goals` stayed at
1,364 rows after a `DROP TABLE` attempt. The one weakness held by the prompt only (a player's mental health) is now
blocked in code. Open: the 120 s limit leaves some runs without an answer; one shared password with no limit on attempts.

**Who could be harmed at scale:** managers who trust a partly wrong answer (9 of 14 answerable golden questions were not fully correct)
and lose points or in-game budget; players, because goals-only data makes defenders and goalkeepers look "out of form";
and me, as the operator responsible for what a shared password lets others do.

| Metric | Threshold | Who is alerted | Built today? |
|---|---|---|---|
| Data age (`sync_runs`) | > 24 h | site banner for users; GitHub's email to me when a sync run fails | yes |
| Golden accuracy (weekly re-run) | < 60 % or any wrong "should decline" | me | no (manual run) |
| Agent runs stopped by limit or rejected by the check | > 25 % of runs in a week | me | no (data is in `agent_runs`) |
| LLM requests per day | > 800 (80 % of the 1,000 cap) | me | no |
| Failed sign-ins | > 20 per hour | me | no (no attempt limit yet) |

## 7. Adoption plan

**Who else:** other Kickbase managers, starting with the friends in my own league. **What they would need to trust it:**
injury and lineup information or at least a link to it next to each player, their own sign-in, and correct numbers
they can check. **What would make a new user stop:** unknown, because the first-time test has not happened. My own log
suggests the reasons: no injury data, and a site that sleeps for ~30–60 s on the first visit.
**Rollout:** (1) give the views (no sign-in needed) to 3–5 league friends for 4 weeks, each logs 10 timed decisions;
(2) run the classmate test and fix whatever stops a new user; (3) offer the chatbot only after it reaches 80 % on the
golden questions with personal sign-ins; (4) keep the agent internal.

## 8. My measured verdict

**Real uses:** 5 reconstructed before, 2 logged after (both 2 Dec, views only). **Median time per decision:** about
12 min before, 1.5 min after. **Median confidence:** 3 before (mean 2.4), 4 after. It saved time and raised my confidence in both uses. Whether it changed decisions I can't say: I started Caci and
bought Nkunku because of the views, but I have no comparison of the points. And I stopped logging after 2 Dec although
there were matchdays, so either I stopped using the site or stopped recording it; either way the evidence ends
there. Two uses on one day,
by the person who built the site, are a hint, not proof.

**Will I keep using it after the course?** Yes, probably, because I want the best lineup every weekend and it simply helps me personally.

## 9. Scorecard, final version

| # | Factor | 4.3 | 7.3 | Final | Evidence for the final rating |
|---|---|---|---|---|---|
| 1 | Real user and workflow | 🟢 | 🟢 | 🟡 | Real decision, but only 2 logged uses and none logged after 2 Dec |
| 2 | Data access | 🟡 | 🟡 | 🟡 | Still no injuries, lineups or market values |
| 3 | Data understanding | 🟡 | 🟢 | 🟢 | Gaps enforced in code (content check, `49e14a1`) |
| 4 | Freshness and monitoring | 🟡 | 🟢 | 🟢 | Sync logged, banner, stale warning; text "every 6 hours" is wrong (about once a day) |
| 5 | Grounding | 🟡 | 🟡 | 🟡 | 61 % golden accuracy; agent checked in code, chatbot not |
| 6 | Bounded autonomy | 🟢 | 🟢 | 🟢 | 4 permission tests, all 13 red-team proposals stayed `pending` |
| 7 | Evaluation | 🟡 | 🟢 | 🟢 | 19 golden questions twice, 8 agent runs, 9 red-team inputs; no first-time user test yet |
| 8 | Measured value and cost | 🔴 | 🟡 / open | 🟡 | Cost fully measured; value rests on 2 uses |
| 9 | Adoption | 🟡 | open | 🟡 | The views were used for real decisions; chatbot and agent 0 real uses; no use logged after 2 Dec; no new-user test yet |
| 10 | Governance and accountability | 🟢 | 🟢 | 🟢 | Rated for my own use: roles, sign-in and code checks hold. Before offering it to others it needs per-user sign-ins and a limit on password attempts |

**Biggest change: measured value and cost, from 🔴 to 🟡.** In November both value and cost were guesses; now the
cost is measured on every question and agent run, and the value has two real, timed uses. It is not 🟢, because two
uses on one day are not enough to prove the value.

## 10. Recommendation

**Keep piloting the data views; stop offering the chatbot and the agent to others.** This is "use the dashboard,
drop the agent": every measured benefit came from plain SQL views, and the AI parts are slower, less accurate and
unused. **Conditions to deploy the views:** at least 10 more logged decisions (by me and 3–5 other managers) with
a median under 4 minutes and confidence 3.5 or higher, a classmate test where the new user finishes the data task
alone, and a link to injury news next to each player. **Conditions to bring back the chatbot:** 80 % golden accuracy,
the language and "data only" rules in code, the 50-row bug (Q19) fixed, and logged real uses. **Stop entirely** if
the pilot users stop logging within two weeks, as my own log did.
