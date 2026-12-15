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

## Who has which background
- Andrei and Daniel: final semester of the Informatics bachelor at TU Wien. They carry the heavy programming.
- David: Electrical Engineering and Computer Science, a little programming. He holds the API credits.
- Nick: management, no programming. He owns everything that is not code.

## Order that cannot change
Split file, then scoring script, then B0, then the agent loop. Andrei's first two jobs block everyone else.

## Four shares
1. Data and scoring script (Andrei). Split the 170 images into 143 train, 20 validation and 7 test and save the list in a file. Write the one script that scores every result: per-phase IoU and martensite share error. At the end, run the final test once and build the results table and the error map figures.
2. Training (Daniel). Train the common starting model B0 on the V100, three times with different seeds, so we know how much scores move by chance. Improve it by hand as track B1. Save the weights and make the notebook that runs without a paid API.
3. AI agent tracks (David). Build the loop where an LLM proposes a change, Daniel's training code runs it and Andrei's script scores it. Run B2 with one LLM and B3 with an LLM per job. Log tokens and cost per call. Make the 2 minute video.
4. Logbook and writing (Nick). One row per experiment: who or which agent, idea, source paper, change, score, GPU time, human time, LLM cost. Write the 1 to 2 page summary and the talk. Ask the organisers for the prepared split. Stop new features at Thursday 12:00.

## Two rules still to agree
- How many tries each track gets. It must be the same for B1, B2 and B3.
- What AI help Daniel may use in B1.

## Minimum scope
B0 with three seeds, then two logged experiments per track B1, B2, B3 on top of B0. Final test set touched once.

## Join at the end
All four results go through the same scoring script, into one results table, then figures, summary, video and submission.
