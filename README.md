# Movie Recommendation Assistant

## Problem and Dataset Source
(Describe the problem. Dataset: synthetic data from generate_data.py, or your own public/synthetic CSV.)

## AI Workflow and Prompts
(Flow: upload -> validate -> match favourites -> mood-to-genres (AI) -> pandas shortlist -> AI ranking -> validate IDs -> cards. Prompts are in prompts/prompts.md.)

## Model Used
openai/gpt-oss-20b via Groq API

## Test Results (Pass/Fail)
(Summary of test-log.md)

## Improvement and Re-test
(Prompt v1 -> v2 and the honest result)

## Responsible AI Checks
(Catalogue-only recommendations, pandas-computed filters, spoiler limits, no personal data, human review)

## Live App Link
[App Link](https://movie-recommender-4rayrcpnkfbzfbcckaej2d.streamlit.app/)
## Run locally
1. `pip install -r requirements.txt`
2. `python generate_data.py`
3. Create `.streamlit/secrets.toml` containing `GROQ_API_KEY = "your_real_key"`
4. `streamlit run app.py`

## Deploy on Streamlit Community Cloud
1. Push the project to a public GitHub repo (`.streamlit/secrets.toml` and `.env` stay out via `.gitignore`; commit `data/movies.csv`).
2. On share.streamlit.io, click New app, choose the repo and branch, set main file to `app.py`.
3. Under Advanced settings -> Secrets, add `GROQ_API_KEY = "your_real_key"`, click Deploy, and paste the URL above.
