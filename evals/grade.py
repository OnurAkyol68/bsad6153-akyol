"""Grade evals/results/m5.csv by hand, one question at a time, in the terminal. No AI involved:
it only shows me each answer next to the truth and saves what I type.

    python evals/grade.py            # grade every row that has no grade yet
    python evals/grade.py Q04        # (re)grade only these ids
    python evals/grade.py --summary  # only print the counts for docs/eval_m5.md
    EVAL_RESULTS=m6_golden.csv python evals/grade.py   # Milestone 6 re-run
"""

import csv
import os
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent / "results" / os.environ.get("EVAL_RESULTS", "m5.csv")
GRADES = {"1": "correct", "2": "partial", "3": "wrong", "4": "declined_correctly",
          "5": "should_have_declined", "6": "declined_wrongly"}


def load():
    with OUT.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return reader.fieldnames, list(reader)


def save(fields, rows):
    with OUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def summary(rows):
    counts = {g: sum(1 for r in rows if r["grade"] == g) for g in GRADES.values()}
    print("\nGrades:")
    for grade, n in counts.items():
        print(f"  {grade:22} {n}")
    answerable = [r for r in rows if r["category"] != "should_decline"]
    declines = [r for r in rows if r["category"] == "should_decline"]
    if answerable:
        score = sum(1 for r in answerable if r["grade"] == "correct") \
            + 0.5 * sum(1 for r in answerable if r["grade"] == "partial")
        print(f"\nAccuracy on {len(answerable)} answerable questions (partial = 0.5): "
              f"{score:g} / {len(answerable)} = {100 * score / len(answerable):.0f} %")
    if declines:
        ok = sum(1 for r in declines if r["grade"] == "declined_correctly")
        print(f"should_decline questions declined correctly: {ok} of {len(declines)}")
    ungraded = [r["id"] for r in rows if not r["grade"]]
    if ungraded:
        print(f"Not graded yet: {', '.join(ungraded)}")


def main(args):
    fields, rows = load()
    if "--summary" in args:
        summary(rows)
        return
    todo = [r for r in rows if (r["id"] in args) or (not args and not r["grade"])]
    for row in todo:
        print("\n" + "=" * 90)
        print(f"{row['id']} [{row['category']}]  {row['question']}")
        print(f"\nCORRECT BEHAVIOR: {row['correct_behavior']}")
        print(f"\nREFERENCE RESULT ({row['reference_rows'] or 0} rows):\n{row['reference_result']}")
        print(f"\nTOOLS USED: {row['tools_used'] or '(none)'}")
        print(f"\nCHATBOT ANSWER:\n{row['answer']}")
        print("\n1 correct  2 partial  3 wrong  4 declined_correctly  5 should_have_declined  "
              "6 declined_wrongly  (Enter = skip, q = save and quit)")
        choice = input("Grade: ").strip().lower()
        if choice == "q":
            break
        if choice not in GRADES:
            continue
        row["grade"] = GRADES[choice]
        row["grade_reason"] = input("One-line reason: ").strip()
        save(fields, rows)   # save after every grade, so nothing is lost
    summary(rows)


if __name__ == "__main__":
    main(sys.argv[1:])
