# Proposed work split for challenge 1.21 (draft, names not yet agreed)

Team of four: David (lead), Andrei, Daniel, Nick. All four are in one room on Tuesday evening 15 Dec.
Andrei leaves after that and is online only on Wed 16 and Thu 17. Wednesday is hard for almost everyone.
So the split is by whole share, not by day.

## Hard dates (Vienna time)
- Wed 16 Dec 23:59: David books the presentation slot in TUWEL.
- Thu 17 Dec 12:00: code frozen.
- Thu 17 Dec 15:00 to 18:00: local presentation.
- Fri 18 Dec 05:59: submission closes (2 minute video, 1 to 2 page summary, GitHub link, everything open).

## Compute and data
- One Tesla V100 32 GB on a shared JupyterHub. Laptops are CPU only. David has no hub access yet.
- Raw public data: 164 training and 7 test image and mask pairs. The challenge names a prepared split of 143 train, 20 validation, 7 internal test. Which 20 are validation is not known to us, and the prepared subset is not public.
- 250 USD of Claude API credits for the agent tracks.

## Three agreements, made before anyone starts
1. Same folders and file names.
2. Same judge: one script, a folder of predicted maps in, one scores file out. Every number in the project comes from it.
3. Same logbook: one row per experiment (who or which agent, idea, source, change, score, GPU time, human time, LLM tokens and cost).

## Four shares
1. Data and judge (suggested: Andrei, fully online). Sort the data into train, validation and test, check for leaks, write the judge script, later the results table and figures.
2. First model and human track (suggested: Daniel, he set up the GPU hub). Build the common starting model B0, then improve it by hand as track B1, and write the limits section.
3. AI agent loop (suggested: Nick). Build the loop where one LLM plans, runs, checks and repeats as track B2, and make the 2 minute video.
4. AI team and the story (suggested: David). Track B3, which reuses the loop of share 3 but picks an LLM per job, the AI-use log, the plain explanation of the steel, and the written summary.

## Minimum scope
Two logged experiments per track B1, B2, B3 on top of B0. Final test set touched once.

## Join at the end
All four results go through the same judge, into one results table, then figures, summary, video and submission.
