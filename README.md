# App Review Feature-Request Miner

Streamlit app that classifies app reviews (Bug, Feature Request, Praise, Other),
clusters requests into a ranked backlog and writes user stories, using the Groq API and pandas.

Model: openai/gpt-oss-120b for testing, openai/gpt-oss-20b for the final run
Dataset: synthetic reviews generated with generate_dataset.py (data/app_reviews.csv)
app_reviews.csv is the main sample dataset. tricky_reviews.csv is a 5-review test file I used for edge cases in the test log.

Test results, AI workflow, responsible AI checks and live link: to be added.
