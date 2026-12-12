# App Spec (Week 4)

**Site:** Kickbase Lineup Assistant (`app/streamlit_app.py`), live at https://bsad6153-project-rd5r.onrender.com. Own domain: _to be added_.
**Decision it supports:** Which Bundesliga players to line up, buy, and sell in my Kickbase team before each
matchday (see `docs/baseline_log.md`).
**Who uses it:** Me, before each matchday and during the transfer week. Anyone may read it (public match data
with attribution). The chatbot and agent (Weeks 5 and 6) will sit behind the `APP_PASSWORD` sign-in.

## What the page shows

| # | View | Answers (baseline log "What I wished I knew") | Query | Parameters |
|---|---|---|---|---|
| Banner | Freshness | Can I trust that this is current? | `max(finished_at) from sync_runs where status = 'success'` | none |
| 1 | Players in form | "How good the players' current form is" | Q1 in `db/queries.sql` | days window, team |
| 2 | Teams in form | Form at team level | Q2 in `db/queries.sql` | days window |
| 3 | Next matchday | "How strong the opponent is" | Q3 in `db/queries.sql` | season |
| 4 | League table | "How strong the opponent is" | Q5 in `db/queries.sql` (whole table) | season |

**Filter (sidebar):** a slider for the form window (7 to 120 days, default 30, same as Q1 and Q2) and a team
dropdown for the scorer list. The team list itself comes from the database (`team_seasons` for 2026), so a
visitor can only pick a real team. Both values go into the SQL as `%s` parameters
(`make_interval(days => %s)`, `t.short_name = %s`), never pasted into the SQL text.

## Freshness

- The sync runs every 6 hours (`.github/workflows/sync.yml`, cron `17 */6 * * *`).
- The banner is green with the time of the last successful sync and its age in hours.
- It turns into a warning when the last successful sync is older than `FRESHNESS_HOURS` (24 hours, set in
  `render.yaml`). 24 hours means four scheduled runs in a row failed, which I would want to see.
- Query results are cached with `st.cache_data(ttl=600)`: 10 minutes, far shorter than the 6-hour sync
  interval, so a new sync is visible on the site within 10 minutes. Errors are never cached.

## Errors visitors can see

Visitors never see a raw database error, a stack trace, or a connection string. Every query goes through
`run_query()`, which turns errors into one of these messages:

| Situation | Message |
|---|---|
| `APP_DATABASE_URL` missing | "The database is not connected yet..." |
| Database can't be reached (paused, waking up, network) | "The database can't be reached right now... try again in a minute." |
| Any other database error | "This view couldn't be loaded right now. Please try again later." |
| Query works but returns no rows | A view-specific hint, e.g. "No goals by this team in this time window. Try a longer window or another team." |
| No successful sync ever | "The data has never been synced successfully." |

Each view fails on its own, so one broken query does not take down the whole page.

## Security and privacy (keeps the Milestone 1 decisions)

- The site connects only as `app_reader` through `APP_DATABASE_URL` (read-only, proven in `docs/schema.md`).
  The owner `DATABASE_URL` is never set on Render.
- No secret is in the code or in `render.yaml` (`sync: false` makes Render ask for the value).
- The only people in the data are goal scorers, named by the short name OpenLigaDB publishes. This is public
  match information (`docs/data_dictionary.md`, ethics check). The site stores nothing about visitors.
- The site does not use the Kickbase API and never acts in my Kickbase account; it only shows data. The
  decision stays with me.
- Attribution: the "About this site" section credits OpenLigaDB and links the ODbL 1.0 license.

## Known limits shown on the page

- OpenLigaDB has no assists, minutes played, injuries, lineups, Kickbase points, or market values, so "form"
  here means goals and results only.
- Some goals have no scorer or minute in the source and are left out of the scorer list.
- Render's free tier sleeps when idle; the first visit can take about a minute.

## How I check it works

- Locally: `streamlit run app/streamlit_app.py` with `APP_DATABASE_URL` in `.env`.
- Error paths: start it with an empty `APP_DATABASE_URL`, and with a wrong host, and check that only the
  friendly messages appear (results go in `docs/app_verification.md`).
