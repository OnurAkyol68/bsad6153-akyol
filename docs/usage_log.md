# Usage Log (Weeks 4&ndash;8)

Every time you use your own website for your real decision, add a row, using the same columns as
your baseline log plus two more. Time yourself again so you can compare with your baseline.

| Date | What I was deciding | What I used on the site (views / chatbot / agent) | Time (min) | Did it help? Why or why not? | What I wished I knew | Confidence (1&ndash;5) |
|---|---|---|---|---|---|---|
| 2026-12-02 | Lineup for matchday 12: start Caci (Mainz)? | Next matchday (Leipzig vs Mainz), Players in form (team filter) | 0.5 | Yes: I could see which of my players is performing better right now, so I decided to start Caci. | Injuries | 4 |
| 2026-12-02 | Transfer: buy Nkunku? | Players in form and Teams in form, form window 63 days | 2.5 | Yes: he is in form himself and, above all, his team is in form over the last 63 days, so I decided to buy him. | Injuries | 4 |

**Notes on anything that went wrong, or that I didn't trust:**

- Both times the site did not tell me about injuries. That is the same gap as in my baseline log ("Injuries"), and OpenLigaDB has no injury or lineup data, so the site cannot answer it.

**Compared with my baseline (docs/baseline_log.md):**

| | Baseline (Oct/Nov 2026) | With my site (2 Dec 2026) |
|---|---|---|
| Lineup decision | > 15 min (MD 7), < 5 min (MD 8), confidence 1-4 | 0.5 min, confidence 4 |
| Transfer decision | 12 min, confidence 3 | 2.5 min, confidence 4 |

Both decisions were faster and I felt more confident, because form and the opponent were in one place
instead of spread over Ligainsider and the Kickbase app. Two uses are not enough to say the decisions were
better; my value hypothesis (more points on average) needs many more matchdays.

**Change I made because of what I noticed:** both times I was missing injuries, and the site gave no hint that it does not know them. I added a visible note above "Players in form" and "Next matchday": *Injuries and expected lineups are not in this data. Before you line up, buy, or sell a player, check Ligainsider or the Kickbase app.* (`INJURY_NOTE` in `app/streamlit_app.py`). It does not add injury data, but it stops me from trusting the site for something it cannot answer.
