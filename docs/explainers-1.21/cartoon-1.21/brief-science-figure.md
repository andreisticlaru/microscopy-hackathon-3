# Goal
Make ONE schematic figure with your image generation tool, at the standard of a figure in a materials science journal. Save it as `sem-schematic.png` in the current folder.

# Context
Subject: how a scanning electron microscope (SEM) forms an image of a polished, etched steel sample.
Draw exactly these parts, top to bottom, as a cross-section of the column, and label each with a thin leader line. Use these labels, spelled exactly, and no other words:
1. "Electron gun"
2. "Anode"
3. "Condenser lens"
4. "Scan coils"
5. "Objective lens"
6. "Electron beam" (one thin straight line down the centre axis, narrowing to a point on the sample)
7. "Sample" (a flat grey block at the bottom)
8. "Secondary electrons" (a few short arrows leaving the sample surface towards the detector)
9. "Detector" (at the side, just above the sample)
10. "Vacuum chamber" (the outline enclosing everything)
To the right, a small square labelled "Image, built point by point": a grey raster picture half drawn, with a short arrow from "Detector" to it.

# Rules for a science figure (these matter more than looking attractive)
- Schematic only. Do not draw any data, graph, number, measurement, scale bar or magnification. None was given, so any would be invented.
- Nothing that is not in the parts list. No extra lenses, apertures, cables, screens, people, logos, glow, sparks, gradients, shadows or 3D rendering.
- White background. Black outlines of one even thin weight. Flat fills only: light grey for metal parts, one blue (#3E26A8) for the beam, one teal (#14BEB8) for the secondary electron arrows.
- Lettering: plain sans-serif like Arial or Helvetica, regular weight, all the same size, black, horizontal, sentence case. No title, no caption, no panel letter.
- Leader lines straight and not crossing. Labels outside the drawing, left side for column parts, right side for detector and image.
- Landscape, about 3:2, generous white margin so it can be cropped.
- Physically correct order: gun at the top, then anode, condenser lens, scan coils, objective lens, sample at the bottom. The beam passes through the centre of both lenses.

# Output
- `sem-schematic.png` in the current folder.
- A short final message listing: pixel size, every label as it appears in the image, and every place the image breaks a rule above (misspelling, extra part, wrong order, invented number). Be strict. If it breaks a rule, regenerate once before reporting.

# Boundaries
- Write only inside the current folder. Do not read or change anything outside it.
- If image generation is not available, do not draw a substitute with code. Say so and stop.
