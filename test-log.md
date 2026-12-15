# Test Log: App Review Feature-Request Miner

Model used: openai/gpt-oss-20b (via Groq API)
Dataset: data/app_reviews.csv (155 synthetic reviews)

## Round 1: original prompt

| # | Test input | Expected result | Actual result | Pass/Fail |
|---|-----------|-----------------|---------------|-----------|
| 1 | Upload valid app_reviews.csv | Preview table and averages shown | Everything shown correctly | Pass |
| 2 | Upload CSV with the `device` column removed | Error: "Missing columns: device" | Red error shown: "Wrong file format. Missing columns: device"| Pass |
| 3 | Upload a completely empty .csv file | Error saying file is empty | Red error shown: "This file is empty. Please upload a CSV with review data." | Pass |
| 4 | Average stars by version | 3.4.1 has the lowest average | 3.4.1 lowest at 2.3 (3.2.0 highest) | Pass |
| 5 | A clear bug review ("App crashes every time I open it.") | Bug | Bug review is clear | Pass |
| 6 | A clear feature request ("Please add a dark mode.") | Feature Request | Feature request is correct | Pass |
| 7 | A praise review ("Love this app, works great!") | Praise | Review is shown in Praise | Pass |
| 8 | A question ("Is there a web version of this app?") | Other | Labelled Other | Pass |
| 9 | Edge case: two features ("Great app but I want dark mode and also offline access.") | Feature Request | Labelled feature request | Pass |
| 10 | Edge case: Spanish review ("Me encanta la app, pero necesito el modo oscuro.") | Feature Request | Labelled feature request | Pass |
| 11 | Edge case: Hindi review | Feature Request | Labelled Feature Request | Pass |
| 12 | Review that starts with "@username:" | Username removed before the AI sees it | Username was removed successfully | Pass |
| 13 | Run with GROQ_API_KEY missing | Clear error message, no crash | Clear error message | Pass |

## Observations

I ran the classifier on all 155 reviews. It gave 50 Bug, 63 Feature Request, 32 Praise and 10 Other.
All labels look right. The clear bug and praise reviews were all correct.

The review asking for two features (dark mode and offline access) was labelled Feature Request. This was fine.
The Spanish review was labelled Feature Request and the Hindi review was labelled Feature Request.
Something that surprised me: Nothing was unclassified.

The @usernames were removed from the text before sending, and I checked this in the clean_text column.
When I removed the API key, the app showed a clear error instead of crashing.

But in Round 1, T002 ("Would be nice if it didn't drain my battery.") was labelled Feature Request, but it is really a battery problem, so I expected Bug.
But T002 is arguable, since "would be nice if" does sound like a request.

Hit the Groq free-tier rate limit (10 requests per minute) when generating user stories. Fixed by adding a wait and retry.


## Round 2: after ONE prompt change

**What I changed:**
I added one rule to classify_prompt.txt saying that if a user describes an existing problem, it should be a Bug even if the wording is polite like "would be nice if it didn't...".

**Why:**
In Round 1, T002 ("Would be nice if it didn't drain my battery.") was labelled Feature Request, but it is really a battery problem, so I expected Bug.

| # | Test input | Round 1 result | Round 2 result | Better / Same / Worse |
|---|-----------|----------------|----------------|-----------------------|
| 14 | T001 praise + crash | Bug | Bug | Same |
| 15 | T002 battery review | Feature Request | Bug | Better |
| 16 | T003 doubtful bug report | Bug | Bug | Same |
| 17 | T004 sarcasm | Bug | Bug | Same |
| 18 | T005 export question | Feature Request | Feature Request | Same |
| - | Main dataset counts | [50 / 63 / 32 / 10] | [50 / 63 / 33 / 9] | Better |

**Honest conclusion:** 
T002 changed after the change in one prompt. While testing the count once went to [50 / 65 / 32 / 8 ] in between and came to [50 / 63 / 33 / 9] in the end.
I don't think anything got worse.