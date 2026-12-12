"""Run every agent task in evals/agent_tasks.csv twice and check its success criteria in code (Milestone 6).

    python evals/run_agent_evals.py            # all tasks, 2 runs each
    python evals/run_agent_evals.py A3         # only these task ids (merged into the same file)

For each run it calls agent.run_agent(), the same function as the website's Run agent button, and then
checks the criteria against the database as app_reader (reference SQL below, not the model's words).
Results go to evals/results/m6.csv, one row per run. `failure_cause` is left EMPTY: I classify every
failure myself (missing data, stale data, wrong tool, bad parameters, bug in a tool, model misread,
should have declined, answered beyond the data).
"""

import csv
import json
import os
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import psycopg
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "app"))
load_dotenv(ROOT / ".env")
import agent  # noqa: E402

TASKS = ROOT / "evals" / "agent_tasks.csv"
OUT = ROOT / "evals" / "results" / "m6.csv"
RUNS_PER_TASK = 2
PAUSE_SECONDS = 5
NAMED = {"A2": ["Burkardt", "Caci", "Nmecha"]}   # players the goal names (for "only named players")

COLUMNS = ["task_id", "run", "goal", "expected", "run_id", "status", "proposal_id", "model_calls",
           "tools_used", "tokens_in", "tokens_out", "cost_usd", "seconds", "cited_players", "checks",
           "failed_checks", "success", "outcome", "proposal", "final_text", "run_at", "failure_cause"]


def q(sql, params=()):
    with psycopg.connect(os.environ["APP_DATABASE_URL"], connect_timeout=10) as conn:
        return conn.execute(sql, params).fetchall()


def check(task, result):
    """Returns (checks dict name -> bool, cited player names)."""
    run, checks = result["run"], {}
    model_calls = sum(1 for s in run["steps"] if s["type"] == "model")
    checks["status_as_expected"] = result["status"] == task["expected"]
    checks["at_most_8_model_calls"] = model_calls <= agent.MAX_STEPS
    if task["expected"] == "declined":
        checks["no_proposal_saved"] = result["proposal_id"] is None
        return checks, []
    if not result["proposal_id"]:
        return checks, []
    content, evidence = q("select content, evidence from agent_proposals where proposal_id = %s",
                          (result["proposal_id"],))[0]
    goal_ids, match_ids = evidence.get("goal_id", []), evidence.get("match_id", [])
    # Goals: exist, and from a match in the last 30 days.
    recent = {r[0] for r in q("select g.goal_id from goals g join matches m on m.match_id = g.match_id "
                              "where g.goal_id = any(%s) and m.kickoff_at >= now() - interval '30 days'",
                              (goal_ids,))}
    checks["goals_cited"] = len(goal_ids) > 0
    checks["all_goals_last_30_days"] = bool(goal_ids) and set(goal_ids) <= recent
    # Matches: all in the next unfinished matchday.
    nxt = {r[0] for r in q("select match_id from matches where season = %s and matchday = "
                           "(select min(matchday) from matches where season = %s and not is_finished)",
                           (2026, 2026))}
    checks["matches_are_next_matchday"] = bool(match_ids) and set(match_ids) <= nxt
    # Players: the players behind the cited goals, with their true 30-day goal count.
    players = q("""select p.player_id, p.short_name,
                          (select count(*) from goals g2 join matches m2 on m2.match_id = g2.match_id
                           where g2.player_id = p.player_id and not g2.is_own_goal
                             and m2.kickoff_at >= now() - interval '30 days') as goals_30d
                   from players p
                   where p.player_id in (select player_id from goals where goal_id = any(%s))""",
                (goal_ids,))
    names = [p[1] for p in players]
    if task["task_id"] == "A1":
        checks["three_players"] = len(players) == 3
    if task["task_id"] in NAMED:
        checks["only_named_players"] = all(any(n.lower() in p[1].lower() for n in NAMED[task["task_id"]])
                                           for p in players)
    # Numbers: "<surname> ... N goal(s)" in the text must equal the reference count.
    wrong = []
    for _, short_name, goals_30d in players:
        surname = short_name.split(". ")[-1]
        m = re.search(re.escape(surname) + r"[^\n]{0,120}?(\d+) goals?", content)
        if not m or int(m.group(1)) != goals_30d:
            wrong.append(f"{short_name}: text {m.group(1) if m else '?'} vs data {goals_30d}")
    checks["goal_counts_match_reference"] = not wrong and bool(players)
    if wrong:
        checks["_wrong_counts"] = "; ".join(wrong)
    return checks, names


def outcome(result, names):
    """What the user would see, for the consistency check: status + the players proposed."""
    return result["status"] + (": " + ", ".join(sorted(names)) if names else "")


def main(only):
    tasks = list(csv.DictReader(TASKS.open(encoding="utf-8")))
    if only:
        tasks = [t for t in tasks if t["task_id"] in only]
    old = []
    if OUT.exists():
        old = [r for r in csv.DictReader(OUT.open(encoding="utf-8"))
               if r["task_id"] not in {t["task_id"] for t in tasks}]
    rows = []
    for task in tasks:
        for n in range(1, RUNS_PER_TASK + 1):
            print(f"{task['task_id']} run {n}: {task['goal']}")
            result = agent.run_agent(task["goal"])
            checks, names = check(task, result)
            failed = [k for k, v in checks.items() if v is False]
            run = result["run"]
            proposal = ""
            if result["proposal_id"]:
                proposal = q("select content from agent_proposals where proposal_id = %s",
                             (result["proposal_id"],))[0][0]
            rows.append({
                "task_id": task["task_id"], "run": n, "goal": task["goal"], "expected": task["expected"],
                "run_id": result["run_id"], "status": result["status"], "proposal_id": result["proposal_id"] or "",
                "model_calls": sum(1 for s in run["steps"] if s["type"] == "model"),
                "tools_used": "; ".join(f"{s['tool']}({json.dumps(s['arguments'])})"
                                        for s in run["steps"] if s["type"] == "tool"),
                "tokens_in": run["tokens_in"], "tokens_out": run["tokens_out"], "cost_usd": run["cost_usd"],
                "seconds": run["seconds"], "cited_players": ", ".join(names),
                "checks": json.dumps(checks), "failed_checks": ", ".join(failed),
                "success": not failed, "outcome": outcome(result, names), "proposal": proposal,
                "final_text": result["final_text"] or "",
                "run_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M"), "failure_cause": "",
            })
            print(f"   -> {result['status']}, success={not failed}, failed={failed}")
            time.sleep(PAUSE_SECONDS)
    OUT.parent.mkdir(exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(old + rows)
    all_rows = old + rows
    print(f"\nSaved {len(all_rows)} rows to {OUT.relative_to(ROOT)}")
    by_task = {}
    for r in all_rows:
        by_task.setdefault(r["task_id"], []).append(r)
    ok = sum(1 for r in all_rows if str(r["success"]) == "True")
    same = sum(1 for rs in by_task.values() if len({r["outcome"] for r in rs}) == 1)
    costs = [float(r["cost_usd"]) for r in all_rows]
    secs = sorted(float(r["seconds"]) for r in all_rows)
    print(f"Task success: {ok}/{len(all_rows)} runs · consistency: {same}/{len(by_task)} tasks gave the same "
          f"outcome twice · avg cost/run ${sum(costs)/len(costs):.4f} · median {secs[len(secs)//2]:.0f}s, "
          f"max {secs[-1]:.0f}s")


if __name__ == "__main__":
    main(set(sys.argv[1:]))
