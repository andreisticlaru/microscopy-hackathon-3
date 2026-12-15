# Goal
Make three cartoon-style explainer images with your image generation tool and save them as PNG files in the current folder. They explain a student hackathon project to people who know nothing about it.

# Context
The project: steel seen under an electron microscope is a patchwork of two kinds of grain. Ferrite is the soft kind. Martensite is the hard kind. The share of the hard kind decides how strong the steel is. A computer program learns to colour every pixel of the grey photo as soft or hard. This is called segmentation. The challenge is a contest: one starting model is improved three ways, by a human researcher, by one AI helper, and by a team of AI helpers where each job goes to the best AI. One judge scores all three on accuracy, time and cost.

Style for all three: friendly flat cartoon, clean lines, light background, landscape 16:9, large simple shapes, readable from the back of a room. Use coral for the hard phase and teal for the soft phase in every image. Keep text inside the images to very few words, spelled exactly as given below, in plain sans-serif. No logos, no brand names, no real people.

Image 1, file `01-photo-to-number.png`: three panels left to right joined by arrows. Panel one: a grey microscope photo of steel grains, caption "Microscope photo". Panel two: the same photo coloured in, coral islands on a teal background, caption "Coloured map". Panel three: a simple bar that is about one third coral and two thirds teal, caption "35% hard".

Image 2, file `02-the-contest.png`: a race or cooking-contest scene. At the top one small robot-free machine labelled "Starting model". Three contestants below it side by side: a person at a desk labelled "Human", one friendly robot labelled "One AI", a group of three different small robots labelled "AI team". At the bottom one judge with a scorecard labelled "Same judge".

Image 3, file `03-the-loop.png`: a circular loop of four steps with arrows, showing how an AI helper works: "Read papers", "Pick one idea", "Train", "Check score", then back to the start.

# Output
- The three PNG files with exactly those names in the current folder.
- A short final message: which files you made, their pixel sizes, and anything in an image that came out wrong (for example misspelled text) or that you could not do.

# Boundaries
- Write only inside the current folder. Do not read or change anything outside it.
- No network use other than what your image tool needs.
- If image generation is not available, do not draw substitutes with code. Say so and stop.
