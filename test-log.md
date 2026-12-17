# Test Log

| Test # | Input | Expected | Actual (Pass/Fail) | Notes |
|---|---|---|---|---|
| 1 | Favourites: 2 titles from sample data; mood: "happy" | 5 cards, genres match mood/favourites | To be filled after running | Normal |
| 2 | Favourites: 1 Tamil title; mood: "thrilling" | 5 cards from catalogue, Thriller/Action leaning | To be filled after running | Normal |
| 3 | Favourites: 3 titles; mood: "relaxed"; language: Hindi | Only Hindi movies shown | To be filled after running | Normal, language filter |
| 4 | No favourites; mood: "scared" | Mood genres used (e.g. Horror); no crash | To be filled after running | Normal |
| 5 | Favourites: 2 titles; mood: "romantic"; no language | Shortlist <= 15, top 5 shown, metrics correct | To be filled after running | Normal |
| 6 | Favourite "Totally Fake Movie" + 1 real title | st.warning lists the missing title; app continues | To be filled after running | Edge: favourite not in catalogue |
| 7 | Mood "melancholic-hopeful" | Valid genres kept, invalid dropped with warning, or fallback st.info | To be filled after running | Edge: unusual mood word |
| 8 | Rare language (e.g. French, check count in data) + one mood | "Only N movies matched your inputs" (N<3), no filler movies; if 0, warning and no AI call | To be filled after running | No-match case |
| 9 | Favourite X, "Exclude already-watched" ticked | X absent from shortlist and recommendations | To be filled after running | Exclude watched |
| 10 | Any normal input; check the 5 cards | Each recommendation shares at least one genre with mood/favourites | To be filled after running | Genre consistency |
| 11 | Upload an empty CSV | st.error and app stops | To be filled after running | Invalid input |
| 12 | Upload CSV with wrong columns (e.g. name, genre) | st.error naming missing columns, app stops | To be filled after running | Invalid input |

## Prompt Change and Re-test

**Change:** RECOMMEND_PROMPT v1 -> v2. Force "reason" to be under 20 words and ban any plot description or quoting (see prompts/prompts.md).

**Why:** v1 reasons were sometimes long and risked repeating plot details.

**Re-test:** Re-run tests 1-10 with identical inputs and compare against v1.

| Metric | v1 | v2 |
|---|---|---|
| Tests passed (of 10) | To be filled after running | To be filled after running |
| Average reason length (words) | To be filled after running | To be filled after running |
| Reasons containing plot details | To be filled after running | To be filled after running |

**Result:** To be filled after running. Report honestly whether v2 helped, stayed the same, or made reasons too generic.
