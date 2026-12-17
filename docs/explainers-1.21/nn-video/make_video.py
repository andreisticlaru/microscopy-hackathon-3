"""Teaching video: a tiny neural network learns to colour one real steel photo.

Usage: py -P make_video.py <photo.png> <mask.png> <frames_dir>
Then:  ffmpeg -y -framerate 12 -i <frames_dir>/f%04d.png -pix_fmt yuv420p out.mp4
Everything shown is computed, nothing is drawn by hand.
shortcut: scores are on the same photo it trains on, to keep the demo to one picture. Not a real evaluation.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

photo_path, mask_path, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
rng = np.random.default_rng(0)

# Colours of the dataset's own answer sheets.
FERRITE, MARTENSITE, DAMAGE = (62, 38, 168), (20, 190, 184), (249, 251, 21)
INK, PAPER, POS, NEG = (20, 30, 60), (255, 250, 240), (40, 110, 220), (230, 120, 40)

img = np.asarray(Image.open(photo_path).convert("L"), np.float32) / 255
m = np.asarray(Image.open(mask_path).convert("RGB").resize(img.shape[::-1], Image.NEAREST))
label = np.full(img.shape, -1)  # -1 = ignore (damage), never counted
label[(m == FERRITE).all(-1)] = 0
label[(m == MARTENSITE).all(-1)] = 1


def box_blur(a, r):
    """Mean over a (2r+1) square, via a summed-area table."""
    p = np.pad(a, r + 1, mode="edge").cumsum(0).cumsum(1)
    n = 2 * r + 1
    return (p[n:, n:] - p[:-n, n:] - p[n:, :-n] + p[:-n, :-n])[: a.shape[0], : a.shape[1]] / n**2


# Three inputs per pixel: its own brightness and the brightness of its small and wide surroundings.
X = np.stack([img, box_blur(img, 3), box_blur(img, 12)], -1).reshape(-1, 3)
X = (X - X.mean(0)) / X.std(0)
y = label.reshape(-1)
assert X.shape[0] == y.shape[0] and set(np.unique(y)) <= {-1, 0, 1}
train_idx = rng.choice(np.flatnonzero(y >= 0), 20000, replace=False)

H = 6  # hidden nodes
W1, b1 = rng.normal(0, 0.5, (3, H)), np.zeros(H)
W2, b2 = rng.normal(0, 0.5, (H, 2)), np.zeros(2)


def forward(x):
    h = np.tanh(x @ W1 + b1)                       # each hidden node: weighted sum, then squash
    z = h @ W2 + b2
    p = np.exp(z - z.max(1, keepdims=True))
    return h, p / p.sum(1, keepdims=True)          # two outputs that add up to 1


def font(size, bold=True):
    return ImageFont.truetype("arialbd.ttf" if bold else "arial.ttf", size)


def draw_net(d, x0, y0, w, h):
    cols = [x0 + 40, x0 + w // 2, x0 + w - 40]
    rows = [np.linspace(y0 + 60, y0 + h - 60, n) for n in (3, H, 2)]
    for Wm, a, b in ((W1, 0, 1), (W2, 1, 2)):
        s = np.abs(Wm).max()
        for i, ya in enumerate(rows[a]):
            for j, yb in enumerate(rows[b]):
                v = Wm[i, j]
                d.line([cols[a], ya, cols[b], yb], fill=POS if v > 0 else NEG, width=max(1, int(7 * abs(v) / s)))
    for c, ys, names in zip(cols, rows, (["pixel", "near", "wide"], [""] * H, ["soft", "hard"])):
        for yy, name in zip(ys, names):
            d.ellipse([c - 14, yy - 14, c + 14, yy + 14], fill=PAPER, outline=INK, width=3)
            d.text((c, yy + 26), name, fill=INK, font=font(15, False), anchor="mm")


def frame(k, epoch, losses, accs):
    _, p = forward(X)
    pred = p.argmax(1)
    ok = y >= 0
    acc = (pred[ok] == y[ok]).mean()
    inter, union = ((pred == 1) & (y == 1)).sum(), (((pred == 1) | (y == 1)) & ok).sum()
    cm = np.where(pred.reshape(img.shape)[..., None] == 1, MARTENSITE, FERRITE).astype(np.uint8)
    S = Image.new("RGB", (1280, 720), PAPER)
    d = ImageDraw.Draw(S)
    d.text((20, 14), "A tiny neural network learns to colour a steel photo", fill=INK, font=font(30))
    d.text((1260, 14), f"Epoch {epoch} of {EPOCHS}", fill=INK, font=font(30), anchor="ra")
    panels = [("1. Photo goes in", Image.open(photo_path).convert("RGB")), None,
              ("3. Its colouring", Image.fromarray(cm)), ("4. The answer sheet", Image.fromarray(m))]
    for i, pnl in enumerate(panels):
        x = 20 + i * 315
        if pnl is None:
            d.text((x, 70), "2. The network", fill=INK, font=font(20))
            draw_net(d, x, 100, 295, 295)
        else:
            d.text((x, 70), pnl[0], fill=INK, font=font(20))
            S.paste(pnl[1].resize((295, 295), Image.NEAREST), (x, 100))
    d.text((20, 410), "Line thickness = how strong a connection is.  Blue pushes towards, orange pushes against.",
           fill=INK, font=font(17, False))
    d.text((20, 436), "One epoch = the network has seen every training pixel once (40 small dial-turns).",
           fill=INK, font=font(17, False))
    # loss curve
    gx, gy, gw, gh = 60, 490, 760, 190
    d.rectangle([gx, gy, gx + gw, gy + gh], outline=INK, width=2)
    d.text((gx, gy - 24), "How wrong it is (loss), per epoch", fill=INK, font=font(17))
    if len(losses) > 1:
        top = max(losses)
        pts = [(gx + gw * i / EPOCHS, gy + gh - gh * 0.95 * v / top) for i, v in enumerate(losses)]
        d.line(pts, fill=NEG, width=4)
    d.text((860, 500), f"Pixels right: {100 * acc:.1f}%", fill=INK, font=font(26))
    d.text((860, 545), f"Hard-phase overlap (IoU): {100 * inter / max(union, 1):.1f}%", fill=INK, font=font(22, False))
    d.text((860, 585), f"Hard share: it says {100 * pred[ok].mean():.1f}%", fill=INK, font=font(22, False))
    d.text((860, 620), f"the answer sheet says {100 * y[ok].mean():.1f}%", fill=INK, font=font(22, False))
    d.text((860, 668), "Yellow = damage, ignored when scoring", fill=INK, font=font(16, False))
    S.save(os.path.join(out, f"f{k:04d}.png"))
    return acc


EPOCHS, LR, BATCH = 40, 0.3, 500
losses, accs, k = [], [], 0
_, p0 = forward(X[train_idx])
losses.append(float(-np.log(p0[np.arange(len(train_idx)), y[train_idx]] + 1e-9).mean()))
for epoch in range(EPOCHS + 1):
    acc = None
    for _ in range(18 if epoch in (0, EPOCHS) else 5):   # hold first and last frame longer
        acc = frame(k, epoch, losses, accs)
        k += 1
    print(epoch, round(losses[-1], 4), round(float(acc), 4))
    if epoch == EPOCHS:
        break
    rng.shuffle(train_idx)
    tot = 0.0
    for s in range(0, len(train_idx), BATCH):
        xb, yb = X[train_idx[s:s + BATCH]], y[train_idx[s:s + BATCH]]
        h, p = forward(xb)
        tot += float(-np.log(p[np.arange(len(yb)), yb] + 1e-9).sum())
        g = p.copy()
        g[np.arange(len(yb)), yb] -= 1               # how wrong each output was
        g /= len(yb)
        gh = (g @ W2.T) * (1 - h**2)                 # pass the blame back to the hidden nodes
        W2 -= LR * h.T @ g; b2 -= LR * g.sum(0)      # turn every dial a little
        W1 -= LR * xb.T @ gh; b1 -= LR * gh.sum(0)
    losses.append(tot / len(train_idx))
assert losses[-1] < losses[0], "the network did not learn"
