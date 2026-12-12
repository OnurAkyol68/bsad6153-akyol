# App Verification (Week 4)

I pick three numbers the website shows and check each one with SQL run directly in Supabase (SQL Editor).
My AI assistant prepared the SQL and ran it first as `app_reader` from my computer on 2026-12-02 23:59 UTC.
I ran each query myself in the Supabase SQL Editor on 2026-12-03 and compared it with the live website within a few minutes. All three numbers match.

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
| Website (banner, 2026-12-03 00:13 UTC) | "Data last updated 2026-12-02 02:20 UTC (21.9 hours ago)" ([screenshot](evidence/website_banner.jpg)) |
| Supabase SQL Editor (2026-12-03 00:15 UTC) | 2026-12-02 02:20:19 UTC, 21.9 hours ([screenshot](evidence/verify1_supabase.png)) |
| **Match?** | Yes |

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
| Website ("Players in form", 30 days, All teams, 2026-12-03 00:13 UTC) | F. Nmecha 4; J. Burkardt 3; M. Bülter 3; P. Schick 3; S. El Mala 3 ([screenshot](evidence/website_banner.jpg)) |
| Supabase SQL Editor (2026-12-03 00:16 UTC) | F. Nmecha 4; J. Burkardt 3; M. Bülter 3; P. Schick 3; S. El Mala 3 ([screenshot](evidence/verify2_supabase.png)) |
| **Match?** | Yes |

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
| Website ("League table", 2026-12-03 00:17 UTC) | 1. Dortmund 24 (11 played); 2. Bayern 23; 3. Freiburg 23 ([screenshot](evidence/website_table.jpg)) |
| Supabase SQL Editor (2026-12-03 00:16 UTC) | 1. Dortmund 24 (11 played); 2. Bayern 23; 3. Freiburg 23 ([screenshot](evidence/verify3_supabase.png)) |
| **Match?** | Yes |

## Read-only check with the website's credentials

The website uses `APP_DATABASE_URL` (role `app_reader`), the same value I put into Render's environment
settings. A write with it fails:

```sql
insert into sync_runs (started_at, finished_at, status, trigger)
values (now(), now(), 'success', 'manual');
```

Result (assistant, as app_reader, 2026-12-02 23:59 UTC):
`InsufficientPrivilege: permission denied for table sync_runs`.
