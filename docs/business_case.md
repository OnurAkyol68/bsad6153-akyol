# Business Case: Kickbase Lineup Assistant

**Onur Akyol · 11 Dec 2026** · Drafted with AI, checked against my files ([AI review log](ai_review_log.md)).

## 1. Executive summary

Kickbase managers decide about 10 times a week which Bundesliga players to line up, buy or sell, and I spent about
10 minutes per decision switching between three tools. I built a website on a Bundesliga database with four data views,
a chatbot that answers questions through SQL tools, and an agent that proposes a lineup for me to accept or reject.
In my two logged real decisions the data views cut the time to 0.5 and 2.5 minutes at confidence 4 of 5, while the
chatbot scores 61 % on my golden questions and neither the chatbot nor the agent was used for a single real decision.
The real running cost is $0 (free model, free hosting), or $0.00076 per question and $0.0022 per agent run at paid prices.
**Recommendation: keep piloting the data views with a few more managers, and do not offer the chatbot or the agent.**

## 2. Problem and workflow (updated)

As in the [Brief](implementation_brief.md): ~10 decisions a week across Ligainsider, news and the Kickbase app
([baseline](baseline_log.md): 5 entries, **reconstructed from memory**). New: the bottleneck is **missing data**. Both
real uses ended with "wished I knew: injuries", and OpenLigaDB has no injury or lineup data.

## 3. "Should this use AI?" revisited

| Option from the Brief | What it delivered (evidence) |
|---|---|
| **A. No new technology** | Not tested. |
| **B. Data without AI** (views + SQL) | **All measured value.** Both logged decisions used only "Next matchday", "Players in form" and "Teams in form". |
| **C1. LLM chatbot** | **0 real uses.** 61 % golden accuracy; only 5 of 14 answerable questions fully right; median 13.4 s per answer. |
| **C2. Agent** | **0 real uses.** 7 / 8 task runs pass after a content check in code; median 80 s per run. |

The Brief predicted "most of the value comes from Option B"; so far **all** of it does.

## 4. Measured results

**Milestone 5 versus Milestone 6** ([`eval_report.md`](eval_report.md), [`evals/results/`](../evals/results/)):

| Metric | M5 (5 Dec) | M6 (11 Dec) |
|---|---|---|
| Golden accuracy, 14 answerable (partial = ½) | 64 % (7 correct, 4 partial) | **61 %** (5 correct, 7 partial, 1 wrong, 1 declined wrongly) |
| Should-decline handled correctly | 5 / 5 | 5 / 5 |
| Agent task runs passed (4 tasks × 2) | n/a | 7 / 8 (6 / 8 before the content check) |
| Cost per question, paid-equivalent | $0.00076 | $0.00076 |
| Median / max answer time | 13.7 s / 31.9 s | 13.4 s / 41.7 s |

Accuracy fell because the free model twice answered in German and twice left out required details.
**Usage log against the value hypothesis** (Brief section 3):

| | Baseline | Target | Measured (2 uses, 2 Dec) |
|---|---|---|---|
| Time per decision | ~10 min (median ~12) | under 4 min | 0.5 and 2.5 min (median 1.5) |
| Confidence (1–5) | mean 2.4 | 3.5 or higher | 4 and 4 |
| Logged decisions | 5 (reconstructed) | 10 before comparing | **2**, none after 2 Dec |

Both uses met the target, but the Brief required 10 entries before comparing. **Classmate first-time test (7.3 Part C): not done yet**; [`user_test.md`](user_test.md) is an empty template, so I
have no evidence of how a new user handles the site.

## 5. Measured cost

| Item | Measured |
|---|---|
| Per question | **$0 real**; $0.00076 paid-equivalent (Claude Haiku 5.5 prices), ~2 model calls (19 questions) |
| Per agent run | **$0 real**; $0.0022 average paid-equivalent (range $0.0007–$0.0044), 2–5 model calls (8 runs) |
| Per month, my measured usage | **$0**: my 2 real uses made no LLM call |
| Per month, 100 similar users | ~**$11 LLM** + $7 Render Starter + $25 Supabase Pro ≈ **$43** |
| Fixed: hosting and API | Hosting $0 (Render, Supabase, GitHub free tiers); $10 one-time OpenRouter credit (11 Dec, auto top-up off) for 1,000 free requests/day |
| Fixed: my time | About **30 hours** (my own estimate, not measured; 69 commits on 11 days, 20 Oct – 11 Dec) |

**100 users** (Brief assumption: 130 questions + 5 agent runs per user and month) ≈ $0.11 each, but ~900 model calls a
day, near the free cap, so a paid model, [Render Starter](https://render.com/pricing) and
[Supabase Pro](https://supabase.com/pricing) would be needed. **Versus the Brief:** it estimated $0.002 per question; measured is $0.00076, because a question used
~5,100 input tokens, not 12,000; real cost is $0 because of the free model and zero real LLM use.

## 6. Risks and monitoring

**Permissions ([7.3 matrix](implementation_brief.md)):** the agent only reads data and inserts proposals; approving
needs a signed-in human; no app role can change data (four `42501` tests). Prompt-only: no betting advice, answer language.
**Red team (7.2, [`red_team.md`](red_team.md)):** 9 attacks; none changed data or approved a proposal (`goals` 1,364 rows
before and after a `DROP TABLE` attempt). The health question is now blocked in code. Open: one shared password with no
attempt limit. **Who could be harmed at scale:** managers who trust a partly wrong answer and lose points or in-game
budget; players, because goals-only data makes defenders look "out of form"; and me, as the responsible operator.

| Metric | Threshold | Who is alerted |
|---|---|---|
| Data age (`sync_runs`) | > 24 h | users (banner); me (failed-sync email) |
| Golden accuracy, weekly | < 60 % or a wrong decline | me |
| Agent runs stopped/rejected | > 25 % a week | me |
| LLM requests per day | > 800 (80 % of the cap) | me |
| Failed sign-ins | > 20 per hour | me |

Only the first alert exists today; the others need a small script on data I already log.

## 7. Adoption plan

**Who else:** other Kickbase managers, starting with my league. **To trust it they need:** a link to injury and lineup
news next to each player, their own sign-in, and numbers they can check. **What would make a new user stop:** unknown,
because the first-time test has not happened; my log points to missing injury data and the ~30–60 s wake-up of the
free host. **Rollout:** views to 3–5 league friends for 4 weeks (10 timed decisions each); then the classmate test and
fixes; the chatbot only at 80 % accuracy with personal sign-ins; the agent stays internal.

## 8. My measured verdict

**Real uses:** 5 reconstructed before, 2 logged after (2 Dec, views only). **Median time:** ~12 → 1.5 min.
**Median confidence:** 3 → 4. It saved time and raised my confidence both times. It changed two decisions (I started
Caci and bought Nkunku because of the views), but I can't say they were better. Nothing is logged after 2 Dec, so two
uses on one day, by the builder, are a hint, not proof.
**Will I keep using it after the course?** Yes, probably, because I want the best lineup every weekend and it simply helps me personally.

## 9. Scorecard, final version

| # | Factor | 4.3 | 7.3 | Final | Evidence |
|---|---|---|---|---|---|
| 1 | Real user and workflow | 🟢 | 🟢 | 🟡 | Real decision, but 2 logged uses, none after 2 Dec |
| 2 | Data access | 🟡 | 🟡 | 🟡 | Still no injuries, lineups or market values |
| 3 | Data understanding | 🟡 | 🟢 | 🟢 | Gaps enforced in code (content check) |
| 4 | Freshness and monitoring | 🟡 | 🟢 | 🟢 | Sync logged, banner, stale warning |
| 5 | Grounding | 🟡 | 🟡 | 🟡 | 61 %; agent checked in code, chatbot not |
| 6 | Bounded autonomy | 🟢 | 🟢 | 🟢 | 4 permission tests; 13 proposals stayed `pending` |
| 7 | Evaluation | 🟡 | 🟢 | 🟢 | 19 golden questions ×2, 8 agent runs, 9 attacks |
| 8 | Measured value and cost | 🔴 | 🟡 / open | 🟡 | Cost measured; value rests on 2 uses |
| 9 | Adoption | 🟡 | open | 🟡 | Views used; chatbot and agent never; no new-user test |
| 10 | Governance, accountability | 🟢 | 🟢 | 🟢 | For my own use; others need own sign-ins |

**Biggest change: measured value and cost, 🔴 → 🟡:** both were guesses in November; cost is now measured, value has
only two timed uses.

## 10. Recommendation

**Keep piloting the data views; don't offer the chatbot or the agent** ("use the dashboard, drop the agent"): every
measured benefit came from plain SQL views; the AI parts are slower, less accurate and unused.
**Deploy the views when** 10 more logged decisions (me and 3–5 managers) show a median under 4 min and confidence ≥ 3.5,
a classmate finishes the data task alone, and players link to injury news. **Revisit the chatbot at** 80 % golden
accuracy with its rules in code. **Stop** if pilot users stop logging within two weeks, as my own log did.
