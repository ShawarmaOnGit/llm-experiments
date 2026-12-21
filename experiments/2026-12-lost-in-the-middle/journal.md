### Fri Dec 18: Set up the models and prompt
- Luna needs `max_completion_tokens` and accepts temperature 0 only with `reasoning_effort="none"`. Also, 4o-mini rejects `reasoning_effort`.
- All five files (gold @ 0, 4, 9, 14, 19) held the same 2,655 questions in the same order (test_data.py).
- Decided to do signed gaps and bootstrap on whole rows for gold @ 0 and 10.

### Sat Dec 19: Run the API requests
- Replies were long, so I raised the cap to 100 tokens.
- One request hung, so I added `timeout=60` inside of `OpenAI()`.
- Kept Liu's grader even though it misses "hit points or health points" style answers.
- Full run: 6,000 rows in about 3 hours, ran sequentially


### Sun Dec 20: Write conclusions about runs and do the bootstrap
- My initial predictions were that GPT-6 Luna drops at most by 10 points when gold is placed in position 1 vs 10. I was correct on this as GPT-6 Luna dropped by ~4.8 points when putting the gold at the beginning vs middle. However, I also predicted that GPT-4o Mini would drop by about 20 points, similar to the paper's GPT-3.5 Turbo. I was wrong and it looked like GPT-4o Mini only dropped by 4.8 points, so there was a large 15 point miss. 
- Furthermore, my closed-book accuracy predictions were that Luna would be at 70% and gpt-4o-mini at 60%. I was wrong for Luna, which in reality is 58.0 points and gpt-4o-mini at 58.2%. I was pretty closed to gpt-4o-mini.
- I also said that GPT-6 Luna would be clearly above GPT-4o Mini, but in reality they are a tie in closed-book (58.0 vs 58.2) and the same 4.8 points gap between the beginning and middle, so not far off. 
- **Interesting**: A 2024 small model (GPT-4o Mini) barely showed lost-in-the-middle effect that GPT-3.5 showed in 2022 (about 22 points). Luna, from 2026, shows the same small effect. Looks like the effect was kinda gone since 2024 and Luna didn't help.
    * **Update**: My confidence interval of 2 to 7 points doesn't include 0, so the effect is smaller, not gone.
- **Bootstrap Observation**:
    * 4o-mini gap: 0.048  |  95% interval [0.022, 0.074] -> On average, the gap is 4.8 points between position 0 and 9, but the true gap is somewhere between 2 and 7 points.
    * Luna gap: 0.048     |  95% interval [0.024, 0.072] -> On average, the gap is 4.8 points between position 0 and 9, but the true gap is somewhere between 2 and 7 points.
    * Difference: 0.001   |  95% interval [-0.030, 0.034] -> This came from 4o-mini - 6-Luna. If it's -3 points, that means Luna drops 3 points more than 4o-mini, and vice versa. Because 0 is inside, we can't pick one. We can say that if there is a difference, it's no bigger than about 3 points. Compared this to my prediciton, I said 4o-Mini would drop 10 points more than 6-Luna, which would be +0.1 points, which is not on the interval, so that's ruled out.
- **Graph Observation**:
    * I notice that both models' accuracy decline to the 15th document and then a small rise for 4o-mini at the 20th within the noise.

### Surprises
- After running (Capped at 100 tokens at first run), I found out that 34% of 4o-mini hit the cap (1,062/3000) and 2% of 6 Luna (60/3000). 4o-mini hit the cap far more often than Luna. (100 token cap)
    * 4o-mini had an average token count of 73 (almost double) vs 6 Luna of 38
    * 4o-mini is left skewed (-0.54), so most values are high (token count)
    * 6 Luna is right skewed (1.19), so most values are low   (token count)
    * This may be due to the length bias in RLHF for earlier models (**hypothesis, not tested**).
    * Note: Luna ran with `reasoning_effort="none"`. We don't know how that affects its length.

- After increasing the token cap to 300 and then 500, I found that GPT-4o Mini had a closed-book accuracy of 58.2% and GPT-6 Luna had an accuracy of 58%. I was off with GPT-6 Luna's closed-book accuracy.
    * Luna had an accuracy of 12 points less than my prediction.
    * I was wrong about how Luna would do at least as good as 4o-mini, but they're almost equivalent.
    * I thought that Luna had more and better training data, so it would memorized the questions and answers, but it had only 58% accuracy. This highlights the importance of having data and context when answering questions.


