# Peer Review (Week 4, Part D)

**I reviewed:** Anthony Huie, https://github.com/SmrtAss911/bsad6153-huie/pull/9 (head commit f2484fc)
**My review on GitHub:** https://github.com/SmrtAss911/bsad6153-huie/pull/9#pullrequestreview-6161204436
**AI first pass:** Claude (Claude Code), asked to focus on secrets, SQL parameterization, read-only access,
whether the numbers are right, and error handling. I checked every comment against Anthony's code myself.

## The AI reviewer's comments and my verdict

Verdict = valid, wrong, or unimportant, with my reason. **Posted?** = did I post it on Anthony's PR.

| # | Where | AI comment (short) | My verdict and why | Posted? |
|---|---|---|---|---|
| 1 | `app/streamlit_app.py` 246 (also 248, 491, 537) | Banner and Assistant section still show course-template text ("Add APP_DATABASE_URL ... (Week 2)", "Your Week 5 chatbot goes here") that public visitors would see. | Valid: public visitors see developer instructions like "Week 2" or "Week 5 chatbot goes here", which goes against his own spec that visitors should understand the site. | Yes |
| 2 | `app/streamlit_app.py` 347-349 | The "no amp rating" info box counts all power strips, including out-of-stock ones, while the question and the default filter are about in-stock ones. | Valid: the number in the info box (all power strips) does not match the question and the filter (in stock only), so the reader gets two numbers that contradict each other. | Yes |
| 3 | `app/streamlit_app.py` 57 | Read-only depends only on the grants; also make the connection itself read-only (`conn.read_only = True`) as defense in depth. | Valid: a read-only connection is a second safety layer that still protects the data if a grant mistake happens later. | Yes |
| 4 | `app/streamlit_app.py` 255 | Banner labels the time "UTC" without converting; `astimezone(timezone.utc)` would make it always correct. | Valid but minor: on Supabase the time zone is UTC by default, so the label is already right today. That is why I did not post it. | No |
| 5 | `README.md` 85 | `**Website:** <SITE_URL>` is still a placeholder. | Valid: without the real URL in the README, reviewers and visitors cannot open the site. | Yes |
| 6 | `docs/code_tour.md` 21 | The ✔/✘ check column is empty; `load()` starts at line 262, not 268. | Valid but minor: the empty ✔/✘ column is part of the assignment, not a bug in the code. That is why I did not post it. | No |

*(The wording of the reasons was drafted with my AI assistant; the verdicts are mine.)*

## What I found that the AI didn't

_At least one issue in my own words: where, what, and why it matters._

## Comments I received on my own PR (#6) and what I did

| Comment from Anthony | What I did (fixed, or why not) |
|---|---|
| _waiting for Anthony's review_ | |
