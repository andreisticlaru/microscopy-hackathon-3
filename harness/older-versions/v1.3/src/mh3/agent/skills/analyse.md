# Skill: analyse a finished try

Code has already computed the scores, the differences to the reference and the per-image checks. Your job is to interpret them.

1. **Numbers first.** Every observation names the score and the value it rests on. Don't restate the scores without saying what they mean.
2. **Separate failure from error.** A crashed or timed-out run says something about execution, not about segmentation.
3. **Use the noise.** A difference inside the baseline's seed noise is "no measurable effect", whatever its sign.
4. **Check the training time.** Compare the try's epochs with the reference's. Fewer epochs (a slower setting) can explain a loss without the setting being worse in itself.
5. **Look where the errors are:** at phase boundaries or inside regions, in small regions, in images with much or little of a phase. Say which pattern changed.
6. **Rank candidate causes,** each with the evidence for it and against it. A confident wrong cause is worse than a ranked list.
7. **End with one question** the next try should answer.
