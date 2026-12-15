"""SEM scan animation drawn on top of the checked schematic.

Usage: py -P make_sem_video.py <sem-schematic.png> <real_sem_photo.png> <frames_dir>
Then:  ffmpeg -y -framerate 24 -i <frames_dir>/f%04d.png -pix_fmt yuv420p sem-scan.mp4
shortcut: positions are typed by hand for this one 1536x1024 schematic, redo them if the picture changes.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

base_path, photo_path, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
base = Image.open(base_path).convert("RGB")
assert base.size == (1536, 1024), "positions below fit only the 1536x1024 schematic"

BEAM, ELECTRON = (62, 38, 168), (20, 190, 184)
AXIS_X, LENS_Y, SAMPLE_Y = 638, 650, 832          # beam axis, bottom of objective lens, sample surface
SCAN_X0, SCAN_X1 = 572, 712                       # scanned stretch of the sample
DET = (790, 745)                                  # detector face
BOX = (1050, 622, 1250, 812)                      # inside of the picture frame
LINES, PER_LINE = 8, 30                           # 8 scan lines, 30 frames each = 10 s at 24 fps

bw, bh = BOX[2] - BOX[0], BOX[3] - BOX[1]
photo = Image.open(photo_path).convert("L").resize((bw, bh)).convert("RGB")
font = ImageFont.truetype("arial.ttf", 30)

for k in range(LINES * PER_LINE + 24):            # 24 extra frames hold the finished picture
    line, step = divmod(min(k, LINES * PER_LINE - 1), PER_LINE)
    frac = (step + 1) / PER_LINE
    done = k >= LINES * PER_LINE
    im = base.copy()
    d = ImageDraw.Draw(im)
    d.rectangle([AXIS_X - 4, LENS_Y, AXIS_X + 4, SAMPLE_Y - 1], fill="white")   # remove the fixed beam end
    d.rectangle(BOX, fill="white")
    y0, y1 = line * bh // LINES, (line + 1) * bh // LINES
    if done:
        im.paste(photo, BOX[:2])
    else:
        im.paste(photo.crop((0, 0, bw, y0)), BOX[:2])                            # finished lines
        w = int(bw * frac)
        im.paste(photo.crop((0, y0, w, y1)), (BOX[0], BOX[1] + y0))              # line being drawn
        xs = SCAN_X0 + (SCAN_X1 - SCAN_X0) * frac
        d.line([AXIS_X, LENS_Y, xs, SAMPLE_Y], fill=BEAM, width=3)
        d.ellipse([xs - 6, SAMPLE_Y - 6, xs + 6, SAMPLE_Y + 6], fill=BEAM)
        for j in range(3):                                                       # electrons flying to the detector
            t = ((k + j * 4) % 12) / 12
            mx, my = (xs + DET[0]) / 2 - 20, (SAMPLE_Y + DET[1]) / 2 - 60        # bend of the path
            x = (1 - t) ** 2 * xs + 2 * (1 - t) * t * mx + t**2 * DET[0]
            y = (1 - t) ** 2 * SAMPLE_Y + 2 * (1 - t) * t * my + t**2 * DET[1]
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=ELECTRON)
        d.rectangle([BOX[0] + w - 2, BOX[1] + y0, BOX[0] + w + 2, BOX[1] + y1], fill=BEAM)  # where the picture grows
    text = "Finished: a real SEM photo of our steel" if done else f"Scan line {line + 1} of {LINES}: each point on the sample becomes one point of the picture"
    d.text((768, 975), text, fill=(17, 17, 17), font=font, anchor="mm")
    im.save(os.path.join(out, f"f{k:04d}.png"))
print("frames", k + 1)
