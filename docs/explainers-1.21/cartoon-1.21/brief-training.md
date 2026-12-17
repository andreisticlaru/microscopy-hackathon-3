# Goal
Make five cartoon images with your image generation tool that explain, to a complete beginner, how a computer model is trained to colour microscope photos of steel. Save them as PNG files in the current folder.

# Context
A "model" is a program with millions of adjustable dials. Training means: show it a grey photo, let it guess the colouring, compare the guess with a human-made answer sheet, measure how wrong it is, and turn the dials a little so it is less wrong. This is repeated thousands of times. Afterwards the model is tested on photos it has never seen.

Colours for the steel maps, taken from the scientific paper, use them exactly and in every image: ferrite (the soft background) is deep violet-blue #3E26A8, martensite (the hard islands) is teal #14BEB8, damage (tiny holes) is bright yellow #F9FB15. A grey microscope photo shows light-grey islands on a darker grey background with a few black dots.

Style: match the attached image `style-reference.png` for line work and friendliness: flat cartoon, dark navy outlines, cream background, landscape 16:9, large simple shapes, readable from the back of a room. But use the three steel colours above for every coloured map, not coral. Put a small number badge (1 to 5) in the top left corner. Use only the words given below inside each image, spelled exactly, in bold plain sans-serif. No logos, no brand names, no real people.

1. `train-1-guess.png`. A friendly machine covered in many small dials receives a grey photo and prints a messy, clearly wrong coloured map. Title: "1. The model guesses". Small text: "At first it knows nothing".
2. `train-2-compare.png`. The messy guess and the neat correct answer sheet side by side, with the differing areas marked by red hatching and a meter reading high. Title: "2. Compare with the answer". Small text: "How wrong was it?".
3. `train-3-adjust.png`. A small hand or wrench turning a few of the machine's dials slightly, the error meter dropping a little. Title: "3. Turn the dials a little". Small text: "A bit less wrong".
4. `train-4-repeat.png`. A loop arrow around a row of four coloured maps that get steadily neater from left to right, the last almost matching the answer sheet. Title: "4. Repeat thousands of times". Small text: "It gets better".
5. `train-5-exam.png`. The trained machine gets a brand new grey photo it has never seen, from a sealed envelope, and produces a neat map, a judge checks it with a scorecard. Title: "5. Final exam on new photos". Small text: "Never seen before".

# Output
- The five PNG files with exactly those names in the current folder.
- A short final message: files made, pixel sizes, and anything that came out wrong (misspelled text, wrong colours, missing badge) or that you could not do.

# Boundaries
- Write only inside the current folder. Do not read or change anything outside it.
- If image generation is not available, do not draw substitutes with code. Say so and stop.
