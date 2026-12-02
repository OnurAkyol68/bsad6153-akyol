# App Verification (Week 4)

I pick three numbers the website shows and check each one with SQL run directly in Supabase (SQL Editor).
My AI assistant prepared the SQL and ran it first as `app_reader` from my computer on 2026-12-02 23:59 UTC.
**The "Supabase" column is mine: I fill it in after running the same SQL in the Supabase SQL Editor and
comparing it with the website at the same time.**

## Number 1: Freshness banner, "Data last updated ..."

```sql
select max(finished_at) as last_success,
       round(extract(epoch from now() - max(finished_at)) / 3600, 1) as hours_old
from sync_runs
where status = 'success';
```

| Where | Value |
|---|---|
| Assistant, as app_reader (2026-12-02 23:59 UTC) | 2026-12-02 02:20 UTC, 21.6 hours old |
| Website (banner) | _fill in_ |
| Supabase SQL Editor | _fill in_ |

**Something I noticed:** my workflow is scheduled every 6 hours, but GitHub Actions ran it only about once a
day in the last week (2026-11-28 19:58, 11-29 07:21, 11-29 20:28, 11-30 08:13, 12-01 01:57, 12-02 02:18 UTC,
all `success` in `sync_runs` and in the Actions list). GitHub starts scheduled workflows "best effort" and
drops runs when it is busy, so the real gap between syncs is 12 to 24 hours, not 6. The banner is right to
show this. With a 24-hour freshness guarantee, the banner can turn yellow even though no run failed.
Possible fixes: lower the claim on the site ("updated about daily"), or keep the 24-hour warning as it is,
because it shows exactly the case where the data is too old for my lineup decision.

## Number 2: Players in form, goals of the top scorer (form window 30 days, all teams)

```sql
select p.short_name as player, t.short_name as team, count(*) as goals
from goals g
join players p on p.player_id = g.player_id
join matches m on m.match_id  = g.match_id
join teams   t on t.team_id   = g.scoring_team_id
where m.kickoff_at >= now() - interval '30 days'
  and not g.is_own_goal
group by p.short_name, t.short_name
order by goals desc, player
limit 5;
```

| Where | Value |
|---|---|
| Assistant, as app_reader (2026-12-02 23:59 UTC) | F. Nmecha (Dortmund) 4; J. Burkardt (Frankfurt) 3; M. Bülter (Köln) 3; P. Schick (Leverkusen) 3; S. El Mala (Köln) 3 |
| Website ("Players in form", 30 days, All teams) | _fill in_ |
| Supabase SQL Editor | _fill in_ |

Things that could make the numbers differ: the 30-day window moves with `now()`, so a goal can drop out
between two checks; the website caches results for up to 10 minutes.

## Number 3: League table, points of the leader

```sql
select s.position, t.short_name as team, s.matches_played, s.points
from standings s
join teams t on t.team_id = s.team_id
where s.season = 2026
order by s.position
limit 3;
```

| Where | Value |
|---|---|
| Assistant, as app_reader (2026-12-02 23:59 UTC) | 1. Dortmund 24 points (11 played); 2. Bayern 23; 3. Freiburg 23 |
| Website ("League table") | _fill in_ |
| Supabase SQL Editor | _fill in_ |

## Read-only check with the website's credentials

The website uses `APP_DATABASE_URL` (role `app_reader`), the same value I put into Render's environment
settings. A write with it fails:

```sql
insert into sync_runs (started_at, finished_at, status, trigger)
values (now(), now(), 'success', 'manual');
```

Result (assistant, as app_reader, 2026-12-02 23:59 UTC):
`InsufficientPrivilege: permission denied for table sync_runs`.
