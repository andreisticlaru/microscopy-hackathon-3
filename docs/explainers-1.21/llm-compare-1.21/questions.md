# Goal
Answer ten questions about a scientific paper. This is a reading and figure-analysis test. Accuracy matters more than length.

# Context
Two files are in the folder `input`:
- `paper.txt`: the text of the paper. Figures are not in the text.
- `page8.png`: an image of page 8 of the paper, with Figures 9, 10 and 11.

# Output
Reply with a numbered list, 1 to 10. Each answer at most two sentences. If something cannot be read or is not in the files, write "cannot tell". Do not guess.

From the text:
1. How many labelled images are there, and how are they split into training, validation and test?
2. How were the samples etched, and which phase appears brighter in the SEM images as a result?
3. Why do the authors not use EBSD to separate the two phases in this steel?
4. Which features did the authors deliberately leave unlabelled, and what does the network do with one of them?
From the image only:
5. In the table inside Figure 10, what are the Dice scores for ferrite, martensite and damage site?
6. In Figure 10, which package of experiments is marked with the red box?
7. In Figure 10, which package has the highest test-set mean Dice score, and roughly what value?
8. In Figure 11, what share of actual martensite is predicted as ferrite by the GAN, and by the DB-GAN ensemble?
9. In Figure 9, what is the feature map size at the deepest level of the U-Net?
Reasoning:
10. The mean Dice of all classes is far below the ferrite and martensite Dice. Using the figure, explain why in one sentence, and say what that means for a team that scores only ferrite and martensite.

# Boundaries
Use only the two files. Do not use the network. Do not write or change any file.
