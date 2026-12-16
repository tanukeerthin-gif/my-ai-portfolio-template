import json
import os
import re
import time

from dotenv import load_dotenv
from groq import Groq
import pandas as pd
import streamlit as st

REQUIRED_COLUMNS = ["review_id", "app_version", "stars", "review_date", "review_text", "device"]

st.set_page_config(page_title="App Review Feature-Request Miner", layout="wide")
st.title("App Review Feature-Request Miner")
st.write("Upload your app reviews CSV to find bugs, feature requests and a ranked backlog.")

uploaded = st.file_uploader("Upload app_reviews.csv", type="csv")

if uploaded is None:
    st.info("Please upload a CSV file to begin.")
    st.stop()          # nothing below runs until a file is uploaded

# --- Read the file safely ---
try:
    df = pd.read_csv(uploaded)
except pd.errors.EmptyDataError:
    st.error("This file is empty. Please upload a CSV with review data.")
    st.stop()
except Exception as e:
    st.error(f"Could not read this file as a CSV. Details: {e}")
    st.stop()

# --- Validate ---
if df.empty:
    st.error("The file has column headings but no reviews.")
    st.stop()

missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
if missing:
    st.error(f"Wrong file format. Missing columns: {', '.join(missing)}")
    st.stop()

df["stars"] = pd.to_numeric(df["stars"], errors="coerce")   # turn text like "five" into blank
bad_stars = df["stars"].isna().sum()
if bad_stars > 0:
    st.warning(f"{bad_stars} rows have an invalid star rating and are ignored in averages.")

st.success(f"Loaded {len(df)} reviews.")

# --- Preview ---
st.subheader("Data preview")
st.dataframe(df)

# --- Average stars per version (pandas does the math) ---
st.subheader("Average stars by app version")
avg = (
    df.groupby("app_version")["stars"]
    .agg(avg_stars="mean", review_count="count")
    .round(2)
    .reset_index()
)
st.dataframe(avg)
st.bar_chart(avg.set_index("app_version")["avg_stars"])
# ============ AI SECTION ============
load_dotenv()
MODEL = "openai/gpt-oss-20b"
LABELS = ["Bug", "Feature Request", "Praise", "Other"]
BATCH_SIZE = 40

with open("prompts/classify_prompt.txt", encoding="utf-8") as f:
    CLASSIFY_PROMPT = f.read()


def get_api_key():
    try:
        return st.secrets["GROQ_API_KEY"]      # used when deployed
    except Exception:
        return os.getenv("GROQ_API_KEY")        # used on your laptop (.env)


def remove_usernames(text):
    return re.sub(r"@\w+:?\s*", "", str(text)).strip()


def classify_batch(client, batch):
    """Send one batch to the AI. Returns {review_id: label}."""
    payload = [{"id": row.review_id, "text": row.clean_text} for row in batch.itertuples()]
    valid_ids = set(batch["review_id"])
    last_error = None
    for attempt in range(2):                    
        try:
            response = client.chat.completions.create(
                model=MODEL,
                temperature=0,
                reasoning_effort="low",
                max_completion_tokens=4000,
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": CLASSIFY_PROMPT},
                    {"role": "user", "content": json.dumps(payload, ensure_ascii=False)},
                ],
            )
            data = json.loads(response.choices[0].message.content)
            labels = {}
            for item in data["results"]:
                if item.get("label") in LABELS and item.get("id") in valid_ids:
                    labels[item["id"]] = item["label"]
            return labels
        except Exception as e:
            last_error = e
            time.sleep(20)
    raise RuntimeError(f"The AI request failed after 2 tries: {last_error}")


st.header("1. Classify reviews with AI")

if st.button("Classify all reviews"):
    api_key = get_api_key()
    if not api_key:
        st.error("No GROQ_API_KEY found. Add it to your .env file (or Streamlit secrets).")
        st.stop()
    client = Groq(api_key=api_key)

    work = df.copy()
    work["clean_text"] = work["review_text"].apply(remove_usernames)

    all_labels = {}
    progress = st.progress(0, text="Classifying...")
    for start in range(0, len(work), BATCH_SIZE):
        batch = work.iloc[start:start + BATCH_SIZE]
        try:
            all_labels.update(classify_batch(client, batch))
            time.sleep(20)
        except RuntimeError as e:
            st.error(str(e))
            st.stop()
        progress.progress(min((start + BATCH_SIZE) / len(work), 1.0), text="Classifying...")
    progress.empty()

    work["label"] = work["review_id"].map(all_labels).fillna("Unclassified")
    st.session_state["classified"] = work      # remember it between reruns

if "classified" in st.session_state:
    classified = st.session_state["classified"]

    unclassified = (classified["label"] == "Unclassified").sum()
    if unclassified > 0:
        st.warning(f"{unclassified} reviews could not be classified by the AI.")

    counts = classified["label"].value_counts().reset_index()
    counts.columns = ["label", "review_count"]
    st.dataframe(counts)
    st.dataframe(classified[["review_id", "stars", "label", "clean_text"]])
    # ============ CLUSTERING SECTION ============
with open("prompts/cluster_prompt.txt", encoding="utf-8") as f:
    CLUSTER_PROMPT = f.read()


def cluster_reviews(client, subset, kind):
    """Ask the AI to group reviews. Returns {review_id: cluster_title}."""
    payload = [{"id": row.review_id, "text": row.clean_text} for row in subset.itertuples()]
    valid_ids = set(subset["review_id"])
    prompt = CLUSTER_PROMPT.replace("{kind}", kind)
    last_error = None
    for attempt in range(2):
        try:
            response = client.chat.completions.create(
                model=MODEL,
                temperature=0,
                reasoning_effort="low",
                max_completion_tokens=4000,
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": prompt},
                    {"role": "user", "content": json.dumps(payload, ensure_ascii=False)},
                ],
            )
            data = json.loads(response.choices[0].message.content)
            assigned = {}
            for cluster in data["clusters"]:
                title = str(cluster["title"]).strip()
                for rid in cluster["review_ids"]:
                    if rid in valid_ids and rid not in assigned:   # ignore fake or duplicate ids
                        assigned[rid] = title
            return assigned
        except Exception as e:
            last_error = e
            time.sleep(20)
    raise RuntimeError(f"The AI clustering request failed after 2 tries: {last_error}")


def build_backlog(clustered):
    """All numbers here are calculated by pandas, not by the AI."""
    rows = []
    for (title, kind), group in clustered.groupby(["cluster_title", "label"]):
        versions = group["app_version"].value_counts().sort_index()
        rows.append({
            "backlog_item": title,
            "type": kind,
            "request_count": len(group),
            "avg_stars": round(group["stars"].mean(), 2),
            "android": int((group["device"] == "Android").sum()),
            "ios": int((group["device"] == "iOS").sum()),
            "version_split": ", ".join(f"{v}: {n}" for v, n in versions.items()),
            "review_ids": ", ".join(group["review_id"]),
        })
    backlog = pd.DataFrame(rows)
    return backlog.sort_values("request_count", ascending=False).reset_index(drop=True)


st.header("2. Build the backlog")

if "classified" not in st.session_state:
    st.info("Classify the reviews first.")
else:
    if st.button("Cluster requests into backlog items"):
        client = Groq(api_key=get_api_key())
        classified = st.session_state["classified"].copy()
        classified["cluster_title"] = None

        for kind in ["Bug", "Feature Request"]:
            subset = classified[classified["label"] == kind]
            if subset.empty:
                continue
            try:
                assigned = cluster_reviews(client, subset, kind)
                time.sleep(20)
            except RuntimeError as e:
                st.error(str(e))
                st.stop()
            classified.loc[subset.index, "cluster_title"] = subset["review_id"].map(assigned)

        clustered = classified[classified["label"].isin(["Bug", "Feature Request"])].copy()
        clustered["cluster_title"] = clustered["cluster_title"].fillna("Unclustered")
        st.session_state["clustered"] = clustered
        st.session_state["backlog"] = build_backlog(clustered)

if "backlog" in st.session_state:
    clustered = st.session_state["clustered"]
    backlog = st.session_state["backlog"]

    if backlog.empty:
        st.warning("No bugs or feature requests were found, so there is no backlog.")
    else:
        # The critical rule: the counts must add up to the reviews we really have
        if backlog["request_count"].sum() == len(clustered):
            st.success(f"Count check passed: {len(clustered)} reviews are spread across {len(backlog)} backlog items.")
        else:
            st.error("Count check FAILED: the backlog counts do not match the number of reviews.")

        if (clustered["cluster_title"] == "Unclustered").any():
            st.warning(f"{(clustered['cluster_title'] == 'Unclustered').sum()} reviews were not placed in any cluster by the AI.")

        st.subheader("Backlog (ranked by request count)")
        st.dataframe(backlog)

        st.subheader("Inspect a backlog item")
        choice = st.selectbox("Pick an item to see its reviews", backlog["backlog_item"].unique())
        st.dataframe(
            clustered[clustered["cluster_title"] == choice][
                ["review_id", "stars", "app_version", "device", "clean_text"]
            ]
        )
        # ============ USER STORIES + DOWNLOAD SECTION ============
with open("prompts/user_story_prompt.txt", encoding="utf-8") as f:
    STORY_PROMPT = f.read()


def write_story(client, title, kind, sample_texts):
    """Returns (user_story, acceptance_criteria_list)."""
    payload = {"backlog_item": title, "type": kind, "example_reviews": sample_texts}
    last_error = None
    for attempt in range(2):
        try:
            response = client.chat.completions.create(
                model=MODEL,
                temperature=0,
                reasoning_effort="low",
                max_completion_tokens=4000,
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": STORY_PROMPT},
                    {"role": "user", "content": json.dumps(payload, ensure_ascii=False)},
                ],
            )
            data = json.loads(response.choices[0].message.content)
            story = str(data["user_story"]).strip()
            criteria = [str(c).strip() for c in data.get("acceptance_criteria", [])]
            if not story.lower().startswith("as a"):
                raise ValueError("The story does not start with 'As a'")
            return story, criteria
        except Exception as e:
            last_error = e
            time.sleep(20)
    raise RuntimeError(f"Could not write a valid user story for '{title}': {last_error}")


st.header("3. User stories and download")

if "backlog" not in st.session_state:
    st.info("Build the backlog first.")
else:
    backlog = st.session_state["backlog"]
    clustered = st.session_state["clustered"]

    if backlog.empty:
        st.warning("The backlog is empty, so there is nothing to write stories for.")
    else:
        if st.button("Write user stories for the top 5 items"):
            client = Groq(api_key=get_api_key())
            top5 = backlog[backlog["backlog_item"] != "Unclustered"].head(5)
            stories = {}
            for _, row in top5.iterrows():
                mask = (clustered["cluster_title"] == row["backlog_item"]) & (clustered["label"] == row["type"])
                samples = clustered.loc[mask, "clean_text"].head(5).tolist()
                try:
                    stories[(row["backlog_item"], row["type"])] = write_story(
                        client, row["backlog_item"], row["type"], samples
                    )
                except RuntimeError as e:
                    st.error(str(e))
                    st.stop()
            st.session_state["stories"] = stories

        stories = st.session_state.get("stories", {})
        for (title, kind), (story, criteria) in stories.items():
            count = int(backlog[(backlog["backlog_item"] == title) & (backlog["type"] == kind)]["request_count"].iloc[0])
            with st.expander(f"{title} ({kind}, {count} requests)", expanded=True):
                st.write(story)
                for c in criteria:
                    st.write(f"- {c}")

        # CSV export: all numbers come from the pandas backlog table
        export = backlog.copy()
        export["user_story"] = [
            stories[(t, k)][0] if (t, k) in stories else ""
            for t, k in zip(export["backlog_item"], export["type"])
        ]
        st.download_button(
            "Download backlog as CSV",
            data=export.to_csv(index=False).encode("utf-8-sig"),
            file_name="backlog.csv",
            mime="text/csv",
        )