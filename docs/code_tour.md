# Code Tour (Week 4)

Written by my AI assistant (Claude Code). **I check every claim against the code and mark it ✔ (correct)
or ✘ (wrong, with my correction).** The "Check" column is mine: I opened each line on GitHub on 2026-12-02 and checked it. Result: 17 ✔, 1 ✘ (claim 2).

## `app/streamlit_app.py`

The whole website in one file: it reads the freshness of the data from `sync_runs`, shows four views built
on `db/queries.sql`, lets the visitor choose a form window and a team in the sidebar, and keeps a password
sign-in for the Week 5 chatbot.

| # | Claim | Lines | Check |
|---|---|---|---|
| 1 | Secrets are loaded from `.env` locally (on Render from environment settings) by `load_dotenv()`. | 22 | ✔ |
| 2 | (c) `FRESHNESS_HOURS` is read from the environment, default 24. | 25 | ✘ The line is right, but `FRESHNESS_HOURS` is **not a secret**. It is a normal setting: nothing bad happens if everyone knows the warning comes after 24 hours, and it is written openly in `render.yaml` (`value: "24"`). The only secrets the app reads are `APP_DATABASE_URL` (lines 41, 49) and `APP_PASSWORD` (line 209). |
| 3 | Results are cached with `st.cache_data(ttl=600)` (10 minutes). | 28, 37 | ✔ 600 s = 10 min |
| 4 | (a) The database connection is opened only here, with `APP_DATABASE_URL`, and a 10-second timeout. | 41 | ✔ |
| 5 | (c) `APP_DATABASE_URL` is read at line 41 and checked for being missing at line 49. | 41, 49 | ✔ |
| 6 | (b) Every query runs at one place, `conn.execute(sql, params)`, with values passed as parameters. | 42 | ✔ |
| 7 | (d) A missing `APP_DATABASE_URL` raises a friendly "not connected" message. | 49-50 | ✔ |
| 8 | (d) A connection error (`OperationalError`) becomes "can't be reached right now". | 53-57 | ✔ |
| 9 | (d) Any other database error becomes "couldn't be loaded"; the raw error is hidden (`from None`). | 58-60 | ✔ |
| 10 | (d) `show_view` shows the friendly message as a warning, and an info message when a query returns no rows. | 63-74 | ✔ |
| 11 | (b) The freshness banner queries `max(finished_at)` from `sync_runs` where status = 'success', and warns when older than `FRESHNESS_HOURS`. | 79-101 | ✔ |
| 12 | The SQL for the four views (Q1, Q2, Q3, Q5 from `db/queries.sql`) and the team list. | 106-190 | ✔ |
| 13 | The form window goes into SQL as `make_interval(days => %s)`, the team as `t.short_name = %s`; nothing is pasted into SQL text. | 116, 118 | ✔ |
| 14 | (b) The team list for the dropdown runs from the database; on an error the dropdown only shows "All teams". | 193-197 | ✔ |
| 15 | (c) `APP_PASSWORD` is read from the environment and compared with `hmac.compare_digest`. | 209, 217 | ✔ |
| 16 | The sidebar slider (7-120 days) and team dropdown are the interactions. | 237-238 (now 244-245) | ✔ |
| 17 | (b) The four views run their queries through `show_view`. | 252, 261, 269, 277 (now 260, 269, 278, 286) | ✔ |
| 18 | The file never writes to the database: there is no INSERT, UPDATE, or DELETE. | whole file | ✔ No `insert` or `delete`. The only hit for `update` is line 94, the banner text "Data last updated ...", which is shown on the page, not an SQL command. |

**Note:** I checked the lines above on the version from commit `a7b03bd`. After my usage log I added an
injury note to the page (`INJURY_NOTE`, 7 lines before the page section), so the lines of claims 16 and 17 moved; the
new numbers are in brackets. Claims 1-15 did not move.

## Other files the site depends on

- `render.yaml`: tells Render how to build and start the site; secrets are `sync: false`, so they are never in the file.
- `requirements.txt`: pinned package versions, including `pandas` for the tables.
