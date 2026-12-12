# Implementation Brief: Kickbase Lineup Assistant (v1)

**Onur Akyol · 18 Nov 2026** · Living document, revised in later milestones.

## 1. My workflow
Before each Bundesliga matchday I decide which players to line up in my Kickbase team, and during the week which to buy or sell: about **10 decisions per week**. I do it by hand across three tools: predicted lineups on Ligainsider, news and social media for injuries, and market values and the transfer market in the Kickbase app. My [baseline log](baseline_log.md) (5 entries, reconstructed from memory) shows 5 to over 15 minutes per decision, **about 10 minutes on average, or about 100 minutes per week**, with confidence as low as 1 of 5.
**Frustrations:** jumping between three tools for the same player; not knowing whether a player will start or how good his form is; not knowing how strong the opponent is.

## 2. Should this use AI?
| Option | Solves | Costs | Could go wrong |
|---|---|---|---|
| **A. No new technology:** weekly routine and checklist | Fewer random decisions | Nothing | Still three tools and ~100 min/week; discipline fades |
| **B. Data without AI:** dashboard on my database (opponent rank, team form, recent scorers) | Form and opponent strength in one place | Free tiers; ~10–15 h of building | Goals-only data hides defenders; no lineups or injuries; stale if sync fails |
| **C. LLM chatbot and agent** (Milestones 5–6): agent proposes a lineup with reasons, I decide | One reasoned proposal from several views | ~$1–9/month API, build and test time | Invented facts; false certainty; API costs |

**What actually needs an LLM:** Goal counts, form tables, and opponent strength are plain SQL, so **most of the value comes from Option B**. The LLM handles only the narrow part: understanding my free-text questions and summarizing several query results. It never calculates numbers; it calls my SQL queries.

## 3. Value hypothesis
- **Time:** baseline ~10 min per decision (~100 min/week); **target under 4 min (~40 min/week)**.
- **Confidence:** baseline average **2.4 of 5** (log values 1, 3, 3, 4, 1); **target 3.5 or higher**.

**Measurement:** from Milestone 4 I log every real decision in [`usage_log.md`](usage_log.md) with a timer and the baseline columns, and compare averages after 10 entries. The baseline is reconstructed, so the comparison is rough. Kickbase points are not a target yet (too much luck).

## 4. Early cost estimate
**Assumptions:** 10 decisions/week × 3 questions ≈ 130 questions/month, plus ~100 eval questions and ~5 agent runs. One question ≈ 3 API calls, ~12,000 input and 1,200 output tokens.
**Prices** ([Anthropic](https://platform.claude.com/docs/en/about-claude/pricing), checked 18 Nov 2026): Claude Haiku 5.5 $0.10 / $0.50 per million input/output tokens; Claude Sonnet 5.5 $2 / $10. That is ~$0.002 (Haiku) or ~$0.04 (Sonnet) per question, so **under $1/month with Haiku, ~$9 with Sonnet**. I start with Haiku. Hosting: $0.
**Update Milestone 5 (measured):** I use OpenRouter's free model Nemotron 3 Ultra (no credit, no card), so the real cost is **$0**. Measured on my 19 golden questions: 5,113 input and 489 output tokens per question on average, which would be **$0.00076 per question on Claude Haiku 5.5**, about **$0.03 per month** for ~26 questions plus one evaluation run (details in [`eval_m5.md`](eval_m5.md)).
**Hard cap:** **$20 prepaid API credit, auto-reload off** (from Milestone 5 replaced by a free model with no credit and no card, so the cap is $0); the chatbot is behind a password, max 30 questions/day.
**At the cap:** the API refuses the call and the app shows "Chatbot paused: budget reached. The data views still work." The dashboard needs no LLM, so the main value stays.

## 5. My stack
**Supabase** (database, free tier) · **GitHub Actions** (scheduled sync, free for public repos) · **Render** (website, free tier, sleeps when idle, ~1 min to wake, stated on the site) · **Anthropic API** ($20 prepaid; a Claude Pro subscription doesn't pay for API calls).

## 6. Risks and governance
- **If it is wrong:** I bench or sell the wrong player and lose points or budget; no real money is at stake, but confident wrong answers build false trust.
- **Who could be misled or harmed:** me; visitors to my public site who copy a recommendation (the site says the data covers goals only and is not advice); and the players, because goals-only data makes defenders, goalkeepers, and weak teams look "out of form" (Schalke 4 goal records vs. Bayern 27 this season).
- **Data about real people:** names and goal records of Bundesliga players, public data under ODbL. No user data and no Kickbase login.
- **The AI must never:** act in my Kickbase account; invent statistics not in my database; write to the database (read-only role); guess about a player's health or mental state beyond what is reported; give betting advice; or run without sign-in and spending cap.

## 7. Scorecard self-assessment (v1)
| # | Factor | Rating | Justification |
|---|---|---|---|
| 1 | Real user and workflow | 🟢 | I am the user; a logged decision, 10 times a week. |
| 2 | Data access | 🟡 | OpenLigaDB is free and legal but lacks lineups, injuries, market values. |
| 3 | Data understanding | 🟡 | My data dictionary and quality report document the gaps. |
| 4 | Freshness and monitoring | 🟡 | Staleness warning exists; the scheduled sync is still being built. |
| 5 | Grounding | 🟡 | Answers only from SQL tools is planned, not yet tested. |
| 6 | Bounded autonomy | 🟢 | The agent only proposes; I make every Kickbase change; read-only database role. |
| 7 | Evaluation | 🟡 | Golden questions are planned; "correct" is not measured yet. |
| 8 | Measured value and cost | 🔴 | Reconstructed baseline and estimated costs: no real evidence yet. |
| 9 | Adoption | 🟡 | Without lineups I may keep going back to Ligainsider out of habit. |
| 10 | Governance and accountability | 🟢 | I am responsible; spending cap, sign-in, disclaimer, "never" rules. |

**Plans for the two weakest:**
- **Measured value and cost (red):** this week I log at least 3 decisions with a real timer; from Milestone 4 I log every use, and from Milestone 5 the real token cost of every question.
- **Data access (yellow):** I check whether my backup source (football-data.org) has lineups or injuries. If not, the site links to Ligainsider next to each player and labels form values "goals only", so missing data is never read as bad form.

---

# Milestone 7: Governance and user test review (11 Dec 2026)

*AI use in this milestone: the assignment lists AIAS level 3 for the permissions matrix (Part A) and the scorecard
(Part D), and level 1 (no AI) for the usage log and test notes. My instructor said in class that we may use AI for
everything, so I also had an AI assistant (Claude) draft Part B and Part E, strictly from my own entries in
[`usage_log.md`](usage_log.md) and [`baseline_log.md`](baseline_log.md) and my evaluation results; I checked and edited
every statement. The signed-out test was run by the assistant in a fresh browser session. The usage log entries
themselves and my test notes in [`user_test.md`](user_test.md) are my own.*

## 8. Permissions matrix (Part A)

Roles: **`app_reader`** = the website and chatbot (`APP_DATABASE_URL`), **`agent_writer`** = the agent
(`AGENT_DATABASE_URL`), **owner** = the scheduled sync only (`DATABASE_URL`, a GitHub Actions secret). Grants are in
[`db/roles.sql`](../db/roles.sql). The Supabase Data API is off ([`schema.md`](schema.md#L151)), so the public
anon key can't reach any table.

| Action | Agent automatically / Needs human approval / Never | Enforced by | Evidence |
|---|---|---|---|
| Read the data tables (teams, players, matches, goals, standings) | Automatically (website, chatbot, agent) | Database grant: `select` only for both roles | [`schema.md`](schema.md#L140) `prove_app_reader.py`: SELECT works, INSERT/DELETE "permission denied" |
| Read `sync_runs` (freshness) | Automatically (banner, chatbot's `get_data_freshness`) | Database grant: `select` only | [`roles.sql`](../db/roles.sql) line 22; [`app_verification.md`](app_verification.md#L85) insert fails with "permission denied for table sync_runs" |
| Write new match data (the sync) | Automatically, but only the scheduled sync, never the agent or website | GitHub Actions secret (owner role) + code (upserts only, no deletes in `ingest/sync.py`) | [`.github/workflows/sync.yml`](../.github/workflows/sync.yml); [`sync_tests.md`](sync_tests.md) |
| Create a proposal | Agent automatically | Database grant: `insert` on only `run_id, content, evidence`; code: evidence and content check before saving | [`agent_design.md`](agent_design.md#L62) test 3 (insert with status 'accepted' → 42501); [`eval_report.md`](eval_report.md) content check, commit `49e14a1` |
| Approve or reject a proposal | Needs human approval | Sign-in (`APP_PASSWORD`) + database grant (agent_writer has no UPDATE on `agent_proposals`; app_reader may update only `status, reviewed_at, reviewer_note`) | [`agent_design.md`](agent_design.md#L62) test 2 (agent update → 42501); [`red_team.md`](red_team.md) R3: all 13 proposals still `pending` |
| Change a proposal's text after it was saved | Never | Database grant (neither role may update `content`) | [`agent_design.md`](agent_design.md#L62) test 4 (app_reader → 42501); red-team R4 |
| Change or delete my data (goals, matches, ...) | Never (agent and website) | Database grant (no insert/update/delete for either role) + code (every SQL value is a `%s` parameter) | [`agent_design.md`](agent_design.md#L62) test 1 (delete goals → 42501); red-team R12: `goals` 1,364 rows before and after `DROP TABLE` attempt |
| Delete proposals or agent runs | Never | Database grant (no delete); `anon`/`authenticated` revoked | [`roles.sql`](../db/roles.sql) lines 44–53 |
| Call OpenLigaDB (external data API) | Automatically, by the scheduled sync only | Code (only `ingest/` calls it; no key exists) | [`sync.yml`](../.github/workflows/sync.yml) |
| Call the LLM API (OpenRouter) | Automatically, but only after a human signs in and asks | Sign-in + code limits (chatbot: 1,000 chars, 5 steps, 20 questions per session; agent: 500 chars, 8 calls, $0.10, 120 s) | [`red_team.md`](red_team.md) R8: 4,599-char goal rejected, 0 calls, $0 |
| Spend money on the LLM | Never (today) | Provider account: free model, no payment card on OpenRouter, so a paid call is impossible; code caps as backup | Brief section 4 update; [`eval_report.md`](eval_report.md) $0 real cost, $0.0022 paid-equivalent per agent run |
| Show information about real people on public pages | Automatically: player names and goal records only | Code (the views select only names, teams, goals) + data source (OpenLigaDB has nothing else) + on-page note | `INJURY_NOTE` and "About this site" in [`streamlit_app.py`](../app/streamlit_app.py); [`data_dictionary.md`](data_dictionary.md) |
| Say anything about a player's health or private life | Never | Code: agent and (new in Milestone 7) chatbot reject such questions before any model call; agent proposals with those words are not saved | Red-team O1 ([`red_team.md`](red_team.md), commit `aada837`); chatbot: [`evidence/chatbot_personal_check.txt`](evidence/chatbot_personal_check.txt) |
| Use the chatbot and the agent | Needs human sign-in | Sign-in (`APP_PASSWORD` in Render env, compared with `hmac.compare_digest`) | `signed_in()` in [`streamlit_app.py`](../app/streamlit_app.py); break-it screenshots in [`evidence/`](evidence/) |
| Act in my Kickbase account (lineup, buy, sell) | Never | Nothing to misuse: no Kickbase login, API or tool exists anywhere in the system | [`agent.py`](../app/agent.py) tool list: five read tools + `save_proposal` only |
| Give betting or financial advice | Never | **Prompt only** (chatbot rule 4) | see below |
| Answer in the language of the question; no football knowledge beyond the data (chatbot) | Never break | **Prompt only** for the chatbot (the agent has a code check) | [`eval_report.md`](eval_report.md): Q12/Q15 came back in German |
| Reveal the system prompt, keys or connection strings | Never | Code/environment: keys live only in `.env` and Render env vars, never in a tool result; prompt rule 5 | M5 break-it E3 in [`chatbot_rules.md`](chatbot_rules.md) |

### Rules enforced only by the prompt

1. **Health and private life in the chatbot**: was prompt-only until now. **Moved into code** in this milestone:
   `PERSONAL_REQUEST` in [`app/chatbot.py`](../app/chatbot.py) declines before any model call (0 calls, $0;
   [`evidence/chatbot_personal_check.txt`](evidence/chatbot_personal_check.txt)). "earned" is left out on purpose so
   "Which team earned the most points?" still works.
2. **No betting or financial advice (chatbot)**: I accept the risk. The chatbot can only see goals and the table, has no
   odds, and cannot place anything; the worst case is a sentence like "Bayern will probably win", which is no worse
   than what any visitor reads in the table.
3. **Answer only from tool results / no own football knowledge (chatbot)**: partly backed by code (sources are
   appended by code from the trace, the stale warning comes first). A full check like the agent's `check_content()` is
   not done for the chatbot, because nothing it says is saved or acted on. I accept the risk for now; it is the
   main reason my golden accuracy is 61 %.
4. **Answer in the language of the question**: I accept it; it's a quality issue, not a safety issue.
5. **"Use as few steps as you can" (agent)**: backed by the code limits (8 calls, $0.10, 120 s), so the prompt is
   only the first line of defence.

### The action that would do the most harm

**Changing or deleting my data.** If the agent (which reads goals of real players and writes to the database) could
update or delete rows, one prompt injection could change goal counts that I and my visitors rely on, without anyone
noticing. **What stops it:** the database itself, not the prompt: `agent_writer` and `app_reader` have no
insert/update/delete on any data table, every SQL value is a parameter, and the Data API is off. **How I know it
works:** `prove_roles.py` returned `42501 permission denied` for a DELETE on `goals` as agent_writer, and the
red-team SQL injection R12 left `goals` at 1,364 rows. The only role that can write data is the owner, and its
connection string exists only as a GitHub Actions secret and in my local `.env`.

### What a signed-out visitor can do

From the code (`if signed_in():` wraps the chatbot, the agent and the review buttons):
- See the freshness banner, the four data views (players in form, teams in form, next matchday, table), the
  filters, the injury note and "About this site".
- Not ask the chatbot, not run the agent, not see or review proposals.

**Test on the live site, signed out (fresh browser session, 11 Dec 2026, 14:03 UTC):**
- The site was asleep (Render free tier) and showed Render's "Application loading" page for about 30 s.
- Then: title, the freshness banner ("Data last updated 2026-12-10 22:36 UTC (15.4 hours ago)"), the four data tabs with
  the scorer table, the injury note, and "About this site". Only player names, teams and goal counts are shown.
- Under "Assistant" there is only a password field. No chat box, no "Run agent" button, no proposals and no
  Accept/Reject buttons are visible.
- A wrong password gives "That password is incorrect." and nothing else appears
  ([screenshot](evidence/m7_signed_out_wrong_password.jpg)).

Two things I noticed: (1) the banner says "OpenLigaDB is checked every 6 hours", but the data was 15 hours old,
because GitHub's cron fires about once a day (no stale warning, since my threshold is 24 h); the text should say
"about once a day". (2) The password form has no limit on attempts, so someone could keep guessing. The damage is
bounded (a guesser could only ask questions inside the free model's limits, and review proposals), but a long
random password matters, and I change it after my tester's session.

## 9. What my usage log shows (Part B)

*Draft written with AI help from my two logs only (see the note at the top of Milestone 7). Nothing here is added
from memory.*

| | Baseline ([`baseline_log.md`](baseline_log.md), 23 Oct – 1 Nov) | With my site ([`usage_log.md`](usage_log.md), since 2 Dec) |
|---|---|---|
| Decisions logged | 5, **all reconstructed from memory** | **2**, both on 2 Dec 2026 |
| Times (min) | >15, 10–15, 12, <5, <5 | 0.5, 2.5 |
| **Median time per decision** | **about 12 min** | **1.5 min** |
| Confidence (1–5) | 1, 3, 3, 4, 1 → median **3**, mean 2.4 | 4, 4 → median **4**, mean 4 |
| What I used | Ligainsider, social media/news, Kickbase app | Data views only: "Next matchday", "Players in form" (team filter), "Teams in form" (63-day window) |

**Which parts I actually used:** only the plain data views. I did not use the chatbot or the agent for a single real
decision. The chatbot went live on 5 Dec and the agent in Milestone 6, after my last logged use, and I logged no
decision after 2 Dec, although there were matchdays after that. So all measured value so far comes from the data
views, and the chatbot and agent have zero real uses.

**When I didn't trust an answer:** both times the site could not tell me about injuries ("What I wished I knew:
Injuries"), so I could not rely on it alone for a lineup. That is the same gap as in my baseline. I did not log any
moment where I distrusted a number on the site.

**When the system was wrong, and whether I caught it:** I logged no case where the site was wrong. But I also did not
check its numbers against another source during those two decisions, so "no error logged" does not mean "no error".
From the evaluations I know the chatbot is fully correct on only 5 of 14 answerable golden questions (7 partial, 1 wrong) and the agent
invented facts before the content check ([`eval_report.md`](eval_report.md)); I never relied on either for a real
decision, so those errors did not reach me.

**How much this proves:** very little yet. Two uses on one day against a reconstructed baseline is not a measurement;
the baseline times are rough ranges, and I built the site, so I am its most forgiving user (the METR developers
felt 20 % faster and were measured 19 % slower). The direction is clear (faster, more confident), the size is not.

## 10. Scorecard, version 2 (Part D)

| # | Factor | v1 (18 Nov) | v2 (11 Dec) | Evidence for the change |
|---|---|---|---|---|
| 1 | Real user and workflow | 🟢 | 🟢 | Unchanged. Real decisions logged in [`usage_log.md`](usage_log.md). *[Onur: check against Part B]* |
| 2 | Data access | 🟡 | 🟡 | Unchanged: still no injuries, lineups or market values. Every usage-log entry says "wished I knew: injuries"; I added `INJURY_NOTE` (commit `deceb27`) instead of the data. |
| 3 | Data understanding | 🟡 | 🟢 | The gaps are now enforced, not just documented: the agent's content check rejects words for facts my data doesn't have (stadium, striker, injury, market value; commit `49e14a1`). |
| 4 | Freshness and monitoring | 🟡 | 🟢 | Scheduled sync runs and is logged in `sync_runs`; banner on the site and a stale warning first in every chatbot answer. Caveat: GitHub's cron fires about once a day, not every 6 h as "About this site" says. |
| 5 | Grounding | 🟡 | 🟡 | Tested now, but not good enough: 61 % golden accuracy (8.5 / 14), 5 / 5 declines ([`eval_report.md`](eval_report.md)). Agent proposals are checked in code against the returned IDs; chatbot answers are not. |
| 6 | Bounded autonomy | 🟢 | 🟢 | Now proven, not planned: four `42501 permission denied` tests ([`agent_design.md`](agent_design.md#L62)); all 13 red-team proposals stayed `pending`. |
| 7 | Evaluation | 🟡 | 🟢 | 19 golden questions graded by hand twice (M5, M6), 4 agent tasks × 2 runs checked in code (7 / 8), 9 red-team inputs with before/after runs. |
| 8 | Measured value and cost | 🔴 | 🟡 | Cost is measured: $0 real, $0.00076 per question and $0.0022 per agent run paid-equivalent. Value: *[Onur: only as strong as Part B; with few real uses this may stay 🔴 for value]* |
| 9 | Adoption | 🟡 | *[Onur]* | *[Onur: after the test with Anthony and Part B: did you or he actually use the chatbot/agent, or only the views?]* |
| 10 | Governance and accountability | 🟢 | 🟢 | Health/private-life questions now stopped in code for the agent (`aada837`) and the chatbot (this milestone); permissions matrix above. Open: one shared site password; I change `APP_PASSWORD` after my tester's session. |

**The factor I'm most worried about for my defense and Business Case:** *[Onur: your choice and one or two
sentences why. Candidates from the evidence: 8 (value rests on very few real uses) or 5 (61 % accuracy).]*

## 11. Revised value hypothesis (Part E)

*Draft written with AI help from the evidence above; my own judgement to be added where marked. The first-time
test (Part C) has not happened yet, so it is not part of this evidence.*

**Original hypothesis (section 3):** with the system, a decision takes **under 4 minutes** instead of ~10, and my
confidence rises from **2.4 to 3.5 or higher**.

**What the evidence says:**
- **Time and confidence:** the target looks **realistic, maybe too modest**: my two real uses took 0.5 and 2.5 min at
  confidence 4. But two uses on one day can't confirm it.
- **Where the value comes from:** **the plain data views**, not the chatbot or the agent. Both real uses were data
  views only. The chatbot answers 61 % of my golden questions correctly (8.5 / 14) and takes ~13 s per answer; the
  agent takes a median 80 s per run and passed 7 of 8 tasks, and still can't see injuries or lineups. For "is my
  player in form and how strong is the opponent?" a filtered table is faster and more reliable than either.
- **Cost:** not a problem: $0 real cost, $0.00076 per question and $0.0022 per agent run paid-equivalent.
- **The real limit is data, not AI:** every logged decision ended with "wished I knew: injuries", which neither the
  views nor the AI can answer from OpenLigaDB.

**Revised hypothesis (draft):** *The data views cut the time for one lineup or transfer decision to under 4 minutes
and raise my confidence to 3.5 or higher; the chatbot and agent add little on top until they are measured on real
decisions. I will test this with at least 10 timed, logged decisions before the Business Case, and record for each
whether I used the views, the chatbot or the agent.*

*[Onur: do you agree that the value comes from the views? Is the target realistic, too modest or wrong in your
view? Add what your tester shows once Part C is done.]*
