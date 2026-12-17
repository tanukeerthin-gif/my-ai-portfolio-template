# Prompt 01: <short title>

**Task:** I wanted AI to teach me french
## Weak prompt (before)
```
i want to learn french in a month
```

## Improved prompt (after)
```
ROLE: You are an experienced French tutor who teaches complete beginners in short, intensive courses.
TASK: Create a 4-week study plan that takes me from zero French to a basic conversational level (CEFR A1, moving toward A2).
CONTEXT: I am a complete beginner. My first language is english. I can study 45 minutes per day. My goal is travel. I can only use free resources and have a phone and a laptop.
INSTRUCTIONS / CONSTRAINTS:
- Split the plan into 4 weeks, each with a clear theme and a realistic daily routine.
- Include pronunciation from the first week, and speaking practice every day.
- Name 1 or 2 specific free resources per week (apps, YouTube channels, websites).
- Be honest about what I can and cannot achieve in one month.
- Do not exceed 500 words and do not invent resources that may not exist.
FORMAT / AUDIENCE / TONE: A table with one row per week (theme, daily tasks, resources, weekly goal), followed by a 3-line summary of the daily routine. Friendly and encouraging, written for a beginner with no language-learning background.
```

## Scores (1 to 5)
| Tool | Version | Relevance | Format | Tone | Accuracy |
|------|---------|-----------|--------|------|----------|
| ChatGPT | before | 3 | 4 | 4 | 4 |
| ChatGPT | after | 5 | 4 | 5 | 5 |
| Gemini | before | 4 | 4 | 4 | 4 |
| Gemini | after | 5 | 5 | 4 | 4 |
| Claude | before | 3 | 4 | 4 | 4 |
| Claude | after | 5 | 5 | 5 | 4 |
| Perplexity | before | 4 | 4 | 4 | 4 |
| Perplexity | after | 4 | 4 | 4 | 5 |

## Failure observed
The weak prompt ("i want to learn french in a month") gave the AIs no level, daily time, goal or format, so all four guessed. ChatGPT assumed 60 minutes a day, started a "30-day challenge" with a Day 1 quiz instead of a full plan, and only asked for my level, goal and time at the end. Gemini assumed 60 to 90 minutes a day, gave no week-by-week plan, leaned on paid tools (Pimsleur, Paul Noble, tutors), and suggested InnerFrench, an intermediate podcast, for a beginner. Perplexity said A1 needs 2 to 3 hours a day, then gave a 60 to 90 minute routine, and its inline citations made the answer cluttered. Claude assumed 45 to 60 minutes and gave a generic plan, asking my goal and time only at the end. The answers also had different formats and lengths, so they were hard to compare.
## Change made
I rewrote the prompt using ROLE / TASK / CONTEXT / CONSTRAINTS / FORMAT. I stated my level (zero French), 45 minutes a day, my travel goal, phone and laptop, and free resources only. I asked for a 4-week table (theme, daily tasks, resources, weekly goal), a 3-line daily routine, an honest statement of what is achievable, a 500-word limit and no invented resources.
## Result after change
Improved

## Honest conclusion
The improved prompt raised the average total score from 15.5 to 18.25 out of 20. ChatGPT (15 to 19) and Claude (15 to 19) gained the most, because their weak answers had guessed my time and goal. Gemini (16 to 18) gained less, and Perplexity (16 to 17) gained the least, because its weak answer already cited sources and set realistic expectations. All four improved answers used a similar 4-week table aimed at A1, which suggests the prompt shaped the output more than the tool did. The improvement was not perfect. ChatGPT's answer appears to exceed my 500-word limit and gave 4 routine bullets instead of 3, Gemini's week 4 is very ambitious for 45 minutes a day, Perplexity's week 2 drifted from my travel goal, and Claude's week 4 grammar line was loose. Limits of this test: one run per tool, scores are my own subjective judgement (and I scored Claude's answers myself), I did not verify every resource link, and answers vary from run to run.