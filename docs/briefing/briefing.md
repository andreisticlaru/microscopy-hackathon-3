# Briefing: phase segmentation of DP800 steel

Every track starts from this page and nothing else: the agents B2 (one LLM) and B3 (an LLM chosen per task). Your own history (your logbook, what you read) builds up from here.

## 1. Goal

Develop a deep-learning model that segments SEM images of DP800 dual-phase steel into **ferrite** and **martensite**, and improve it, starting from the common baseline B0 (section 5). What counts is the validation result of your final configuration and how you got there:
- **Accuracy:** per-phase IoU, mean IoU, precision and recall.
- **Phase-area fraction:** how well the model's martensite area fraction per image matches the ground truth. This is the number a metallurgist reads from such an image.
- **Effort:** compute, time and LLM use.

There is no single right answer, and you are not expected to find a global optimum. Report the best configuration you observed, keep unsuccessful tries, and link each decision to the evidence behind it.

## 2. The material and the data

- **Material:** DP800, a dual-phase steel. Its microstructure consists of two phases, ferrite and martensite, imaged by scanning electron microscopy (SEM).
- **Data:** SEM fields with pixel-wise masks, from Zenodo record 11224127 (CC BY 4.0). Each field is a 512 × 512 grayscale image.
- **Labels:** 0 = ferrite, 1 = martensite, 255 = ignored (damage and a few border pixels). Pixels with 255 are excluded from training losses and from every score.
- **Split** (`data/splits/split_v2.json`): **143 train, 20 validation, 7 test** fields. Fields that show overlapping parts of the same micrograph are always in the same split.
  - **Train** fits the weights.
  - **Validation** guides every design decision and selects your final configuration.
  - **Test** is not available to you. Each track's final configuration is evaluated on it once, at the end, by the team. Never tune on it.
- **Class balance (training fields):** 72% of the labelled pixels are ferrite and 28% martensite. Per field, the martensite fraction ranges from 7% to 64%.

## 3. How results are scored

On the 20 validation fields, all pixels with label 255 left out:

| Score | Meaning |
|---|---|
| `iou_martensite`, `iou_ferrite`, `miou` | intersection over union per phase, and their mean, over all validation pixels |
| `precision_martensite`, `recall_martensite` | of the pixels predicted as martensite, the share that is martensite; of the true martensite pixels, the share found |
| `frac_err_pp` | mean over fields of (predicted − true) martensite area fraction, in percentage points. The fraction is martensite pixels ÷ non-ignored pixels. Negative means too little martensite |
| `frac_mae_pp` | mean over fields of the absolute fraction error, in percentage points |
| `precision_ferrite`, `recall_ferrite`, `frac_err_pp_ferrite`, `frac_mae_pp_ferrite` | the same for ferrite |
| `boundary_err_rate`, `interior_err_rate` | share of wrong pixels within 2 px of a true ferrite–martensite boundary, and everywhere else |
| `boundary_share_of_errors` | share of all wrong pixels that lie in that boundary band |
| `small_regions`, `small_regions_missed` | true martensite regions smaller than 200 px, and how many of them the prediction covers less than half of |
| `false_regions` | predicted martensite regions of which less than half is true martensite |

Every run also writes its validation predictions and an **error map** per field: red = martensite the model missed, blue = ferrite predicted as martensite, yellow = ignored pixels.

## 4. How to run a try

One try = one training run with a configuration, about 8 minutes of training on the V100 GPU, then prediction and scoring on the validation fields. One GPU job runs at a time.

You start a try through your `train` tool with a configuration.

**What you may change:** only the settings in this menu (`SEARCH_SPACE` in `src/mh3/config.py`); no code changes. A try may change one setting or several.

| Setting | Options |
|---|---|
| `arch` | unet, unetplusplus, fpn |
| `encoder` | resnet18, resnet34, efficientnet-b0 (ImageNet-pretrained) |
| `loss` | ce, ce+dice, focal+dice |
| `martensite_weight` | 1, 2, 4 |
| `augment` | none, flips, flips+brightness, flips+brightness+scale |
| `crop` | 256, 512 |
| `lr` | 0.0001, 0.0003, 0.001 |
| `postprocess` | none, closing |

**Budget:** **4 tries**, each with 8 minutes of training (as B0). Fixed for every track: the split, the scoring, the GPU and everything not in the menu (see B0's fixed settings in section 5).

**Failed runs:** a run that crashes or runs longer than 15 minutes still counts as one of your 4 tries.

**Literature:** search and read papers only with the `search_papers` and `read_paper` tools, **at most 4 calls per try** (failed calls count). Same sources for every track.

## 5. The baseline B0

**Configuration:** U-Net with a ResNet-34 encoder (ImageNet-pretrained), loss cross-entropy + Dice, martensite class weight 1, flip augmentation, full 512 × 512 fields (no cropping), learning rate 3·10⁻⁴, no post-processing. Fixed: AdamW (weight decay 10⁻⁴), batch size 8, cosine learning-rate decay over the 8-minute budget, mixed precision on the GPU, grayscale input.

**Result** on the validation fields, 3 seeds (`results/split_v2/b0_summary.json`):

| Score | mean ± std |
|---|---|
| martensite IoU | 0.803 ± 0.001 |
| ferrite IoU | 0.916 ± 0.001 |
| mean IoU | 0.860 ± 0.001 |
| martensite precision / recall | 0.892 / 0.890 |
| martensite fraction error, mean absolute | 1.41 ± 0.20 pp |
| martensite fraction error, signed | −0.05 ± 0.09 pp |
| ferrite precision / recall | 0.956 / 0.957 |
| error rate within 2 px of a phase boundary / everywhere else | 0.288 / 0.026 |
| share of all errors in the boundary band | 0.644 |
| small martensite regions missed | 85.7 of 213 |
| false martensite regions | 164.7 |

Rerunning B0 with another seed moves martensite IoU by about ±0.002 (2 × std). Smaller differences between two tries cannot be told apart from chance. Per-field scores are in each run's `scores_val.json` (`results/split_v2/runs/`).

**Keep rule** (`keep_change()` in `src/mh3/config.py`): a try is **kept** if martensite IoU rises by at least 0.005 **and** the martensite fraction error (`frac_mae_pp`) gets no more than 0.5 pp worse; otherwise it is **reverted**, and the next try starts again from the best kept configuration. The first try is compared with the B0 mean, later tries with the best kept one.

## 6. What to record for every try

Before the run:
- **hypothesis:** what you expect to change, and why;
- **sources:** the papers it rests on, or "own reasoning".

After the run:
- **result:** the scores;
- **decision:** keep it or go back, and why.

Also record your effort: LLM calls, models, tokens and time.

Failed and unhelpful tries stay in the log.

## 7. After the last try

The team scores your best configuration once on the 7 test fields. No tuning after that. ⟦STILL OPEN: whether the best configuration first gets 2 more seeds, so its result has a spread like B0's.⟧
