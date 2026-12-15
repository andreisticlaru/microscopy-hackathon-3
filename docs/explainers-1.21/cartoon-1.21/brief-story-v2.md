# Goal
Redraw six existing cartoon images with your image generation tool so they use a new colour scheme and two small fixes. Save the new ones in the current folder as `story-1-problem.png`, `story-2-idea.png`, `story-3-first-try.png`, `story-4-contest.png`, `story-5-judge.png`, `story-6-goal.png`.

# Context
The current folder holds the six old images as `old-story-1-...png` to `old-story-6-...png`, and `original-brief.md`, the brief they were made from. Look at each old image and read the original brief first.
Keep for every image: the same scene, the same layout, the same words spelled exactly as in the old image, the same flat cartoon style with dark navy outlines on a cream background, landscape 16:9.

Change 1, colours. Every coloured steel map must use only these three colours, taken from the scientific paper: the background phase (ferrite, soft) is deep violet-blue #3E26A8, the islands (martensite, hard) are teal #14BEB8, tiny damage dots are bright yellow #F9FB15. Remove coral and the old teal-for-background from all steel maps. If an old image has a colour legend, update it to match: violet-blue means soft, teal means hard.
Change 2, image 3 only. Add two small labels so nobody confuses the two maps: "Computer's try" on the computer's map and "Correct answer" on the answer sheet.
Change 3, image 4 only. Add the label "B0 starting model" on the starting model.
Add no other words.

# Output
- The six PNG files with exactly the names above, in the current folder. Do not delete the old files.
- A short final message: per image, the pixel size and anything that came out wrong (misspelling, missing or extra words, an old colour left on a steel map). Be strict, and regenerate an image once if it breaks a rule.

# Boundaries
- Write only inside the current folder. Do not read or change anything outside it.
- If image generation is not available, do not draw substitutes with code. Say so and stop.
