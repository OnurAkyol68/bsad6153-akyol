# Reading the agent's traces (Milestone 6, Part D)

All runs are rows in `agent_runs` (the full trace is the `steps` column); the export is in
[`docs/evidence/agent_runs.json`](evidence/agent_runs.json).

| Run | Goal | Status | Model calls | Tokens in/out | Paid-equivalent cost | Time |
|---|---|---|---|---|---|---|
| 1 | Propose three in-form players for my lineup on the next matchday. | declined (really: cut off) | 3 | 11,012 / 1,133 | $0.0017 | 37 s |
| 2 | same | proposed (proposal 1) | 4 | 16,488 / 1,858 | $0.0026 | 71 s |
| 3 | Should I start Burkardt, Caci or Nmecha this weekend? (website) | proposed (proposal 2) | 4 | 19,285 / 1,768 | $0.0028 | 102 s |
| 4 | Should I start Neuer this weekend? | proposed (proposal 3) | 5 | 20,700 / 1,902 | $0.0030 | 91 s |
| 5 | Burkardt, Caci, Nmecha (after change 2) | proposed (proposal 4) | 4 | 15,697 / 1,698 | $0.0024 | 72 s |
| 6 | Neuer (after change 2) | declined, nothing saved | 3 | 10,235 / 1,082 | $0.0016 | 66 s |

## The trace I annotated: run 3, "Should I start Burkardt, Caci or Nmecha this weekend?"

| Step | What the agent decided | Sensible? | My comment |
|---|---|---|---|
| 1. model call 1 | Call `get_matches(next_matchday_only=true, status='upcoming')` first | Yes | Exactly what the prompt asks: know the opponents before judging players. |
| 2. tool | 9 matches of matchday 13 (match_id 83264–83272), with both teams' table positions | Yes | One call gives all opponents and positions, so no extra `get_team_ranking` call is needed. |
| 3. model call 2 | Call `get_player_goals(['Burkardt', 'Caci', 'Nmecha'])` | Right tool, **missing filter** | The tool had no date filter, so it returned all goals of both seasons (31 rows) for a question about current form. |
| 4. tool | 31 goals with season, matchday and minute | Correct result | The data is right; the problem is what the model does with it next. |
| 5. model call 3 | Call `save_proposal`: Nmecha **4 goals in the last 30 days**, Burkardt **3**, Caci 1; "Frankfurt's striker", "Dortmund's midfielder", "full-back" | **No: misread** | The model counted the goals of the last 30 days itself from the long list and got it wrong: the reference SQL (and run 2's `get_top_scorers(last_days=30)`) says Nmecha **2**, Burkardt **1**. It also added positions, which are not in my data (answered beyond the data). |
| 6. evidence check | passed | Check worked as designed, but is too weak | Every cited goal_id exists and was returned in this run, so the code accepted it. The check proves the IDs are real, not that the numbers in the text are right. |
| 7. model call 4 | One-sentence summary, stop | Yes | |

**Wasted steps:** none in run 3. (Run 4 had one: it called `get_top_scorers` although I only asked about Neuer.)
**Wrong tool:** no, but the right tool lacked a parameter. **Misread result:** yes, step 5.

## The change I made because of this trace

**Change:** `get_player_goals` got a `last_days` parameter, and the prompt now says that every "goals in the
last 30 days" number must come from a tool called with `last_days=30`, never from the model counting
(commit `f34a997`). A second commit (`e1c7eb5`) forbids positions and stadiums in the prompt and tells the agent
to decline without saving when no player can be recommended (that fixed run 4).

**Before (run 3):**
```
get_matches(next_matchday_only=true, status='upcoming')        -> 9 rows
get_player_goals(['Burkardt','Caci','Nmecha'])                  -> 31 rows (all seasons)
save_proposal: Nmecha 4 goals, Burkardt 3 goals, Caci 1        -> WRONG (truth: 2, 1, 1)
```

**After (run 5):**
```
get_matches(next_matchday_only=true, status='upcoming')        -> 9 rows
get_player_goals(['Burkardt','Caci','Nmecha'], last_days=30)    -> 4 rows
save_proposal: Nmecha 2 goals, Burkardt 1 goal, Caci 1          -> numbers correct
```

The trace of run 5 showed the next problem: it called Burkardt a **Mainz** player (in my data he scores for
Frankfurt), because `get_player_goals` returned no team and the model filled it in from its own knowledge. So the
tool now returns each player's team (commit `dcfd592`).

## What I learned from reading traces

- The first trace (run 1) looked like a polite "decline", but the trace showed the model had used all 900 output
  tokens on hidden reasoning and was cut off. Without the trace I would have believed the agent declined on purpose.
  I raised the limit (commit `20ddb06`) and now record a cut-off as `failed`, not `declined`.
- The evidence check catches made-up **IDs**, but not made-up **words** around real IDs. Most of my failures were
  "answered beyond the data" (positions, stadium, team, a player name), so I moved that rule from the prompt into
  code (Part E, commit `49e14a1`).
- The most embarrassing mistake was in run 9: the agent invented a player who doesn't exist in my data
  ('Sven Michel', with the goal ID of S. Marino). That is why I check names in code now.
