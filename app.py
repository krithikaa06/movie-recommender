import json
import os

import pandas as pd
import streamlit as st
from groq import Groq

# ---------- Constants ----------
MODEL = "openai/gpt-oss-20b"
REQUIRED_COLS = ["movie_id", "title", "language", "genres", "year", "rating", "plot"]
SAMPLE_PATH = "data/movies.csv"

MOOD_PROMPT = """You map a mood word to movie genres.
You receive JSON: {"mood": "<word>", "available_genres": ["...", "..."]}.
Return ONLY raw JSON (no markdown, no code fences, no commentary) in this exact shape:
{"mood": "<the mood>", "genres": ["<genre>", "<genre>"]}
Rules:
1. Choose 1 to 3 genres ONLY from available_genres, spelled exactly as given.
2. If the mood is unclear or unknown, return an empty genres list.
3. Do not mention any movie titles."""

RECOMMEND_PROMPT = """You rank movies for a user.
You receive JSON with: mood, favourite_titles, and shortlist (movie_id, title, genres, language, year, rating, plot).
Return ONLY raw JSON (no markdown, no code fences, no commentary): a list of up to 5 objects:
[{"movie_id": "<id>", "reason": "<one line>", "why_you_may_like_it": "<short note>"}]
Rules:
1. Use ONLY movie_id values that appear in the shortlist. Never invent movies or IDs. No duplicates.
2. Order the list best match first. Return fewer than 5 if fewer fit.
3. "reason" must be ONE short line.
4. "why_you_may_like_it" must link the pick to the user's favourite titles or mood, using genres, language or rating.
5. Use ONLY the plot text provided. Do not add story details, characters, twists or spoilers.
6. If favourite_titles is empty, link the pick to the mood instead."""


# ---------- Helpers ----------
def get_api_key():
    try:
        key = st.secrets.get("GROQ_API_KEY")
    except Exception:  # no secrets file present
        key = None
    return key or os.getenv("GROQ_API_KEY")


def ask_ai(system_prompt, payload, key):
    client = Groq(api_key=key)
    resp = client.chat.completions.create(
        model=MODEL,
        temperature=0.3,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": json.dumps(payload, default=str)},
        ],
    )
    return resp.choices[0].message.content


def clean_json(text):
    """Strip code fences and parse JSON safely. Returns None if invalid."""
    if not text:
        return None
    t = text.strip()
    if t.startswith("```"):
        t = "\n".join(l for l in t.splitlines() if not l.strip().startswith("```")).strip()
        if t.lower().startswith("json"):
            t = t[4:].strip()
    try:
        return json.loads(t)
    except Exception:
        pass
    for a, b in (("{", "}"), ("[", "]")):
        i, j = t.find(a), t.rfind(b)
        if i != -1 and j > i:
            try:
                return json.loads(t[i : j + 1])
            except Exception:
                continue
    return None


def load_data():
    use_sample = st.checkbox("Use sample data (data/movies.csv)")
    uploaded = st.file_uploader("Or upload a movie catalogue (CSV)", type=["csv"])
    try:
        if use_sample:
            if not os.path.exists(SAMPLE_PATH):
                st.error("data/movies.csv not found. Run `python generate_data.py` first.")
                st.stop()
            return pd.read_csv(SAMPLE_PATH)
        if uploaded is not None:
            return pd.read_csv(uploaded)
    except pd.errors.EmptyDataError:
        st.error("The file is empty.")
        st.stop()
    except Exception as e:
        st.error(f"Could not read the CSV: {e}")
        st.stop()
    st.info("Upload a CSV or tick 'Use sample data' to begin.")
    st.stop()


def validate(df):
    df.columns = [str(c).strip() for c in df.columns]
    if df.empty:
        st.error("The file has no rows.")
        st.stop()
    missing = [c for c in REQUIRED_COLS if c not in df.columns]
    if missing:
        st.error(f"Missing required columns: {', '.join(missing)}")
        st.stop()
    df = df[REQUIRED_COLS].copy()
    for c in ["movie_id", "title", "language", "genres", "plot"]:
        df[c] = df[c].fillna("").astype(str).str.strip()
    df["year"] = pd.to_numeric(df["year"], errors="coerce")
    df["rating"] = pd.to_numeric(df["rating"], errors="coerce")
    before = len(df)
    ok = (
        df["year"].notna()
        & df["rating"].between(0, 10)
        & (df["movie_id"] != "")
        & (df["title"] != "")
        & (df["genres"] != "")
    )
    df = df[ok].copy()
    if len(df) < before:
        st.warning(f"Dropped {before - len(df)} unusable row(s) (bad year/rating or empty id/title/genres).")
    dups = df.duplicated("movie_id").sum()
    if dups:
        st.warning(f"Dropped {dups} duplicate movie_id row(s).")
        df = df.drop_duplicates("movie_id")
    if df.empty:
        st.error("No usable rows left after cleaning.")
        st.stop()
    df["year"] = df["year"].astype(int)
    df["genre_list"] = df["genres"].apply(lambda s: [g.strip() for g in s.split("|") if g.strip()])
    df["title_key"] = df["title"].str.lower()
    return df.reset_index(drop=True)


def show_cards(items):
    for i in range(0, len(items), 3):
        cols = st.columns(3)
        for col, it in zip(cols, items[i : i + 3]):
            with col:
                with st.container(border=True):
                    st.markdown(f"## 🎬 {it['title']}")
                    st.markdown(f"**{it['year']}** · ⭐ **{it['rating']:.1f}/10** · {it['language']}")
                    st.markdown(" ".join(f"`{g}`" for g in it["genre_list"]))
                    st.markdown(f"_{it['reason']}_")
                    st.caption(f"Why you may like it: {it['why']}")


def main():
    st.set_page_config(page_title="Movie Recommendation Assistant", page_icon="🎬", layout="wide")
    st.title("🎬 Movie Recommendation Assistant")

    key = get_api_key()
    if not key:
        st.error("GROQ_API_KEY is missing. Add it to .streamlit/secrets.toml or set it as an environment variable.")
        st.stop()

    df = validate(load_data())
    st.dataframe(df[REQUIRED_COLS].head(20), use_container_width=True)

    all_genres = sorted({g for gl in df["genre_list"] for g in gl})
    langs = sorted(l for l in df["language"].unique() if l)

    fav_text = st.text_input("Movies you liked (comma-separated)")
    mood = st.text_input("Mood (any word, e.g. cheerful, tense, nostalgic)")
    sel_langs = st.multiselect("Language (optional)", langs)
    exclude = st.checkbox("Exclude already-watched titles")

    if not st.button("Get recommendations", type="primary"):
        return

    # ---- Favourites matching (pandas) ----
    favs = [f.strip() for f in fav_text.split(",") if f.strip()]
    fav_keys = {f.lower() for f in favs}
    matched = df[df["title_key"].isin(fav_keys)]
    found_keys = set(matched["title_key"])
    not_found = [f for f in favs if f.lower() not in found_keys]
    if len(matched):
        st.success("Favourites found: " + ", ".join(matched["title"]))
    if not_found:
        st.warning("Not in the catalogue: " + ", ".join(not_found))
    fav_genres = {g for gl in matched["genre_list"] for g in gl}
    fav_langs = set(matched["language"])
    if fav_langs:
        st.caption("Languages of your favourites: " + ", ".join(sorted(fav_langs)))

    # ---- Mood -> genres (AI), validated in Python ----
    mood_genres = []
    if mood.strip():
        try:
            raw = ask_ai(MOOD_PROMPT, {"mood": mood.strip(), "available_genres": all_genres}, key)
            data = clean_json(raw)
            if isinstance(data, dict) and isinstance(data.get("genres"), list):
                canon = {g.lower(): g for g in all_genres}
                for g in data["genres"]:
                    k = str(g).strip().lower()
                    if k in canon:
                        if canon[k] not in mood_genres:
                            mood_genres.append(canon[k])
                    else:
                        st.warning(f"Dropped genre not in catalogue: {g}")
            else:
                st.warning("Mood response was not valid JSON.")
        except Exception as e:
            st.error(f"Groq API error (mood step): {e}")
    if not mood_genres:
        st.info("Mood not recognised or no valid genres returned; using your favourites' genres instead.")
        target = set(fav_genres)
    else:
        st.info("Mood genres: " + ", ".join(mood_genres))
        target = set(mood_genres) | fav_genres

    # ---- Shortlist (pandas) ----
    cand = df.copy()
    cand["overlap_count"] = cand["genre_list"].apply(lambda g: len(set(g) & target))
    cand = cand[cand["overlap_count"] > 0]
    if sel_langs:
        cand = cand[cand["language"].isin(sel_langs)]
    if exclude:
        cand = cand[~cand["title_key"].isin(fav_keys)]
    short = cand.sort_values(["overlap_count", "rating"], ascending=[False, False]).head(15)
    n = len(short)

    m1, m2, m3 = st.columns(3)
    m1.metric("Catalogue size", len(df))
    m2.metric("Shortlist size", n)
    m3.metric("Favourites found", f"{len(matched)}/{len(favs)}")

    if n == 0:
        st.warning("No movies matched your inputs. Try a different mood, language or favourites.")
        return
    if n < 3:
        st.warning(f"Only {n} movies matched your inputs")

    # ---- AI ranking ----
    cols = ["movie_id", "title", "genres", "language", "year", "rating", "plot"]
    payload = {
        "mood": mood.strip(),
        "favourite_titles": favs,
        "shortlist": short[cols].to_dict("records"),
    }
    valid_ids = set(short["movie_id"])
    picks = []
    try:
        raw = ask_ai(RECOMMEND_PROMPT, payload, key)
        data = clean_json(raw)
        if isinstance(data, dict):
            data = data.get("recommendations", [data])
        if isinstance(data, list):
            seen = set()
            for it in data:
                mid = str(it.get("movie_id", "")).strip() if isinstance(it, dict) else ""
                if mid not in valid_ids:
                    st.warning(f"Rejected invented/unknown movie_id: {mid or '(missing)'}")
                    continue
                if mid in seen:
                    st.warning(f"Rejected duplicate movie_id: {mid}")
                    continue
                seen.add(mid)
                picks.append(
                    (mid, str(it.get("reason", "")).strip() or "Matches your genres",
                     str(it.get("why_you_may_like_it", "")).strip() or "Shares genres with your inputs.")
                )
                if len(picks) == 5:
                    break
    except Exception as e:
        st.error(f"Groq API error (recommend step): {e}")

    if not picks:
        st.warning("AI output was invalid or empty. Showing the top matches from the pandas-sorted shortlist.")
        picks = [(m, "Matches your genres", "Shares genres with your favourites or mood.")
                 for m in short["movie_id"].head(5)]

    # ---- Build cards from DataFrame values only ----
    by_id = short.set_index("movie_id")
    items = []
    for mid, reason, why in picks:
        r = by_id.loc[mid]
        items.append({"title": r["title"], "year": int(r["year"]), "rating": float(r["rating"]),
                      "language": r["language"], "genre_list": r["genre_list"],
                      "reason": reason, "why": why})
    st.subheader("Top recommendations")
    show_cards(items)


try:
    main()
finally:  # st.stop() raises, so the note is shown in a finally block
    st.divider()
    st.caption(
        "Responsible AI note: Recommendations come only from the uploaded catalogue. "
        "Filters and counts are computed in pandas; AI only ranks the shortlist and writes text. "
        "Plot details are limited to the CSV summary. Review all AI output before use. "
        "Use synthetic or public data only, no personal data."
    )
