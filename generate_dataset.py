import random
import pandas as pd

random.seed(42)  # same random numbers every run, so results are repeatable

versions = ["3.2.0", "3.3.0", "3.4.0", "3.4.1"]
devices = ["Android", "iOS"]
fake_users = ["@john_doe", "@priya_k", "@mike22", "@sarah_m", "@ravi_t", "@anna_b"]

# Each topic has a few different ways a user might say it
bugs = [
    ["App crashes every time I open it.", "Keeps crashing on startup, please fix.", "It crashes when I open my profile."],
    ["Login fails with an error even with the right password.", "Cannot log in since the last update.", "Login screen just keeps loading forever."],
    ["Sync is broken, my data does not update across devices.", "My changes never sync to the other phone.", "Data sync stopped working."],
    ["Battery drain is terrible since the update.", "This app eats my battery in an hour.", "Phone gets hot and battery dies fast."],
    ["Payment keeps failing at checkout.", "I was charged but the payment shows failed.", "Cannot complete payment, error every time."],
    ["App is very slow to load.", "Takes forever to open any screen.", "So laggy, screens freeze for seconds."],
]

features = [
    ["Please add a dark mode.", "Need dark theme, the white screen hurts my eyes at night.", "Dark mode please!"],
    ["Add an offline mode so I can use it without internet.", "Would love offline access when I travel.", "Please let me use the app offline."],
    ["I wish I could export my data to PDF.", "Add PDF export for reports please.", "Need a way to download my data as a PDF."],
    ["Please add a home screen widget.", "A widget would be so useful.", "Add a widget for quick access."],
    ["Add fingerprint or face login.", "Want biometric login instead of typing a password.", "Please support Face ID and fingerprint unlock."],
    ["Let me control which notifications I get.", "Too many notifications, add notification settings.", "Need an option to turn off marketing notifications."],
]

praise = [
    "Love this app, works great!", "Best app I have used this year.", "Clean design and very easy to use.",
    "Fantastic, does everything I need.", "Great app, highly recommend.", "Super smooth and helpful, thank you!",
]

other = [
    "How do I change my email address?", "Is there a web version of this app?",
    "Installed it yesterday, still exploring.", "What is the difference between free and premium?", "Okay app.",
]

rows = []

def add_review(text, stars):
    rows.append({
        "app_version": random.choices(versions, weights=[1, 2, 3, 3])[0],
        "stars": stars,
        "review_date": f"2026-{random.randint(1, 11):02d}-{random.randint(1, 28):02d}",
        "review_text": text,
        "device": random.choice(devices),
    })

for _ in range(50):   # bugs
    add_review(random.choice(random.choice(bugs)), random.choice([1, 1, 2, 2, 3]))
for _ in range(60):   # feature requests
    add_review(random.choice(random.choice(features)), random.choice([3, 3, 4, 4, 5]))
for _ in range(32):   # praise
    add_review(random.choice(praise), random.choice([4, 5, 5]))
for _ in range(10):   # other
    add_review(random.choice(other), 3)

# Edge cases required by the assignment
add_review("Great app but I want dark mode and also offline access.", 4)       # two features
add_review("Me encanta la app, pero necesito el modo oscuro.", 4)             # Spanish
add_review("ऐप अच्छा है लेकिन ऑफलाइन मोड चाहिए।", 4)                        # Hindi

df = pd.DataFrame(rows)

# Make newer version 3.4.1 look worse, so the average-stars comparison is interesting
mask = (df["app_version"] == "3.4.1") & (df["stars"] > 1)
df.loc[mask & (pd.Series(random.choices([True, False], k=len(df))) ), "stars"] -= 1

# Add fake usernames to about 15% of reviews (we will remove them later)
for i in df.sample(frac=0.15, random_state=1).index:
    df.loc[i, "review_text"] = f"{random.choice(fake_users)}: " + df.loc[i, "review_text"]

df = df.sample(frac=1, random_state=7).reset_index(drop=True)   # shuffle
df.insert(0, "review_id", [f"R{n:03d}" for n in range(1, len(df) + 1)])

df.to_csv("data/app_reviews.csv", index=False)
print("Saved", len(df), "reviews")
print(df.head())