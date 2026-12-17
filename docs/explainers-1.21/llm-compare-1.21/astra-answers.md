1. **171 labelled SEM images** — 131 training, 33 validation and 7 test. For five-fold cross-validation, the training and validation split was randomized.

2. Samples were etched with **1% Nital for 10 seconds**. Ferrite was preferentially etched, making martensite appear brighter.

3. Ferrite (BCC) and martensite (BCT) have very similar crystal structures because martensite has low tetragonality. High internal strains after deformation make EBSD separation even harder.

4. Extremely thin martensite islands and residual colloidal silica (OPS) particles were deliberately left unlabelled. The nnU-Net classified some white OPS particles as martensite islands.

5. Ferrite **95.8%**, martensite **90.3%**, damage site **62.6%**.

6. Fixed validation with **Dice + CE loss**.

7. Additional augmentation with Dice + CE loss, approximately **87%**.

8. GAN **20.3%**, DB-GAN ensemble **12.0%**.

9. **480 × 4 × 4**.

10. The low damage-site Dice (62.6%) pulls the three-class mean down to 82.9%, so a team scoring only ferrite and martensite would obtain a mean of **93.05%** while overlooking weaker damage detection.