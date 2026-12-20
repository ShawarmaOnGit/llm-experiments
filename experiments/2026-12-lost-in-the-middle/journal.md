### Thu Dec 18: Set up the models and prompt
- Luna needs `max_completion_tokens` and accepts temperature 0 only with `reasoning_effort="none"`. Also, 4o-mini rejects `reasoning_effort`.
- All five files (gold @ 0, 4, 9, 14, 19) held the same 2,655 questions in the same order (test_data.py).
- Decided to do signed gaps and bootstrap on whole rows for gold @ 0 and 10.

### Fri Dec 19: Run the API requests
- Replies were long, so I raised the cap to 100 tokens.
- One request hung, so I added `timeout=60` inside of `OpenAI()`.
- Kept Liu's grader even though it misses "hit points or health points" style answers.
- Full run: 6,000 rows in about 3 hours, ran sequentially

### Surprises
- After running, I found out that 34% of 4o-mini hit the cap (1,062/3000) and 2% of 6 Luna (60/3000). 4o-mini hit the cap far more often than Luna. (100 token cap)
    * 4o-mini had an average token count of 73 (almost double) vs 6 Luna of 38
    * 4o-mini is left skewed (-0.54), so most values are high (token count)
    * 6 Luna is right skewed (1.19), so most values are low   (token count)
    * This may be due to the length bias in RLHF for earlier models (**hypothesis, not tested**).
    * Note: Luna ran with `reasoning_effort="none"`. We don't know how that affects its length.

- After increasing the token cap to 300 and then 500, I found that GPT-4o Mini had a closed-book accuracy of 58.2% and GPT-6 Luna had an accuracy of 58%. I was off with GPT-6 Luna's closed-book accuracy.
    * Luna had an accuracy of 12 points less than my prediction.
    * I was wrong about how Luna would do at least as good as 4o-mini, but they're almost equivalent.
    * I thought that Luna had more and better training data, so it would memorized the questions and answers, but it had only 58% accuracy. This highlights the importance of having data and context when answering questions.