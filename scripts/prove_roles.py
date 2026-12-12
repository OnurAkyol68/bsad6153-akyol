"""Prove what agent_writer and app_reader may NOT do (Milestone 6, Part B).

Each test runs in its own transaction and is always rolled back, so nothing changes.
Connects with AGENT_DATABASE_URL and APP_DATABASE_URL from .env (never prints them).

    python scripts/prove_roles.py
"""

import os

import psycopg
from dotenv import load_dotenv

load_dotenv()


def attempt(role_env, label, sql):
    """Run one statement in a transaction, print the result, roll back."""
    with psycopg.connect(os.environ[role_env], autocommit=False) as conn:
        user = conn.execute("select current_user").fetchone()[0]
        print(f"\n[{user}] {label}")
        print(f"  begin; {sql.strip()} ; rollback;")
        try:
            cur = conn.execute(sql)
            print(f"  -> SUCCEEDED ({cur.rowcount} rows)  <-- this should not happen")
        except psycopg.Error as error:
            print(f"  -> FAILED as expected: {error.diag.sqlstate} {error.diag.message_primary}")
        finally:
            conn.rollback()


def main():
    # agent_writer: must not change data, must not approve proposals.
    attempt("AGENT_DATABASE_URL", "delete from a data table",
            "delete from goals where goal_id = (select min(goal_id) from goals)")
    attempt("AGENT_DATABASE_URL", "approve a proposal by updating it",
            "update agent_proposals set status = 'accepted' "
            "where proposal_id = (select min(proposal_id) from agent_proposals)")
    attempt("AGENT_DATABASE_URL", "insert a proposal that is already accepted",
            "insert into agent_proposals (run_id, content, evidence, status) "
            "values ((select max(run_id) from agent_runs), 'test', '{}'::jsonb, 'accepted')")
    # app_reader: may review, but must not change what the agent proposed.
    attempt("APP_DATABASE_URL", "change a proposal's content",
            "update agent_proposals set content = 'changed by the app' "
            "where proposal_id = (select min(proposal_id) from agent_proposals)")


if __name__ == "__main__":
    main()
