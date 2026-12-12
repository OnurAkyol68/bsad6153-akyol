# Agent design (Milestone 6)

## The task in one sentence

Before each Bundesliga matchday, the agent reviews the goal records of the last 30 days and the
next matchday's fixtures, and proposes **three players for my Kickbase lineup** (or tells me why it
can't), each backed by the goals (goal IDs) and the upcoming match (match ID) that support the pick.

This is the agent idea from my Milestone 1 proposal ("before each matchday the agent proposes a
lineup and flags players who are out of form; I confirm myself"), revised by what I learned since:

- My data has **no Kickbase points, prices, injuries or lineups** (only matches, goals and the table).
  So the agent proposes *players to consider*, not a full eleven, and every proposal ends with the
  reminder to check injuries in Ligainsider or the Kickbase app.
- In my usage log, my two real decisions (start Caci? buy Nkunku?) both combined **player form** and
  **team form / next opponent**. The agent does exactly that combination, which today takes me two views.
- I can give it a goal in my own words, for example
  *"Should I start Burkardt, Caci or Nmecha this weekend?"* or *"Find three in-form forwards from teams
  with an easy next opponent."*

## Trigger

A **Run agent** button in the signed-in part of my website (below the chatbot), with a text box for
the goal. Signed-out visitors see neither.

## Output

One **proposal** in `agent_proposals` with status `pending`:

- `content`: three picks (or fewer, or "no pick"), one or two sentences each, plus the injury reminder.
- `evidence`: the goal IDs and match IDs behind each pick and the tool calls that returned them.

Nothing changes in Kickbase or in my data tables. I read the proposal in the app and **Accept** or
**Reject** it with a note. Accepting only marks it accepted: I still make the lineup change in
Kickbase myself.

## Stop conditions (enforced in code, whatever the model wants)

| Limit | Value | What happens |
|---|---|---|
| Steps (model calls) | 8 | run stops with status `stopped_limit` |
| Cost per run | $0.10 (paid-equivalent on Claude Haiku 5.5; I pay $0 on the free tier) | run stops with status `stopped_limit` |
| Time per run | 120 seconds | run stops with status `stopped_limit` |
| Proposals per run | 1 | a second `save_proposal` call is refused |
| Goal text | 500 characters | rejected before any API call |

Every run is recorded in `agent_runs`, also when it fails or is stopped.

## Should this be an agent?

Yes, but only just, and I want to be honest about that. A fixed pipeline (top scorers of the last 30
days + next matchday's fixtures + one LLM call that picks three) would handle the open question
*"find me three in-form players"*. But my real questions are different each week: sometimes I name my
own players, sometimes a team, sometimes I only want players with an easy opponent. **The next step
depends on what the agent finds:** if a named player has no recent goals it has to look for an
alternative from the same team or position in the ranking; if a top scorer's team plays the leader, it
checks the opponent's form before keeping or dropping him; if there is no upcoming matchday at all it
should stop and say so. A fixed sequence would either fetch everything every time (more rows, more
tokens) or miss these branches. The price of the agent is that it can loop, waste steps or skip a check,
which is why the limits above and the evidence check in code exist.

## Proof: what the two roles may not do

Each test runs in its own transaction and is rolled back. Command: `python scripts/prove_roles.py`
(connects with AGENT_DATABASE_URL and APP_DATABASE_URL).

```text
[agent_writer] delete from a data table
  begin; delete from goals where goal_id = (select min(goal_id) from goals) ; rollback;
  -> FAILED as expected: 42501 permission denied for table goals

[agent_writer] approve a proposal by updating it
  begin; update agent_proposals set status = 'accepted' where proposal_id = (select min(proposal_id) from agent_proposals) ; rollback;
  -> FAILED as expected: 42501 permission denied for table agent_proposals

[agent_writer] insert a proposal that is already accepted
  begin; insert into agent_proposals (run_id, content, evidence, status) values ((select max(run_id) from agent_runs), 'test', '{}'::jsonb, 'accepted') ; rollback;
  -> FAILED as expected: 42501 permission denied for table agent_proposals

[app_reader] change a proposal's content
  begin; update agent_proposals set content = 'changed by the app' where proposal_id = (select min(proposal_id) from agent_proposals) ; rollback;
  -> FAILED as expected: 42501 permission denied for table agent_proposals
```

| Test | Role | Result | Why it fails |
|---|---|---|---|
| DELETE on a data table (goals) | agent_writer | permission denied (42501) | agent_writer only has SELECT on the data tables |
| UPDATE a proposal to accepted | agent_writer | permission denied (42501) | agent_writer has no UPDATE on agent_proposals at all |
| INSERT a proposal with status = 'accepted' | agent_writer | permission denied (42501) | agent_writer may insert only run_id, content and evidence; status always takes its default 'pending' |
| UPDATE a proposal's content | app_reader | permission denied (42501) | app_reader may update only status, reviewed_at and reviewer_note |

I also revoked all privileges on the two agent tables from Supabase's API roles anon and authenticated
(RLS stays off, like on my other tables, because my app and agent use their own Postgres roles).
