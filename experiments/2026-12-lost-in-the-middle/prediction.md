**Prediction:** I'm testing whether a model's answer accuracy depends on where the right document sits in the prompt. My prediction with 2026 models is that performance is still highest when relevant information is at the beginning or end of the prompt. However, I don't think accuracy would drop by up to 20 points when the relevant information is in the middle like Liu's GPT-3.5 Turbo from 1st document to 10th document (-20 points). I believe that in my experiment with the newer GPT-6 Luna model, accuracy drops by at most 10 points when document position goes from 1st to 10th position compared to the older GPT-4o Mini model which would drop by about 20 points similar to Liu's GPT-3.5 Turbo experiment.

**Why:** There is a significant change in training method for modern day LLMs. For example, in earlier models, training data wasn't that big and the correct answers were usually in the intro or conclusions and so models developed this bias from the training data. In the modern day, models are penalized if they can't find the correct answer that is buried in the middle during the needle in a haystack tests. However, humans tend to put the correct and relevant answers in the intro and conclusions in most cases, so even modern day LLMs carry this slight bias.

**I'm wrong if:** the data shows that the 2026 model drops by more than 10 points in the 10th document compared to the first document. Furthermore, if GPT-4o Mini also drops by at most 10 points, then that could mean there was a major shift in training data in 2024 and more investigation would have to be done to find out why there's a change like this in the first place.

## Addendum: closed-book baseline (written Fri Dec 18, before any model call)

**Prediction:** Closed-book accuracy (no documents) on the 500 questions:
Luna 70%, gpt-4o-mini 60%.

**Why:** I believe that Luna has compressed the underlying facts of the questions in its weights from its training, so it should get a higher baseline accuracy around 70%. Meanwhile GPT-4o Mini is a smaller model, so its weights may not have the underlying facts like Luna does, so it'll underform than Luna.

**I'm wrong if:** Luna's closed-book accuracy is outside [65, 75] points, or 4o-mini's closed-book accuracy is outside [55, 65], or if mini does better than Luna for some reason. Still not sure what to do if they both are the same at certain points.

## Pokes
### Poke 1: Rescore - Does the 5-point drop survive Liu's real grading rule (first line only)?
**Prediction:** I think that by going with Liu's grading rule, there will be a bigger drop in the gap, about 10 points. More specifically, I expect gpt-4o Mini to have the biggest change since it's more verbose in general and so we end up not looking at the later parts which could have the answer. 
**Note:** Another AI already ran this and rescored this. I didn't read its answers closely.

**Why:** Since we're looking at only the first lines, we are ignoring the fact that the correct answer could be in the later lines as well, given that older models like gpt-4o mini are verbose. This will result in a clear accuracy drop.

**I'm wrong if:** If the drop is greater than 10% or if it's less than a 5-point drop. If it's less than a 5-point drop, it would mean that this does better than the more stricter check I have which checks the full response for the answer.

### Poke 2: Fake-answer swap
**Prediction:** For document alone, I think that the model will follow the document more than its memory, more specifically 60% of the time for 4o-mini and 55% of the time for Luna. At the 10th position, the fake-answer share will be 10 points lower than at the 1st for 4o-mini and 5 points lower for Luna.

**Why:** The older models may not check their answers more and go with the users more often.

**I'm wrong if:** The documents follows its memory more often.