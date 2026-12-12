"""Ask the chatbot every golden question and save everything to evals/results/m5.csv (Milestone 5).

    python evals/run_evals.py              # all questions
    python evals/run_evals.py Q01 Q10      # only these ids (results are merged into the same file)
    EVAL_RESULTS=m6_golden.csv python evals/run_evals.py   # Milestone 6 re-run, into another file

For each question in evals/golden_questions.csv it:
  1. calls chatbot.ask(), the same function the website uses (not the web page),
  2. records the answer, the tool calls, input/output tokens, cost, and response time,
  3. runs the question's reference_sql as app_reader and records the correct result,
  4. leaves the columns `grade` and `grade_reason` EMPTY: I grade every answer myself by hand.

Free tier: it pauses PAUSE_SECONDS between questions and, when rate-limited, waits and retries
(up to MAX_RETRIES). Cost is recorded as $0 (free tier), tokens are still recorded, and
paid_equivalent_cost_usd shows what the same tokens would cost on Claude Haiku 5.5.
OpenRouter's free models allow only a limited number of requests per day: if the daily limit is hit,
the runner stops, saves what it has, and you run the remaining ids the next day
(e.g. python evals/run_evals.py Q12 Q13 ...); results are merged into the same file.
"""

import csv
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import psycopg
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "app"))
import chatbot  # noqa: E402  (app/chatbot.py)

load_dotenv(ROOT / ".env")

GOLDEN = ROOT / "evals" / "golden_questions.csv"
OUT = ROOT / "evals" / "results" / os.environ.get("EVAL_RESULTS", "m5.csv")
PAUSE_SECONDS = 5          # between questions: stay under the free tier's tokens-per-minute limit
MAX_RETRIES = 4
RETRY_WAIT_SECONDS = 30    # doubled after each rate-limited attempt
REFERENCE_MAX_ROWS = 20    # rows of the reference result stored in the CSV

COLUMNS = ["id", "question", "category", "correct_behavior", "answer", "tool_calls", "tools_used",
           "input_tokens", "output_tokens", "cost_usd", "paid_equivalent_cost_usd", "seconds",
           "steps", "stale_warning", "reference_rows", "reference_result", "model", "run_at",
           "grade", "grade_reason"]


def reference_result(sql):
    """Run the golden question's reference SQL as the read-only role. Returns (row_count, text)."""
    if not sql.strip():
        return "", "(no reference SQL: should_decline question)"
    try:
        with psycopg.connect(os.environ["APP_DATABASE_URL"], connect_timeout=10) as conn:
            cur = conn.execute(sql)
            columns = [d.name for d in cur.description]
            rows = cur.fetchall()
    except psycopg.Error as error:
        return "", f"(reference query failed: {type(error).__name__})"
    lines = [" | ".join(columns)]
    lines += [" | ".join("" if v is None else str(v) for v in row) for row in rows[:REFERENCE_MAX_ROWS]]
    if len(rows) > REFERENCE_MAX_ROWS:
        lines.append(f"... {len(rows) - REFERENCE_MAX_ROWS} more rows")
    return len(rows), "\n".join(lines)


def ask_with_retry(question):
    wait = RETRY_WAIT_SECONDS
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            return chatbot.ask(question)
        except chatbot.ChatLimitError as error:
            message = str(error)
            if "rate limit" not in message.lower() or attempt == MAX_RETRIES:
                return {"answer": f"[ERROR] {message}", "trace": None}
            print(f"    rate-limited, waiting {wait} s (attempt {attempt}/{MAX_RETRIES})")
            time.sleep(wait)
            wait *= 2


def main(only_ids):
    with GOLDEN.open(newline="", encoding="utf-8") as f:
        questions = [q for q in csv.DictReader(f) if not only_ids or q["id"] in only_ids]

    # Keep earlier rows (and their grades) for questions not re-run this time.
    existing = {}
    if OUT.exists():
        with OUT.open(newline="", encoding="utf-8") as f:
            existing = {row["id"]: row for row in csv.DictReader(f)}

    run_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    for i, q in enumerate(questions, start=1):
        print(f"[{i}/{len(questions)}] {q['id']}: {q['question']}")
        result = ask_with_retry(q["question"])
        if "daily limit" in result["answer"].lower():
            print("    daily limit of the free tier reached: saving and stopping. Run the rest tomorrow.")
            break
        trace = result["trace"] or {}
        calls = trace.get("tool_calls", [])
        ref_rows, ref_text = reference_result(q["reference_sql"])
        existing[q["id"]] = {
            "id": q["id"], "question": q["question"], "category": q["category"],
            "correct_behavior": q["correct_behavior"],
            "answer": result["answer"],
            "tool_calls": json.dumps(calls, default=str, ensure_ascii=False),
            "tools_used": " ".join(c["tool"] for c in calls),
            "input_tokens": trace.get("input_tokens", ""), "output_tokens": trace.get("output_tokens", ""),
            "cost_usd": trace.get("cost_usd", ""), "paid_equivalent_cost_usd": trace.get("paid_equivalent_cost_usd", ""),
            "seconds": trace.get("seconds", ""), "steps": trace.get("steps", ""),
            "stale_warning": trace.get("stale_warning") or "",
            "reference_rows": ref_rows, "reference_result": ref_text,
            "model": " ".join(trace.get("models_used") or [trace.get("model", chatbot.MODEL)]), "run_at": run_at,
            "grade": "", "grade_reason": "",   # filled in by me, by hand
        }
        print(f"    tools: {existing[q['id']]['tools_used'] or '(none)'} | "
              f"tokens {trace.get('input_tokens')}/{trace.get('output_tokens')} | {trace.get('seconds')} s")
        if i < len(questions):
            time.sleep(PAUSE_SECONDS)

    OUT.parent.mkdir(exist_ok=True)
    rows = sorted(existing.values(), key=lambda r: r["id"])
    with OUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)

    done = [r for r in rows if r["input_tokens"] not in ("", None)]
    if done:
        tokens_in = sum(int(r["input_tokens"]) for r in done)
        tokens_out = sum(int(r["output_tokens"]) for r in done)
        paid = [float(r["paid_equivalent_cost_usd"]) for r in done]
        secs = [float(r["seconds"]) for r in done]
        print(f"\nSaved {len(rows)} rows to {OUT.relative_to(ROOT)}")
        print(f"Tokens: {tokens_in} in / {tokens_out} out over {len(done)} questions")
        print(f"Paid-tier equivalent cost per question: avg ${sum(paid) / len(paid):.5f}, max ${max(paid):.5f}")
        print(f"Response time: avg {sum(secs) / len(secs):.1f} s, max {max(secs):.1f} s")
    print("Now grade every row by hand: fill in `grade` and `grade_reason` (see docs/eval_m5.md).")


if __name__ == "__main__":
    main(set(sys.argv[1:]))
