# Goal
Act as a critical second reader. Read the paper text and challenge another assistant's first reading of it. Find what that reading missed, got wrong or judged too confidently, as far as it matters for a student team doing the hackathon task in the proposal.

# Context
Files in the folder `input`:
- `paper.txt`: text extracted from the paper (Medghalchi et al., "Automated Segmentation of Large Image Datasets using Artificial Intelligence for Microstructure Characterisation, Damage Analysis and High-Throughput Modelling Input"). Figures and the numbers inside figures are NOT in the text.
- `proposal.md`: the hackathon challenge the team is doing (compare a baseline B0, a human-led track B1, a single-LLM agent B2 and a task-dependent multi-LLM agent B3 on phase segmentation of this dataset).
- `first-reading.md`: 13 numbered claims from the first reading.
The team are beginners in steel metallurgy and machine learning. They have about two days, one V100 GPU and 170 image and mask pairs.

# Output
Reply in plain markdown, at most 700 words, with these sections:
1. Verdict on each of the 13 claims: "supported", "partly", "wrong" or "cannot tell from the text", each with one line and a short quote or page marker from `paper.txt` when you correct something.
2. Missed: up to 6 points in the paper that the first reading left out and that matter for the hackathon task.
3. Judged wrongly or too confidently: where the first reading overreaches.
4. Conflicts between the paper and the proposal that the team must resolve (for example classes, split, metrics).
5. Three concrete experiment ideas the paper itself suggests for improving segmentation, each with the passage it comes from.
6. What you could not check.
Do not flatter the first reading. Disagree where the text supports it. Do not invent numbers that are not in the files.

# Boundaries
Read only the files in `input`. Do not write or change any file. Do not use the network.
