# Tool scout 1.21, part 2: libraries and pretrained models

Task: binary ferrite (0) / martensite (1) segmentation of DP steel SEM, ignore = 255, 170 pairs at 512x512, 32 px/um. Many short config-driven runs on one V100 32 GB, demo on free Colab.
All facts were read on 15 Dec 2026 unless a date says otherwise. Sources are listed at the end.

## Two findings that change the setup

1. **The V100 cannot use CUDA 13 PyTorch wheels.** CUDA 13.x builds cover only Turing (sm_75) and newer. The V100 is sm_70. PyTorch 2.14 is the last release with cu126 wheels, and the current PyPI torch is 2.15.0 (28 Oct 2026), which drops Volta. A CUDA 13 driver still runs cu126 wheels (drivers are backward compatible, standard NVIDIA behaviour, not re-checked here). So on the JupyterHub, install:
   `pip install torch==2.14.0 torchvision --index-url https://download.pytorch.org/whl/cu126`
   (torch version from the PyTorch notice, the torchvision pin was not checked. Let pip pick the matching one.) A plain `pip install torch` would give 2.15 and fail on the V100 at the first CUDA kernel. Colab GPUs are newer, so Colab can use any recent wheel.
2. **The NASA MicroNet package pins `segmentation-models-pytorch==0.2.1`** (its requirements.txt) and its HF `encoder.py` registers weights through `smp.encoders...["pretrained_settings"]`, which smp 0.6.0 removed. Do not `pip install` the NASA package next to modern smp. Instead download the `.pth` from Hugging Face and `load_state_dict` into `model.encoder` of an smp 0.6 Unet built with `encoder_weights=None` (key match not verified, see Unverified).

## Candidates

### 1. segmentation_models_pytorch (smp)
- Repo: https://github.com/qubvel-org/segmentation_models.pytorch . Unet, Unet++, FPN, DeepLabV3+, MAnet, Linknet, PSPNet, PAN, UPerNet, Segformer, DPT with 800+ encoders incl. timm (`tu-` prefix).
- Install (README): `pip install segmentation-models-pytorch`
- 11.8k stars (GitHub, 15 Dec 2026). Latest 0.6.0, 26 Oct 2026 (PyPI). Python >= 3.10.
- 0.6.0 notes: weights only from Hugging Face Hub, `pretrained_settings` removed, new `encoder_freeze`, `class_weights` for several losses, `ignore_index` for JaccardLoss. 0.5.0 added torch.compile / export support.
- Losses (docs): Dice, Jaccard, Tversky, Focal, Lovasz all take `mode="binary"` and `ignore_index`. SoftBCEWithLogitsLoss has `ignore_index` (default -100). MCCLoss has none.
- Licence: MIT (some files under other licences, see LICENSES.md). ImageNet encoder weights follow their source projects (not checked one by one).
- Works on Colab: yes in practice (pure PyTorch). Not run here.
- Evidence on small data: the NASA MicroNet paper built its segmenters on smp-style Unet/DeepLabV3+.
- **Verdict: use.** One line swaps architecture and encoder, which is exactly what an LLM agent needs to vary.

### 2. timm
- https://github.com/huggingface/pytorch-image-models . Encoder zoo used by smp `tu-` encoders.
- Install: `pip install timm`. 1.0.32, 8 Dec 2026 (PyPI). Apache-2.0 code. Weight licences vary per model (not checked).
- **Verdict: use** (comes in as an smp dependency, no extra work).

### 3. MicroNet encoders (NASA pretrained-microscopy-models)
- Repo: https://github.com/nasa/pretrained-microscopy-models . Encoders pretrained on 100k+ micrographs (54 material classes).
- Install (README): `pip install git+https://github.com/nasa/pretrained-microscopy-models` (but it pins smp 0.2.1, see above).
- 138 stars. Last commit 10 Jun 2025 ("updated torch.load to include weights_only=False").
- Weights on Hugging Face, account `jstuckner`, 66 models, e.g. `jstuckner/microscopy-resnet50-micronet` (one file `resnet50_micronet_weights.pth`, 94.3 MB, MIT tag). Listing shows updates on 15 Apr 2025.
- MicroNet v1.1: resnet50 only. v1.0 and ImageNet->MicroNet: about 40 encoders (resnet18-152, se_resnext50/101, efficientnet-b0-b7, densenet, dpn, xception, ...).
- Licence: MIT for code, and the README says the encoders are MIT too.
- Normalisation in `encoder.py`: ImageNet mean/std, RGB, range [0,1]. Feed grey SEM as 3 repeated channels.
- Evidence: Stuckner, Harder, Smith, npj Comput. Mater. 2022. MicroNet pretraining beat ImageNet on few-shot segmentation, with a 72.2% relative error reduction when training on one Ni-superalloy image. A 2023 follow-up (CS-UNet, arXiv 2308.13917) found smaller few-shot gains but a clear out-of-distribution advantage. Neither tested DP steel.
- **Verdict: try.** Run one A/B against ImageNet resnet50 in smp. Cheap, and "microscopy-pretrained encoder" is a good physical-significance story. Expect a modest gain with 143 training images.

### 4. nnU-Net v2
- https://github.com/MIC-DKFZ/nnUNet . Self-configuring U-Net. The dataset paper used it.
- Install (README): install PyTorch first, then `pip install nnunetv2`. 2.8.1, 1 Jul 2026 (PyPI). 9.1k stars. Apache-2.0.
- Ignore label: supported. Must be named `ignore` and be the highest integer label, so map 255 to 2 in the nnU-Net copy of the masks.
- Short runs: built-in trainers `nnUNetTrainer_{1,2,5,10,20,50,100,250,...}epochs`, chosen with `-tr`.
- Speed: no 2D timing for this data found. A v1 table gave ~70 s per 2D epoch on a V100 for a heart task (poorly formatted source, treat as rough). The default 1000 epochs x 5 folds is days, not hours.
- Evidence: Medghalchi et al. 2024 (Materials & Design) report nnU-Net worked best on large SEM areas of DP steel.
- **Verdict: try, as one strong reference run only** (`nnUNetTrainer_100epochs`, one fold, 2d). It is not config-light, so it is a poor fit for the agent loop.

### 5. MONAI
- https://github.com/Project-MONAI/MONAI . Medical imaging toolkit with many losses and metrics.
- Install: `pip install monai`. 1.6.2, 18 Nov 2026 (PyPI). 8.9k stars. Apache-2.0.
- Losses (docs 1.6.2): DiceLoss, DiceCELoss, DiceFocalLoss, FocalLoss, TverskyLoss, GeneralizedDice, **BoundaryLoss**, **HausdorffDTLoss**, SoftclDiceLoss, MCCLoss and more. DiceLoss has `ignore_index`, DiceCELoss does not.
- **Verdict: try** only as a source of boundary / Hausdorff losses. Not as the training framework (medical 3D focus adds weight).

### 6. torchmetrics
- https://github.com/Lightning-AI/torchmetrics . Install: `pip install torchmetrics`. 2.5k stars. Apache-2.0. Docs 1.9.0.
- `MulticlassJaccardIndex(num_classes=2, ignore_index=255, average=None)` gives per-phase IoU. Precision and recall have the same pattern (not opened).
- **Verdict: use.** Phase-area-fraction error is 5 lines of NumPy on the predicted mask and should not need a library.

### 7. Albumentations (and AlbumentationsX)
- Albumentations: archived on 7 Dec 2026, read only. Last PyPI release 2.0.8, 27 May 2025, MIT. 15.3k stars.
- Its successor AlbumentationsX is dual licensed AGPL-3.0 or commercial. AGPL is fine for this fully open project, but adds obligations.
- Install: `pip install albumentations==2.0.8` (PyPI). Works today, gets no fixes.
- **Verdict: use 2.0.8 pinned** for the hackathon (flips, rot90, small brightness/contrast, elastic all apply to masks). Alternative with no licence question: `torchvision.transforms.v2` (not checked in this pass).

### 8. Experiment tracking, search, config
- Weights & Biases client: MIT, 11.4k stars, `pip install wandb`. Needs an account and network (offline mode not confirmed on the page read). **Skip for the agent loop**, an LLM reads a JSONL file more easily than a dashboard.
- Plain JSONL / CSV plus a `metrics.json` per run: **use**. No dependency.
- Optuna: `pip install optuna`, 5.1.0, 16 Nov 2026, MIT. **Try** only if the agent loop stalls. The LLM agent is already the search.
- Hydra: MIT, 10.8k stars, 1.4 still release candidate (`pip install --pre --upgrade hydra-core`), stable 1.3 via `pip install --upgrade "hydra-core>=1.3,<1.4"`. **Skip**, plain YAML + PyYAML is easier for an agent to edit and diff.
- PyTorch Lightning: `pip install pytorch-lightning`, 2.6.6, 10 Sep 2026, Apache-2.0. **Skip** for a 170-image problem. A 100-line plain loop is faster to read and change.

### 9. Foundation models
- **DINOv2**: Apache-2.0 for main code and weights (except XRay-DINO and Cell-DINO, non-commercial). 13.6k stars. `torch.hub.load('facebookresearch/dinov2', 'dinov2_vits14')`. Patch size 14 gives coarse features, so thin martensite islands at 32 px/um need a decoder anyway. Microscopy evidence is mixed (2026 EM benchmark arXiv 2602.08505 blames domain shift more than backbone). **Skip for the baseline**, maybe a stretch run.
- **DINOv3**: own "DINOv3 License", weights gated behind a Meta request (some on HF). 11.9k stars. Licence terms not read. **Skip**, gated access is a risk on a 2-day clock.
- **SAM 2**: Apache-2.0 code and checkpoints, fine-tuning code released. 20.4k stars. Install by git clone + `pip install -e .`, torch >= 2.5.1. Prompt-based instance model, not a dense two-phase classifier. **Skip.**
- **micro-sam** (computational-cell-analytics): MIT, 813 stars, `pip install micro_sam`. Has a `semantic` fine-tune mode (`micro_sam.v2.training.train_semantic`). EM models are for mitochondria and nuclei in biology. No materials use found. **Skip**, too heavy for the payoff with 143 images.
- **SegFormer weights (nvidia/mit-b*)**: NVIDIA licence, section 3.3, research or evaluation use only (non-commercial). Allowed for this non-commercial project, but note it in the README. smp also has a Segformer architecture. **Skip for the baseline.**

### 10. Losses for small islands and boundaries
- In smp already: Dice, Focal, Tversky (raise beta to punish missed martensite), Lovasz, all with `ignore_index`. Combine Dice + BCE yourself (2 lines).
- MONAI BoundaryLoss and HausdorffDTLoss: ready made, but check ignore handling per class (not read).
- LIVIAETS/boundary-loss: MIT, 737 stars, copy-paste only (no pip), reference implementation of Kervadec's boundary loss.
- **Verdict:** start with smp Dice + BCE (ignore 255). Tversky is the first loss experiment. Boundary loss is a later experiment.

### 11. Code for this exact dataset or task
- Paper code: the Zenodo record 11224127 (20 May 2024, CC BY 4.0, one zip, 3.7 GB, RWTH Aachen) has no GitHub link. A merged PR in AI-HHMI/mia-agentic-search (#2209, 20 Oct 2026) describes the zip as holding nnU-Net setup, GAN code, phase-fraction scripts, trained models and inference results, with 164 train + 7 test pairs and labels ferrite, martensite, damage. Note the brief says 143/20/7. Confirm the split and whether "damage" was merged into ignore.
- **Verdict: use** the scripts inside the zip as the reference for phase fraction and their nnU-Net numbers, once the zip is open. Nothing else public matched DP steel SEM ferrite/martensite.
- Other repos seen (different task, not opened): amitavachoudhury/MA-Segmentation-App (M-A constituents, U-Net / DeepLabV3+), rmsathesh/Image-segmentation-of-carbon-steel-microstructure (pearlite/spheroidite). Skip.

### 12. Template repos
- ashleve/lightning-hydra-template: MIT, 5.4k stars, activity date not shown. Heavy for this.
- pytorch-segmentation-models-trainer (PyPI): Lightning + smp + Hydra from YAML. Not opened in detail, version and activity not verified.
- **Verdict: skip both.** A single `train.py` reading one YAML and writing `metrics.json` is less than a day for Claude Code and easier for the agent loop.

## Unverified
- MicroNet `.pth` keys loading cleanly into an smp 0.6 `resnet50` encoder with `load_state_dict(strict=True)`. Likely (both derive from torchvision ResNet) but not tested.
- Whether a CUDA 13 driver on the JupyterHub runs cu126 wheels without issue (standard NVIDIA compatibility, not checked on that machine).
- Exact torchvision version paired with torch 2.14.0.
- Colab GPU type and its default torch version today.
- smp, nnU-Net, torchmetrics, Hydra release dates on GitHub (release pages showed no dates, PyPI dates used instead).
- torchmetrics latest version on PyPI (page failed to load, docs show 1.9.0).
- AlbumentationsX latest version (PyPI page failed to load).
- DINOv3 licence text, MLflow, Aim, Ray Tune, Kaggle notebooks for this dataset: not read.
- MONAI BoundaryLoss / HausdorffDTLoss ignore-index behaviour.
- Whether the DP800 grade name and 143/20/7 split come from the Zenodo zip (not stated on the Zenodo page or arXiv abstract).

## Recommended minimal stack (baseline)
1. `torch==2.14.0` + torchvision from the cu126 index (V100). Any recent torch on Colab.
2. `segmentation-models-pytorch` 0.6.0 (models, encoders, Dice/Focal/Tversky/Lovasz losses with ignore_index)
3. `timm` (pulled in by smp)
4. `albumentations==2.0.8`
5. `torchmetrics` (per-class IoU, precision, recall with ignore_index)
6. `pyyaml` for one config file per run, JSONL log + `metrics.json` per run
7. MicroNet resnet50 weights from `jstuckner/microscopy-resnet50-micronet` (download only, no package)
Optional reference: `nnunetv2` with `nnUNetTrainer_100epochs`, one fold.

## Sources (all read 15 Dec 2026)
- smp repo: https://github.com/qubvel-org/segmentation_models.pytorch
- smp PyPI: https://pypi.org/project/segmentation-models-pytorch/
- smp releases: https://github.com/qubvel-org/segmentation_models.pytorch/releases
- smp losses docs: https://smp.readthedocs.io/en/latest/losses.html
- NASA MicroNet repo: https://github.com/nasa/pretrained-microscopy-models (requirements.txt, commits)
- MicroNet HF: https://huggingface.co/jstuckner , https://huggingface.co/jstuckner/microscopy-resnet50-micronet/tree/main , https://huggingface.co/jstuckner/microscopy-dpn92-micronet/blob/main/encoder.py
- MicroNet paper: https://www.nature.com/articles/s41524-022-00878-5 (2022)
- CS-UNet follow-up: https://arxiv.org/pdf/2308.13917 (2023)
- nnU-Net: https://github.com/MIC-DKFZ/nnUNet , https://pypi.org/project/nnunetv2/ , ignore label: https://github.com/MIC-DKFZ/nnUNet/blob/master/documentation/ignore_label.md , epoch trainers: https://github.com/MIC-DKFZ/nnUNet/blob/master/nnunetv2/training/nnUNetTrainer/variants/training_length/nnUNetTrainer_Xepochs.py
- nnU-Net V100 epoch time (rough): https://blog.csdn.net/h201601060805/article/details/115263378
- MONAI: https://github.com/Project-MONAI/MONAI , https://pypi.org/project/monai/ , https://monai.readthedocs.io/en/stable/losses.html
- torchmetrics: https://github.com/Lightning-AI/torchmetrics , https://lightning.ai/docs/torchmetrics/stable/classification/jaccard_index.html
- timm: https://pypi.org/project/timm/
- Albumentations: https://github.com/albumentations-team/albumentations , https://pypi.org/project/albumentations/
- Optuna: https://pypi.org/project/optuna/
- Hydra: https://github.com/facebookresearch/hydra
- Lightning: https://pypi.org/project/pytorch-lightning/
- W&B: https://github.com/wandb/wandb
- PyTorch Volta notice (4 Sep 2026): https://dev-discuss.pytorch.org/t/notice-cuda-12-6-wheels-will-no-longer-be-published-from-pytorch-2-15-drops-maxwell-pascal-volta/3432
- torch PyPI: https://pypi.org/project/torch/
- DINOv2: https://github.com/facebookresearch/dinov2 ; DINOv3: https://github.com/facebookresearch/dinov3
- EM foundation model benchmark: https://arxiv.org/html/2602.08505v1 (Feb 2026)
- SAM 2: https://github.com/facebookresearch/sam2
- micro-sam: https://github.com/computational-cell-analytics/micro-sam , https://computational-cell-analytics.github.io/micro-sam/micro_sam.html
- SegFormer weights licence: https://huggingface.co/nvidia/mit-b0 , https://github.com/NVlabs/SegFormer/blob/master/LICENSE
- Boundary loss: https://github.com/LIVIAETS/boundary-loss
- Dataset: https://zenodo.org/records/11224127 ; paper: https://arxiv.org/abs/2401.01147 ; dataset PR: https://github.com/AI-HHMI/mia-agentic-search/pull/2209
- Templates: https://github.com/ashleve/lightning-hydra-template , https://pypi.org/project/pytorch-segmentation-models-trainer/0.15.0/
