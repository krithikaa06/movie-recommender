# Prompts used

Model: openai/gpt-oss-20b via Groq API.

## MOOD_PROMPT

### v1 (current in app.py)
You map a mood word to movie genres.
You receive JSON: {"mood": "<word>", "available_genres": ["...", "..."]}.
Return ONLY raw JSON (no markdown, no code fences, no commentary) in this exact shape:
{"mood": "<the mood>", "genres": ["<genre>", "<genre>"]}
Rules:
1. Choose 1 to 3 genres ONLY from available_genres, spelled exactly as given.
2. If the mood is unclear or unknown, return an empty genres list.
3. Do not mention any movie titles.

(No v2 change: only RECOMMEND_PROMPT was changed in the re-test.)

## RECOMMEND_PROMPT

### v1 (current in app.py)
You rank movies for a user.
You receive JSON with: mood, favourite_titles, and shortlist (movie_id, title, genres, language, year, rating, plot).
Return ONLY raw JSON (no markdown, no code fences, no commentary): a list of up to 5 objects:
[{"movie_id": "<id>", "reason": "<one line>", "why_you_may_like_it": "<short note>"}]
Rules:
1. Use ONLY movie_id values that appear in the shortlist. Never invent movies or IDs. No duplicates.
2. Order the list best match first. Return fewer than 5 if fewer fit.
3. "reason" must be ONE short line.
4. "why_you_may_like_it" must link the pick to the user's favourite titles or mood, using genres, language or rating.
5. Use ONLY the plot text provided. Do not add story details, characters, twists or spoilers.
6. If favourite_titles is empty, link the pick to the mood instead.

### v2 (after improvement: replace rules 3 and 5 and add rule 7)
3. "reason" must be ONE line of fewer than 20 words.
5. Do not describe or paraphrase the plot at all in "reason" or "why_you_may_like_it". Mention only genres, language, year or rating.
7. Never quote the plot text.
