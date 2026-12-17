# Briefing: phase segmentation of DP800 steel

Every track starts from this page and nothing else: the researcher (B1) and the agents (B2, B3). Your own history (your logbook, what you read) builds up from here.

## 1. Goal

Develop a deep-learning model that segments SEM images of DP800 dual-phase steel into **ferrite** and **martensite**, and improve it, starting from the common baseline B0 (section 5). What counts is the validation result of your final configuration and how you got there:
- **Accuracy:** per-phase IoU, mean IoU, precision and recall.
- **Phase-area fraction:** how well the model's martensite area fraction per image matches the ground truth. This is the number a metallurgist reads from such an image.
- **Effort:** your time, compute and (for agents) LLM use.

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

Every run also writes its validation predictions and an **error map** per field: red = martensite the model missed, blue = ferrite predicted as martensite, yellow = ignored pixels.

## 4. How to run a try

One try = one training run with a configuration, about 8 minutes of training on the V100 GPU, then prediction and scoring on the validation fields. One GPU job runs at a time.

- **Researcher (B1):** from the repo root on the TU Wien JupyterHub:
  ```bash
  python scripts/run_experiment.py --track B1 --set <setting>=<value> \
      --hypothesis "<what you expect, and why>" --idea "<short name>" \
      --source "<paper id, or 'own reasoning'>" --human-minutes <n>
  ```
- **Agents (B2, B3):** the same run through their `train` tool.

**What you may change:** ⟦TEAM DECISION: either "the settings in `src/mh3/config.py` (`SEARCH_SPACE`)", or "anything, including new code"⟧

**Fixed for every track:** the split, the scoring, the GPU, and ⟦TEAM DECISION: budget per try and number of tries per track⟧.

**Literature:** search and read papers with the shared literature tool (`python -m mh3.literature search|read`, or the agent's `search_papers` / `read_paper` tools). Same sources for every track. ⟦TEAM DECISION: whether other sources are allowed for B1⟧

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

Rerunning B0 with another seed moves martensite IoU by about ±0.002 (2 × std). Smaller differences between two tries cannot be told apart from chance. Per-field scores are in each run's `scores_val.json` (`results/split_v2/runs/`).

⟦TEAM DECISION: a shared rule for when a change counts as an improvement, or none⟧

## 6. What to record for every try

Before the run:
- **hypothesis:** what you expect to change, and why;
- **sources:** the papers it rests on, or "own reasoning".

After the run:
- **result:** the scores;
- **decision:** keep it or go back, and why.

Also record your effort:
- **B1:** your minutes (reading, thinking, analysis), with setup work recorded separately.
- **Agents:** LLM calls, tokens and time.

Failed and unhelpful tries stay in the log.
