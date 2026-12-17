import os
import random
from itertools import product

import pandas as pd

random.seed(42)
GENRES = ["Comedy", "Romance", "Thriller", "Drama", "Action",
          "Sci-Fi", "Horror", "Family", "Adventure", "Mystery"]
LANG_POOL = ["Tamil", "Hindi", "English", "Telugu", "Malayalam", "Korean", "French"]
LANG_WEIGHTS = [25, 22, 25, 8, 8, 6, 6]

ADJ = ["Silent", "Golden", "Hidden", "Broken", "Electric", "Crimson", "Distant", "Midnight",
       "Paper", "Wandering", "Lucky", "Frozen", "Hollow", "Velvet", "Restless", "Scarlet",
       "Gentle", "Rusty", "Neon", "Forgotten", "Brave", "Quiet", "Salted", "Borrowed", "Wild"]
NOUN = ["River", "Lantern", "Harbor", "Garden", "Signal", "Compass", "Orchard", "Station",
        "Mirror", "Journey", "Bridge", "Letter", "Island", "Festival", "Shadow", "Kite",
        "Market", "Train", "Clock", "Echo", "Summit", "Tide", "Canvas", "Whisper", "Door"]
NAMES = ["Asha", "Ravi", "Meera", "Kabir", "Lena", "Arjun", "Nila", "Omar", "Priya", "Sam",
         "Tara", "Vikram", "Zoya", "Dev", "Ila", "Neel"]
PLACES = ["a coastal town", "a busy city", "a mountain village", "an old theatre",
          "a night train", "a quiet school", "a floating market", "a research outpost"]

# Spoiler-free one-line plot templates per genre
PLOTS = {
    "Comedy": ["{n} accidentally becomes the star of {p} and tries to keep up the act.",
               "{n} and a hopeless friend plan a harmless prank in {p} that grows out of hand."],
    "Romance": ["{n} meets a stranger in {p} and a slow friendship begins.",
                "Two old friends reunite in {p} and rethink what they mean to each other."],
    "Thriller": ["{n} notices something odd in {p} and starts asking dangerous questions.",
                 "With only one night to act, {n} races against the clock in {p}."],
    "Drama": ["{n} returns to {p} and must face a long-standing family question.",
              "{n} struggles to hold a community together in {p}."],
    "Action": ["{n} takes on a high-speed mission across {p}.",
               "A former champion, {n}, is pulled back into a fight in {p}."],
    "Sci-Fi": ["{n} discovers a strange device in {p} that changes how time is felt.",
               "{n} joins a small crew testing new technology in {p}."],
    "Horror": ["{n} spends a stormy night in {p} where small things keep going wrong.",
               "Strange sounds begin to echo through {p} after {n} arrives."],
    "Family": ["{n} and the kids of {p} set out to repair a beloved landmark.",
               "A curious child, {n}, befriends an unusual visitor in {p}."],
    "Adventure": ["{n} follows an old map through {p} in search of a lost treasure.",
                  "{n} leads a small team on a long journey beginning in {p}."],
    "Mystery": ["{n} is asked to solve a puzzling disappearance in {p}.",
                "A coded message sends {n} on a search through {p}."],
}


def make_plot(genres):
    return random.choice(PLOTS[genres[0]]).format(n=random.choice(NAMES), p=random.choice(PLACES))


def main(count=180, single_genre=12):
    combos = random.sample(list(product(ADJ, NOUN)), count)
    rows = []
    for i, (a, n) in enumerate(combos, start=1):
        k = 1 if i <= single_genre else random.choice([2, 3])
        genres = random.sample(GENRES, k)
        rows.append({
            "movie_id": f"M{i:04d}",
            "title": f"The {a} {n}",
            "language": random.choices(LANG_POOL, LANG_WEIGHTS)[0],
            "genres": "|".join(genres),
            "year": random.randint(1990, 2025),
            "rating": round(random.uniform(4.0, 9.0), 1),
            "plot": make_plot(genres),
        })
    random.shuffle(rows)
    os.makedirs("data", exist_ok=True)
    pd.DataFrame(rows).to_csv("data/movies.csv", index=False)
    print(f"Wrote data/movies.csv with {len(rows)} movies")


if __name__ == "__main__":
    main()
