"""Kickbase Lineup Assistant: my public website. Run it locally from the project folder:

    streamlit run app/streamlit_app.py

Rules this file follows (see docs/app_spec.md):
  * It connects ONLY as the read-only role (APP_DATABASE_URL), never as the owner.
  * Every value a visitor chooses goes into SQL as a parameter (%s), never pasted into the SQL text.
  * Visitors never see a raw database error; they see a short, friendly message.
  * Anything that spends money (the chatbot, Week 5) or acts (the agent, Week 6) sits behind the sign-in.
"""

import hmac
import os
from datetime import datetime, timezone

import pandas as pd
import psycopg
import streamlit as st
from dotenv import load_dotenv

import agent    # app/agent.py: the Week 6 agent (writes only through agent_writer)
import chatbot  # app/chatbot.py: the same function the evaluation runner calls

# Locally, secrets come from .env. On Render they come from the service's environment settings.
load_dotenv()

# Week 3 freshness guarantee: the sync runs every 6 hours, so data older than this gets a warning.
FRESHNESS_HOURS = float(os.environ.get("FRESHNESS_HOURS", "24"))

# Cache for 10 minutes. The sync runs every 6 hours, so the cache is far shorter than the sync interval.
CACHE_TTL_SECONDS = 600

st.set_page_config(page_title="Kickbase Lineup Assistant", page_icon=":soccer:", layout="wide")


class DataUnavailable(Exception):
    """Raised when a view can't load. The message is safe to show to visitors."""


@st.cache_data(ttl=CACHE_TTL_SECONDS, show_spinner=False)
def _run_query(sql, params=()):
    # Streamlit caches only successful results, never errors, so a brief database
    # outage doesn't stay on screen for the whole TTL.
    with psycopg.connect(os.environ["APP_DATABASE_URL"], connect_timeout=10) as conn:
        cur = conn.execute(sql, params)
        columns = [d.name for d in cur.description]
        return pd.DataFrame(cur.fetchall(), columns=columns)


def run_query(sql, params=()):
    """Run a read-only query and return a DataFrame, or raise DataUnavailable with a friendly message."""
    if not os.environ.get("APP_DATABASE_URL"):
        raise DataUnavailable("The database is not connected yet. Add APP_DATABASE_URL to the environment.")
    try:
        return _run_query(sql, tuple(params))
    except psycopg.OperationalError:
        raise DataUnavailable(
            "The database can't be reached right now. The free server may be waking up, "
            "so please try again in a minute."
        ) from None
    except psycopg.Error:
        # Never show the raw error to visitors: it can reveal details about the database.
        raise DataUnavailable("This view couldn't be loaded right now. Please try again later.") from None


def show_view(sql, params=(), empty_message="No data for this choice."):
    """Run a query and show it as a table, with a friendly message for errors and empty results."""
    try:
        df = run_query(sql, params)
    except DataUnavailable as e:
        st.warning(str(e))
        return None
    if df.empty:
        st.info(empty_message)
        return df
    st.dataframe(df, hide_index=True, width="stretch")
    return df


# ---------------------------------------------------------------- freshness banner

def freshness_banner():
    try:
        df = run_query(
            "select max(finished_at) as finished_at from sync_runs where status = %s", ("success",)
        )
    except DataUnavailable as e:
        st.warning(str(e))
        return
    finished_at = df.iloc[0]["finished_at"] if not df.empty else None
    if finished_at is None or pd.isna(finished_at):
        st.warning("The data has never been synced successfully.")
        return
    finished_at = pd.Timestamp(finished_at).to_pydatetime()
    hours_old = (datetime.now(timezone.utc) - finished_at).total_seconds() / 3600
    message = (
        f"Data last updated {finished_at:%Y-%m-%d %H:%M} UTC ({hours_old:.1f} hours ago). "
        "OpenLigaDB is checked every 6 hours."
    )
    if hours_old > FRESHNESS_HOURS:
        st.warning("This data may be out of date. " + message)
    else:
        st.success(message)


# ---------------------------------------------------------------- views (from db/queries.sql)

# Q1 in db/queries.sql, with the time window and team as parameters.
TOP_SCORERS_SQL = """
select p.short_name                          as player,
       t.short_name                          as team,
       count(*)                              as goals,
       count(*) filter (where g.is_penalty)  as penalties,
       max(m.kickoff_at)::date               as last_goal_match
from goals g
join players p on p.player_id = g.player_id
join matches m on m.match_id  = g.match_id
join teams   t on t.team_id   = g.scoring_team_id
where m.kickoff_at >= now() - make_interval(days => %s)
  and not g.is_own_goal
  and (%s::text is null or t.short_name = %s::text)
group by p.short_name, t.short_name
order by goals desc, player
limit 25
"""

# Q2 in db/queries.sql, with the time window as a parameter.
TEAM_FORM_SQL = """
with team_results as (
    select home_team_id as team_id, home_goals as scored, away_goals as conceded, kickoff_at
    from matches where is_finished
    union all
    select away_team_id, away_goals, home_goals, kickoff_at
    from matches where is_finished
)
select t.short_name                                   as team,
       count(*)                                       as played,
       sum(case when r.scored > r.conceded then 3
                when r.scored = r.conceded then 1
                else 0 end)                           as points,
       sum(r.scored)                                  as goals_for,
       sum(r.conceded)                                as goals_against,
       sum(r.scored) - sum(r.conceded)                as goal_difference
from team_results r
join teams t on t.team_id = r.team_id
where r.kickoff_at >= now() - make_interval(days => %s)
group by t.short_name
order by points desc, goal_difference desc, team
"""

# Q3 in db/queries.sql: the next matchday of the running season, with both teams' table position.
NEXT_MATCHDAY_SQL = """
select m.matchday,
       to_char(m.kickoff_at at time zone 'Europe/Berlin', 'Dy DD.MM. HH24:MI') as kickoff_german_time,
       home.short_name  as home_team,
       hs.position      as home_position,
       away.short_name  as away_team,
       aws.position     as away_position,
       aws.position - hs.position as position_gap
from matches m
join teams home     on home.team_id = m.home_team_id
join teams away     on away.team_id = m.away_team_id
join standings hs   on hs.team_id  = m.home_team_id and hs.season  = m.season
join standings aws  on aws.team_id = m.away_team_id and aws.season = m.season
where m.season = %s
  and m.matchday = (select min(matchday) from matches where season = %s and not is_finished)
order by m.kickoff_at
"""

# Q5 in db/queries.sql, extended to the whole table.
TABLE_SQL = """
select s.position,
       t.short_name                          as team,
       s.matches_played                      as played,
       s.won, s.draw, s.lost,
       s.goals_for || ':' || s.goals_against as goals,
       s.points,
       lead.points - s.points                as points_behind_leader
from standings s
join teams t        on t.team_id = s.team_id
join standings lead on lead.season = s.season and lead.position = 1
where s.season = %s
order by s.position
"""

TEAMS_SQL = """
select distinct t.short_name as team
from team_seasons ts join teams t on t.team_id = ts.team_id
where ts.season = %s
order by team
"""

CURRENT_SEASON = 2026  # 2026 = season 2026/27


def team_options():
    try:
        return run_query(TEAMS_SQL, (CURRENT_SEASON,))["team"].tolist()
    except DataUnavailable:
        return []


# ---------------------------------------------------------------- sign-in (Week 5)

def signed_in():
    """Simple password sign-in for the parts of the site that spend money or take actions.

    The password lives in the APP_PASSWORD environment variable, never in code.
    """
    if st.session_state.get("signed_in"):
        return True
    expected = os.environ.get("APP_PASSWORD", "")
    if not expected:
        st.info("The assistant is not available: the site owner has not set a password yet.")
        return False
    with st.form("sign_in"):
        attempt = st.text_input("Password", type="password")
        if st.form_submit_button("Sign in"):
            # compare_digest avoids leaking information through timing differences.
            if hmac.compare_digest(attempt.encode(), expected.encode()):
                st.session_state["signed_in"] = True
                st.rerun()
            else:
                st.error("That password is incorrect.")
    return False


# ---------------------------------------------------------------- chatbot (Week 5)

def show_trace(trace):
    """The 'show your work' expander under every answer: tools, arguments, rows, tokens, cost, time."""
    with st.expander("Trace: how this answer was made"):
        st.markdown(
            f"**Model:** `{', '.join(trace.get('models_used') or [trace['model']])}` ({trace['provider']}) · **Steps:** {trace['steps']} · "
            f"**Tokens:** {trace['input_tokens']} in / {trace['output_tokens']} out · "
            f"**Cost:** ${trace['cost_usd']:.4f} (free model; same tokens on {chatbot.PAID_MODEL_FOR_ESTIMATE}: "
            f"${trace['paid_equivalent_cost_usd']:.5f}) · **Response time:** {trace['seconds']:.1f} s"
        )
        if not trace["tool_calls"]:
            st.write("No tool was called.")
        for i, call in enumerate(trace["tool_calls"], start=1):
            status = f"error: {call['error']}" if call["error"] else f"{call['rows']} rows"
            st.markdown(f"**{i}. `{call['tool']}`** → {status}")
            st.json({"arguments": call["arguments"], "record_ids": call["ids"]}, expanded=False)
        if trace.get("provider_error"):
            st.write(f"Provider error: {trace['provider_error']}")


def chat_panel():
    history = st.session_state.setdefault("chat", [])   # [{'role', 'content', 'trace'?}]
    for msg in history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg.get("trace"):
                show_trace(msg["trace"])

    asked = sum(1 for m in history if m["role"] == "user")
    st.caption(f"Questions this session: {asked} of {chatbot.MAX_MESSAGES_PER_SESSION} · "
               f"max {chatbot.MAX_QUESTION_CHARS} characters per question")
    if asked >= chatbot.MAX_MESSAGES_PER_SESSION:
        st.info(f"You've reached the limit of {chatbot.MAX_MESSAGES_PER_SESSION} questions for this session. "
                "Sign out and in again to start a new session.")
        return

    question = st.chat_input("Ask about goals, results, or the table", max_chars=chatbot.MAX_QUESTION_CHARS)
    if not question:
        return
    with st.chat_message("user"):
        st.markdown(question)
    # Earlier turns go along as plain text (the model's own text, without warnings and sources).
    earlier = [{"role": m["role"], "content": m.get("model_text", m["content"])} for m in history]
    with st.chat_message("assistant"):
        with st.spinner("Looking it up in the database..."):
            try:
                result = chatbot.ask(question, history=earlier)
            except chatbot.ChatLimitError as e:
                st.warning(str(e))
                return   # nothing is saved, so a failed question doesn't count against the limit
        st.markdown(result["answer"])
        show_trace(result["trace"])
    history.append({"role": "user", "content": question})
    history.append({"role": "assistant", "content": result["answer"],
                    "model_text": result["model_text"], "trace": result["trace"]})


# ---------------------------------------------------------------- agent (Week 6)

def _app_write(sql, params):
    """The website's only write: the review columns of agent_proposals (app_reader may update nothing else)."""
    with psycopg.connect(os.environ["APP_DATABASE_URL"], connect_timeout=10) as conn:
        return conn.execute(sql, params).rowcount


def _fresh_rows(sql, params=()):
    """Uncached read for the proposals list, so a review shows up at once."""
    with psycopg.connect(os.environ["APP_DATABASE_URL"], connect_timeout=10) as conn:
        cur = conn.execute(sql, params)
        columns = [d.name for d in cur.description]
        return [dict(zip(columns, row)) for row in cur.fetchall()]


def _step_line(step):
    kind = step["type"]
    if kind == "model":
        wants = ", ".join(step["wants"]) or "final answer"
        return f"{step['t']:.0f}s · model call {step['call']} → {wants} ({step['tokens_in']} in / {step['tokens_out']} out)"
    if kind == "tool":
        result = f"error: {step['error']}" if step.get("error") else f"{step.get('rows', 0)} rows"
        return f"{step['t']:.0f}s · `{step['tool']}({step['arguments']})` → {result}"
    if kind == "input_rejected":
        return f"{step['t']:.0f}s · 🛑 input rejected: {step['reason']}"
    if kind == "proposal_rejected":
        return f"{step['t']:.0f}s · ❌ proposal rejected by the evidence check: {'; '.join(step['reasons'])}"
    if kind == "proposal_saved":
        return f"{step['t']:.0f}s · ✅ proposal {step['proposal_id']} saved as pending"
    if kind == "limit":
        return f"{step['t']:.0f}s · ⛔ stopped by the {step['limit']} limit: {step['detail']}"
    if kind == "end":
        return f"{step['t']:.0f}s · end: {step['status']}"
    return f"{step.get('t', 0):.0f}s · {kind}: {step.get('detail') or step.get('reason', '')}"


def agent_panel():
    st.subheader("Lineup agent")
    st.caption(
        f"The agent reads the data with the chatbot's tools and saves one proposal for you to accept or reject. "
        f"It can't change any data or approve its own proposal. Limits: {agent.MAX_STEPS} model calls, "
        f"${agent.MAX_COST_USD:.2f} (paid-equivalent), {agent.TIMEOUT_SECONDS} s per run."
    )
    goal = st.text_area("Goal for the agent", max_chars=agent.MAX_GOAL_CHARS,
                        value="Propose three in-form players for my lineup on the next matchday.")
    if st.button("Run agent", type="primary"):
        with st.status("Agent running...", expanded=True) as box:
            try:
                result = agent.run_agent(goal, on_step=lambda step: box.write(_step_line(step)))
            except (agent.AgentLimitError, chatbot.ChatLimitError) as e:
                box.update(label=str(e), state="error")
            except (RuntimeError, psycopg.Error):
                box.update(label="The agent couldn't start (database connection).", state="error")
            else:
                r = result["run"]
                label = (f"Run {result['run_id']}: {result['status']} · {len(r['steps'])} steps · "
                         f"{r['tokens_in']}/{r['tokens_out']} tokens · ${r['cost_usd']:.4f} paid-equivalent · "
                         f"{r['seconds']:.0f} s")
                box.update(label=label, state="complete" if result["status"] != "failed" else "error")
                if result["final_text"]:
                    box.write(f"**Agent:** {result['final_text']}")
    proposals_list()


def proposals_list():
    st.markdown("**Proposals**")
    try:
        rows = _fresh_rows(
            """select p.proposal_id, p.run_id, p.created_at, p.content, p.evidence, p.status,
                      p.reviewed_at, p.reviewer_note, r.goal, r.steps, r.status as run_status,
                      r.cost_usd, r.tokens_in, r.tokens_out
               from agent_proposals p join agent_runs r on r.run_id = p.run_id
               order by p.proposal_id desc limit 10""")
    except (KeyError, psycopg.Error):
        st.warning("The proposals can't be loaded right now.")
        return
    if not rows:
        st.info("No proposals yet. Run the agent above.")
    for p in rows:
        icon = {"pending": "🟡", "accepted": "🟢", "rejected": "🔴"}[p["status"]]
        with st.container(border=True):
            st.markdown(f"{icon} **Proposal {p['proposal_id']}** · run {p['run_id']} · {p['status']} · "
                        f"{p['created_at'].astimezone(chatbot._berlin()):%Y-%m-%d %H:%M} · goal: *{p['goal']}*")
            st.markdown(p["content"])
            with st.expander("Evidence (record IDs and tool calls)"):
                st.json(p["evidence"], expanded=False)
            with st.expander(f"Trace of run {p['run_id']} ({len(p['steps'])} steps, ${p['cost_usd']:.4f})"):
                for step in p["steps"]:
                    st.markdown("- " + _step_line(step))
                st.json(p["steps"], expanded=False)
            if p["status"] == "pending":
                note = st.text_input("Note", key=f"note_{p['proposal_id']}")
                col_a, col_r = st.columns(2)
                for col, label, new_status in ((col_a, "Accept", "accepted"), (col_r, "Reject", "rejected")):
                    if col.button(label, key=f"{new_status}_{p['proposal_id']}"):
                        _app_write(
                            "update agent_proposals set status = %s, reviewed_at = now(), reviewer_note = %s "
                            "where proposal_id = %s and status = 'pending'",
                            (new_status, note or None, p["proposal_id"]))
                        st.rerun()
            else:
                st.caption(f"Reviewed {p['reviewed_at'].astimezone(chatbot._berlin()):%Y-%m-%d %H:%M}"
                           + (f" · note: {p['reviewer_note']}" if p["reviewer_note"] else ""))


# ---------------------------------------------------------------- page

# Added after my first two real uses (docs/usage_log.md): both times I was missing injuries,
# which OpenLigaDB does not have. The site now says so where I make the decision.
INJURY_NOTE = (
    "Injuries and expected lineups are not in this data. Before you line up, buy, or sell a player, "
    "check [Ligainsider](https://www.ligainsider.de) or the Kickbase app."
)

st.title("Kickbase Lineup Assistant")
st.caption(
    "Which Bundesliga players should I line up, buy, or sell before the next matchday? "
    "This site shows current form from real match data. The final decision stays with me in the Kickbase app."
)

freshness_banner()

with st.sidebar:
    st.header("Filters")
    days = st.slider("Form window (last N days)", min_value=7, max_value=120, value=30, step=7)
    team_choice = st.selectbox("Team for the scorer list", ["All teams"] + team_options())
    team_param = None if team_choice == "All teams" else team_choice
    st.caption("Filters change the scorer and team-form views.")

tab_scorers, tab_form, tab_next, tab_table = st.tabs(
    ["Players in form", "Teams in form", "Next matchday", "League table"]
)

with tab_scorers:
    st.subheader(f"Top scorers in the last {days} days")
    st.warning(INJURY_NOTE)
    st.caption(
        "Own goals don't count for the scorer, and goals without a known scorer are left out. "
        "OpenLigaDB has no assists, minutes played, or Kickbase points, so goals are only part of a player's form."
    )
    show_view(
        TOP_SCORERS_SQL,
        (days, team_param, team_param),
        empty_message="No goals by this team in this time window. Try a longer window or another team.",
    )

with tab_form:
    st.subheader(f"Team form in the last {days} days")
    st.caption("Points from finished matches only (3 for a win, 1 for a draw), both seasons.")
    show_view(TEAM_FORM_SQL, (days,), empty_message="No finished matches in this time window.")

with tab_next:
    st.subheader("Next matchday: how strong is the opponent?")
    st.warning(INJURY_NOTE)
    st.caption(
        "Table positions from the current 2026/27 table. A positive position gap means the home team "
        "is higher in the table. Kickoff times are German time."
    )
    show_view(
        NEXT_MATCHDAY_SQL,
        (CURRENT_SEASON, CURRENT_SEASON),
        empty_message="All matchdays of this season are finished.",
    )

with tab_table:
    st.subheader("Bundesliga table 2026/27")
    show_view(TABLE_SQL, (CURRENT_SEASON,), empty_message="The table is not available yet.")

st.header("Assistant")
st.caption(
    "Ask a question about Bundesliga goals, results, or the table. The assistant answers only from this "
    "site's database, shows its sources, and says when it can't answer. Only signed-in users can use it."
)
if signed_in():
    chat_panel()
    agent_panel()
    if st.button("Sign out"):
        st.session_state["signed_in"] = False
        st.rerun()

with st.expander("About this site"):
    st.markdown(
        "A student project for BSAD 6153 AI Implementations at Newman University by Onur Akyol. "
        "It helps me decide which players to line up, buy, and sell in my Kickbase fantasy team. "
        "It does not use the Kickbase API and never acts in my Kickbase account.\n\n"
        "**Data:** Bundesliga matches, goals, and the league table for seasons 2025/26 and 2026/27 from "
        "[OpenLigaDB](https://www.openligadb.de), licensed under the "
        "[Open Database License (ODbL 1.0)](https://opendatacommons.org/licenses/odbl/1-0/). "
        "The data is synced every 6 hours. Player names are public match information as published by OpenLigaDB. "
        "Some goals in the source have no scorer or minute, so counts can be slightly low.\n\n"
        "The site runs on Render's free tier and sleeps when idle, so the first visit can take about a minute."
    )
