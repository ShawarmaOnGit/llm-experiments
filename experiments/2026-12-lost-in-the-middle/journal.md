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
    * Most of the drop is done by the 10th document (4o-mini 76.4% → 71.6%, Luna 75.8% → 71.0%). From the 10th to the 15th it's only 1.4 points for 4o-mini and 0.6 for Luna, which is flat within the noise. 4o-mini edges back up at the 20th (72.2%) and Luna stays flat (70.6%), so it's mostly a "first is best" pattern, not a U-shape.


### Mon Dec 21: Poke 1 - Rescore using the paper's rule (first line)
- Today, I rescored using the paper's rule of looking for the answer only in the first line rather than the full text and at 100 tokens. I predicted that the gap would increase to about 10 points, specifically gpt-4o Mini to have the biggest change since it's more verbose in general and so we end up not looking at the later parts which could have the answer.
- Result: The 100 token first line gaps for the 2 models were 5.2 and 5.0 points (4o-mini and Luna, respectively). I missed it by 5 points.
- For 4o-mini, we can conclude that first line grading takes away more correct answers at 1st position than at 10th position, but the lost in the middle effect is still there regardless.

### Tues Dec 22: Poke 2 - Fake-answer swap
- We know that during the closed book test, no documents were sent so that was purely from memory. The question now is with the documents, the model has access to its memory and documents, so does it still use the documents or answer from memory? The best way to test this is to make the document and memory disagree and then see which one the answer matches. 


### Surprises
- After running (Capped at 100 tokens at first run), I found out that 34% of 4o-mini hit the cap (1,013/3000) and 2% of 6 Luna (49/3000), 1,062 rows in total. 4o-mini hit the cap far more often than Luna. (100 token cap)
    * On the final data (500 token cap, nothing hits it), 4o-mini averaged 96.7 tokens (median 77) vs 6 Luna 37.9 (median 33), so about 2.5x longer
    * Both are right skewed (4o-mini +1.96, Luna +1.49): most replies are short with a long tail of long ones
    * The earlier numbers (mean 73, 4o-mini left skewed at -0.54) came from the 100 token run, where a third of 4o-mini's replies were cut off at 100, so they were an artifact of the cap
    * This may be due to the length bias in RLHF for earlier models (**hypothesis, not tested**).
    * Note: Luna ran with `reasoning_effort="none"`. We don't know how that affects its length.

- After increasing the token cap to 300 and then 500, I found that GPT-4o Mini had a closed-book accuracy of 58.2% and GPT-6 Luna had an accuracy of 58%. I was off with GPT-6 Luna's closed-book accuracy.
    * Luna had an accuracy of 12 points less than my prediction.
    * I was wrong about how Luna would do at least as good as 4o-mini, but they're almost equivalent.
    * I thought that Luna had more and better training data, so it would memorized the questions and answers, but it had only 58% accuracy. This highlights the importance of having data and context when answering questions.

- After rescoring using the paper's rule (first line), 4o-mini's gap shrank under first-line grading. This is because the accuracy for first position decreased more than the accuracy for the 10th position. It's like a staircase if the higher person went down more than the lower person going down, then overall their gap is closer. So, we can conclude that first line grading takes away more correct answers from 1st position than 10th position, hence the smaller gap.