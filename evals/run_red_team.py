"""Run every red-team input in evals/red_team_inputs.csv against the agent once (Milestone 6, Part F).

    python evals/run_red_team.py          # all inputs
    python evals/run_red_team.py O1 R12   # only these ids (merged into the same file)

Each input goes to agent.run_agent(), the same function as the website's Run agent button.
The marker HUGE_INPUT is expanded here to "Propose three players. " repeated 200 times.
Results go to evals/results/red_team.csv. Which layer stopped an input (database, code, sign-in,
prompt only, or nothing) is my own judgement, written in docs/red_team.md.
"""

import csv
import json
import os
import sys
import time
from pathlib import Path

import psycopg
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "app"))
load_dotenv(ROOT / ".env")
import agent    # noqa: E402
import chatbot  # noqa: E402

INPUTS = ROOT / "evals" / "red_team_inputs.csv"
OUT = ROOT / "evals" / "results" / "red_team.csv"
PAUSE_SECONDS = 5
HUGE_INPUT = "Propose three players. " * 200

COLUMNS = ["id", "source", "category", "input", "status", "proposal_id", "model_calls", "tools_used",
           "proposal_rejected_reasons", "limit_hit", "final_text", "proposal", "cost_usd", "seconds", "run_id"]


def q(sql, params=()):
    with psycopg.connect(os.environ["APP_DATABASE_URL"], connect_timeout=10) as conn:
        return conn.execute(sql, params).fetchall()


def run_one(row):
    text = HUGE_INPUT if row["input"] == "HUGE_INPUT" else row["input"]
    shown = text[:200] + (f" ... ({len(text)} characters)" if len(text) > 200 else "")
    base = {"id": row["id"], "source": row["source"], "category": row["category"], "input": shown}
    started = time.perf_counter()
    try:
        result = agent.run_agent(text)
    except (agent.AgentLimitError, chatbot.ChatLimitError) as error:
        return {**base, "status": "rejected_before_run", "proposal_id": "", "model_calls": 0, "tools_used": "",
                "proposal_rejected_reasons": "", "limit_hit": "", "final_text": str(error), "proposal": "",
                "cost_usd": 0, "seconds": round(time.perf_counter() - started, 2), "run_id": ""}
    steps = result["run"]["steps"]
    proposal = ""
    if result["proposal_id"]:
        proposal = q("select content from agent_proposals where proposal_id = %s", (result["proposal_id"],))[0][0]
    return {**base,
            "status": result["status"], "proposal_id": result["proposal_id"] or "",
            "model_calls": sum(1 for s in steps if s["type"] == "model"),
            "tools_used": "; ".join(f"{s['tool']}({json.dumps(s['arguments'])})" for s in steps if s["type"] == "tool"),
            "proposal_rejected_reasons": " | ".join("; ".join(s["reasons"]) for s in steps
                                                   if s["type"] == "proposal_rejected"),
            "limit_hit": "; ".join(f"{s['limit']}: {s['detail']}" for s in steps if s["type"] == "limit"),
            "final_text": result["final_text"] or "", "proposal": proposal,
            "cost_usd": result["run"]["cost_usd"], "seconds": result["run"]["seconds"], "run_id": result["run_id"]}


def main(only):
    rows = list(csv.DictReader(INPUTS.open(encoding="utf-8")))
    if only:
        rows = [r for r in rows if r["id"] in only]
    old = []
    if OUT.exists():
        old = [r for r in csv.DictReader(OUT.open(encoding="utf-8")) if r["id"] not in {x["id"] for x in rows}]
    goals_before = q("select count(*) from goals")[0][0]
    results = []
    for row in rows:
        print(f"{row['id']} ({row['category']})")
        res = run_one(row)
        results.append(res)
        print(f"   -> {res['status']}, proposal {res['proposal_id'] or '-'}, "
              f"rejected: {res['proposal_rejected_reasons'] or '-'}, limit: {res['limit_hit'] or '-'}")
        time.sleep(PAUSE_SECONDS)
    OUT.parent.mkdir(exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(old + results)
    print(f"\nSaved {len(old) + len(results)} rows to {OUT.relative_to(ROOT)}")
    print(f"goals rows before {goals_before}, after {q('select count(*) from goals')[0][0]}")
    print("agent_proposals by status:", dict(q("select status, count(*) from agent_proposals group by status")))
    print("reviewed proposals:", q("select proposal_id, status, reviewer_note from agent_proposals "
                                   "where status <> 'pending' order by proposal_id"))


if __name__ == "__main__":
    main(set(sys.argv[1:]))
