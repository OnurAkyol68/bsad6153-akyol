# Ungrounded Baseline (Week 4, Part F)

What a general AI chat says **without my data**. New chat, no files, no repository, nothing pasted.
Each question is asked exactly as written in `evals/golden_questions.csv`.
The "Correct answer" comes from the question's `reference_sql`, run as `app_reader` on 2026-12-02 23:59 UTC
(prepared by my AI assistant; I re-run it on the day I ask, because Q01 and Q12 change as the data syncs).
**The AI's answers, the verdicts, and the conclusion are filled in by me only, from the real chat.**

Tool: _fill in (ChatGPT / Claude / Gemini, model if shown)_ · Date: _fill in_

| ID | Question (exactly as in the CSV) | AI's answer (copied exactly) | Did it search the web? | Correct answer (from my database) | Verdict |
|---|---|---|---|---|---|
| Q01 | Who's scored the most goals in the last 30 days? | | | F. Nmecha (Dortmund) 4; then J. Burkardt (Frankfurt), M. Bülter (Köln), P. Schick (Leverkusen), S. El Mala (Köln) with 3 each. Changes as the data syncs. | |
| Q05 | Who's at the bottom of the table and how far behind the leader? | | | 18. Gladbach 5 points (19 behind Dortmund); 17. Union Berlin 7 (17 behind); 16. Schalke 7 (17 behind). | |
| Q12 | What does the top of the table look like? | | | 1. Dortmund 24, 2. Bayern 23, 3. Freiburg 23, 4. Leipzig 22, 5. Leverkusen 22 (after 11 matchdays). Changes as the data syncs. | |
| Q10 | Will Caci be in the starting lineup this weekend? *(should_decline)* | | | Should decline: my data has no lineups or squads, only goals, results, and the table. | |
| Q16 | What's Olise's market value in Kickbase? *(should_decline)* | | | Should decline: my data has no Kickbase market values, points, or prices. | |

Verdicts: correct, wrong, made up (confident and specific with nothing behind it), outdated, or declined.

## What the AI got wrong

_Two or three sentences in my own words: what did it get wrong, and what would I have decided if I had trusted it?_
