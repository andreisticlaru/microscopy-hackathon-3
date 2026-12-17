# Goal
Make six cartoon images with your image generation tool that tell one story from start to finish, and save them as PNG files in the current folder. Together they show a complete beginner what a student project wants to achieve, what it changes and what it improves.

# Context
The topic: steel under an electron microscope is a patchwork of two kinds of grain. Ferrite is the soft kind (always teal). Martensite is the hard kind (always coral). The share of the hard kind decides how strong the steel is. Today a person colours the grey photo by hand to measure that share, which is slow and differs from person to person. A computer program can learn to do the colouring from photos that people already coloured. The project then asks who is best at improving that program: a human researcher, one AI helper, or a team of AI helpers. All three are scored by one judge on accuracy, time and cost.

Style: match the attached image `style-reference.png` exactly. Friendly flat cartoon, dark navy outlines, cream background, teal, coral and yellow, landscape 16:9, large simple shapes, readable from the back of a room. Put a small number badge (1 to 6) in the top left corner of each image. Use only the words given below inside each image, spelled exactly, in bold plain sans-serif. No logos, no brand names, no real people.

1. `story-1-problem.png`. A tired person at a desk colouring a large grey microscope photo by hand with a marker, a tall pile of more grey photos waiting, a clock on the wall. Title text: "Today: coloured by hand". Small text: "Slow".
2. `story-2-idea.png`. A friendly computer looking at pairs of cards: each pair is a grey photo next to its coloured version (coral islands on teal). Title text: "The idea: teach a computer". Small text: "It learns from examples".
3. `story-3-first-try.png`. The computer proudly holds up its own coloured map next to the correct answer sheet. They mostly match, but a magnifying glass shows a few small coral islands the computer missed. Title text: "First try: good, not perfect". Small text: "Small islands missed".
4. `story-4-contest.png`. Three desks side by side, each trying to improve the computer: a person, one robot, a group of three different small robots. Labels on the desks: "Human", "One AI", "AI team". Title text: "Who improves it best?".
5. `story-5-judge.png`. One judge holding a scorecard with three rows, each row an icon and a label: a target with "Accuracy", a clock with "Time", coins with "Cost". Three small podium places behind the judge, not yet filled. Title text: "One judge, three scores".
6. `story-6-goal.png`. A stack of grey photos goes into the computer and comes out instantly as coloured maps with a clear bar showing the hard share, handed to a happy engineer standing next to a car frame. Title text: "The goal: fast and reliable". Small text: "Stronger, safer steel".

# Output
- The six PNG files with exactly those names in the current folder.
- A short final message: the files made, their pixel sizes, and anything that came out wrong (misspelled text, missing number badge, wrong colours) or that you could not do.

# Boundaries
- Write only inside the current folder. Do not read or change anything outside it.
- If image generation is not available, do not draw substitutes with code. Say so and stop.
