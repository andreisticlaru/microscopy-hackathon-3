# Astra vs Gemini on the paper, 15 Dec 2026

Same ten questions (`questions.md`), same two files: the paper text and an image of page 8 (Figures 9 to 11).
Graded by Claude against a key Claude had checked by reading the text and the figure itself.

| # | Question | Key | Astra | Gemini |
|---|---|---|---|---|
| 1 | Images and split | 171, 131/33/7 | right | right |
| 2 | Etching, brighter phase | 1% Nital 10 s, martensite | right | right |
| 3 | Why not EBSD | BCC and BCT too close, worse after strain | right | right, adds that EBSD is slow for large areas |
| 4 | Left unlabelled | thin islands, OPS particles, OPS read as martensite | right | right |
| 5 | Fig 10 Dice | 95.8, 90.3, 62.6 | right | right |
| 6 | Fig 10 red box | fixed validation, Dice+CE | right | right |
| 7 | Fig 10 best test Dice | additional augmentation, about 87 | right | right, notes the typo in the figure |
| 8 | Fig 11 martensite as ferrite | 20.3, then 12.0 | right | right |
| 9 | Fig 9 deepest level | 480 x 4 x 4 | right | right |
| 10 | Why mean Dice is low | damage class at 62.6 | right | right, adds damage accuracy 99.9 |

Score: Astra 10 of 10, Gemini 10 of 10.

Differences seen: Astra answered in 29 seconds and was shorter. Gemini gave more supporting detail. Gemini's time was not measured.

Limits: one paper, one page image, ten questions, one run each, and the grader is a third AI. The test was too easy to separate the two. Gemini's answers are in the session log only, Astra's in `astra-answers.md`.
