# Skill: propose one try as a testable hypothesis

1. **Start from the evidence you have.** Read the logbook and the last analysis first. State a number only if you read it there or in a tool result.
2. **Consider 2–3 candidate changes**, then pick one. Weigh the expected gain, the risk of making another score worse, and whether the result will be interpretable.
3. **Size the change to the budget.** A try is kept only if it beats the reference by the keep threshold, which is larger than the seed noise; a single setting often moves the score by less. With few tries, one setting per try can end with nothing kept. So, per try, choose between:
   - **one setting**, when you need to know its effect alone, or when it is risky;
   - **several settings that each have their own reason** (evidence or a clear mechanism) and address the error you see. Say for each what it should contribute. You give up clean attribution to gain a result that can be kept; build on it afterwards.
   Don't repeat a change that was already reverted unless you change something that explains why it could now work.
4. **Write the hypothesis as: If [change], then [effect on one score], because [mechanism].** The mechanism should connect the change to what the images and the error analysis show.
5. **Predict a size, not just a direction.** Differences within the baseline's seed noise cannot be told apart from chance, so a useful prediction is larger than that noise.
6. **Say what would prove you wrong** before the run.
7. **Cite what you used.** Every passage that helped you choose or reject an option goes into evidence: the passage id, words copied from the researcher's reply, in `supports` the setting it is about, in `expect` whether it speaks for or against and what follows for this try. Don't name a paper or passage in the hypothesis or own_reasoning without such an item; without copied words, drop the claim. Leave evidence empty only when no passage influenced the choice.
8. **Training time is fixed, not the number of epochs.** A setting that makes each step slower (a bigger architecture or encoder, larger crops) trains fewer epochs in the same minutes; a faster one trains more. The logbook shows the epochs of every try. Weigh this in the expected gain.
9. **Look at the whole menu.** The state lists the settings no try has changed yet. A setting nobody tried is not a bad setting.
10. **Budget:** every try costs one of a fixed number of GPU runs, crashed runs included. Prefer the try whose result will teach you the most, whatever the outcome.
