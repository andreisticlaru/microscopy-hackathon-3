# Challenge 1.21 explained from zero

For a reader with no background in steel, microscopes or AI. Every special word is explained the first time it appears, and again in the word list at the end.

## 1. The problem in everyday words

Steel looks like one solid grey material. Under a strong microscope it is not. It is a patchwork of tiny regions, a bit like a cow's hide or a slice of salami. In the steel we study there are two kinds of region:

- **Ferrite.** The soft kind. It bends without breaking. Think of the dough in a chocolate-chip cookie.
- **Martensite.** The hard kind. It makes the steel strong. Think of the chocolate chips.

A scientist calls each kind a **phase**. A phase is simply "one kind of region inside a material". Steel with two phases is called **dual-phase** steel. Ours is named **DP800**. DP means dual-phase. 800 is how hard you can pull it before it breaks (800 megapascals, a unit of pulling force per area).

The pattern of soft and hard regions is called the **microstructure**. It means "the structure you can only see with a microscope".

Why anyone cares: the more chocolate chips, the harder the cookie. The share of martensite decides how strong the steel is and how it breaks. Car makers use this steel in crash zones, so they need to know that share.

## 2. How the pictures are taken

The regions are a few thousandths of a millimetre wide. A normal light microscope is too blurry for that. So the pictures come from an **SEM**, a **scanning electron microscope**. It scans the surface with a thin beam of electrons (tiny charged particles) and builds a very sharp grey picture.

A picture is made of **pixels**, tiny square dots. Our pictures are 512 dots wide and 512 dots high. 32 dots cover one **micrometre**, which is one thousandth of a millimetre. So one whole picture shows a patch of steel 16 micrometres wide. A human hair is about 70.

## 3. What a person does today, and why it is a problem

To find the martensite share, a person looks at the grey picture and colours every region by hand: this is soft, this is hard. Then they count how much of the picture is hard.

- It takes a long time for every picture.
- Two people colour the edges differently.
- A factory would need thousands of pictures.

## 4. What the computer does instead

**Segmentation** means colouring every pixel of a picture with the name of what it shows. Here there are only two names: ferrite or martensite. The result is a coloured map of the picture.

From that map we get the number we want:

- **Phase fraction** (also called area fraction): the share of the picture taken by one phase. "35% martensite" means 35 of every 100 pixels are the hard kind.

A computer learns to do the colouring by example. This is **machine learning**: instead of writing rules, we show the program many examples and it finds the rules itself. **Deep learning** is the kind of machine learning that works best on pictures.

The words that go with it:

| Word | Meaning |
|---|---|
| **Model** | The program that does the colouring. At the start it knows nothing. |
| **Neural network** | The kind of model we use. Millions of small adjustable numbers, a bit like millions of tiny dials. |
| **U-Net** | One well-known design of neural network made for colouring pictures. We take it ready-made. |
| **Mask** or **label** | The answer sheet: the same picture already coloured by a person. |
| **Training** | Showing the model a picture, comparing its colouring with the answer sheet, and nudging the dials so it is less wrong. Repeated thousands of times. |
| **GPU** | A fast computer chip that makes training take minutes, not days. Ours is called a V100. |
| **Ignore label** | Some pixels are unclear even to the expert. They are marked "ignore" and never counted, for or against the model. |

## 5. How we know if the colouring is good

We cannot test the model on pictures it studied. That would be like giving students the exam they practised on. So the 170 pictures are split into three piles:

| Pile | How many | What it is for | School comparison |
|---|---|---|---|
| **Training set** | 143 | The model learns from these | The textbook |
| **Validation set** | 20 | We check progress and compare ideas | Practice exams |
| **Test set** | 7 | Used once, at the very end | The final exam |

The scores:

- **IoU** (intersection over union): lay the model's colouring on top of the answer sheet. IoU is how much of the two overlaps. 100% is a perfect match. Measured for each phase.
- **Precision**: of everything the model called martensite, how much really was.
- **Recall**: of all the real martensite, how much the model found.
- **Phase-fraction error**: the model says 35% martensite, the truth is 38%. The error is 3 **percentage points**. This is the score an engineer cares about most.

The known weak spot: small martensite islands and the edges between regions. Models tend to call them ferrite, so they report too little martensite.

## 6. What the challenge really asks

Colouring steel pictures with a computer has been done. The new question is about who improves the model.

A model is improved by trying ideas: a different design, different settings, more varied training pictures. Each try is called an **experiment**. Normally a researcher chooses the experiments. The challenge asks whether an AI can do that job.

Two more words:

- **LLM** (large language model): an AI that reads and writes text, like Claude, ChatGPT or Gemini.
- **Agent**: an LLM that does not just answer once. It works in a loop: read papers, pick one idea, run it, look at the score, decide the next idea.

The challenge is a contest with one starting point and three contestants:

| Name | Who improves the model | Comparison |
|---|---|---|
| **B0** | Nobody. This is the starting model, the same for all. | The basic recipe |
| **B1** | A human researcher, by hand | A cook improving the recipe |
| **B2** | One AI agent, using one LLM | One robot cook |
| **B3** | A team of AIs. A main agent gives each job to the LLM that suits it best: one reads papers, one writes code, one studies the results. | A robot kitchen with specialists |

B stands for baseline, a reference point to compare against.

All are judged the same way, on three things:

1. **How good** the final colouring is (the scores in section 5).
2. **How much human time** it took.
3. **How much computer and AI use** it took. LLM use is counted in **tokens**, which are word pieces. More tokens means more cost.

An honest result can be "the AI was no more accurate, but it needed far less human time". That still answers the question.

## 7. What we have to make

1. **The data, ready.** Pictures and answer sheets in the three piles.
2. **The judge.** One small program that scores any colouring. Everybody uses the same one.
3. **The starting model, B0.**
4. **The human track, B1,** with a note for every experiment and the time it took.
5. **The AI tracks, B2 and B3,** with the same notes plus the LLM use.
6. **The logbook.** One line per experiment, also for the ones that failed.
7. **The story.** One results table, a few pictures, a two-minute video, a two-page summary and a short talk.

## 8. Block diagram to copy onto paper

Draw nine boxes from top to bottom. Boxes 5a, 5b and 5c sit side by side.

```
        +--------------------------------------------+
        | 1. Steel photos + hand-coloured answers    |
        +--------------------------------------------+
                            |
        +--------------------------------------------+
        | 2. Sort into 3 piles:                      |
        |    study / practice exam / final exam      |
        +--------------------------------------------+
               |                          |
   +------------------------+   +------------------------+
   | 3. THE JUDGE           |   | 4. STARTING MODEL (B0) |
   | scores any colouring   |   | learns from study pile |
   +------------------------+   +------------------------+
               |                   |         |         |
               |            +---------+ +---------+ +---------+
               |            | 5a. B1  | | 5b. B2  | | 5c. B3  |
               |            | human   | | one AI  | | AI team |
               |            +---------+ +---------+ +---------+
               |                   |         |         |
        +--------------------------------------------+
        | 6. LOGBOOK: every try, score, time, AI use |
        +--------------------------------------------+
                            |
        +--------------------------------------------+
        | 7. FINAL EXAM: best of each track, once    |
        +--------------------------------------------+
                            |
        +--------------------------------------------+
        | 8. RESULTS TABLE: accuracy / time / cost   |
        +--------------------------------------------+
                            |
        +--------------------------------------------+
        | 9. Video, 2-page summary, talk             |
        +--------------------------------------------+
```

How to read it: box 3, the judge, scores every try in boxes 5a, 5b and 5c, and the score goes into the logbook. Nothing in boxes 5 may touch the final exam pile until box 7.

A second small drawing, the loop inside boxes 5b and 5c:

```
   Read papers --> Pick ONE idea --> Train --> Check score
        ^                                          |
        +------------------------------------------+
```

In 5a a human walks the same loop by hand. That is why the comparison is fair.

## 9. Word list

| Word | Plain meaning |
|---|---|
| Agent | An AI that works in a loop: plan, act, check, repeat |
| Area fraction, phase fraction | Share of the picture taken by one phase |
| Baseline (B0 to B3) | A reference version to compare against |
| Deep learning | Machine learning with large neural networks, good with pictures |
| DP800 | A dual-phase steel that withstands 800 megapascals of pull |
| Dual-phase | Made of two kinds of region |
| Experiment | One try of one idea |
| Ferrite | The soft phase of the steel |
| GPU | Fast chip for training models |
| Ignore label | Pixels marked "unclear", never counted |
| IoU | Overlap between the model's colouring and the answer sheet |
| LLM | An AI that reads and writes text |
| Machine learning | A program that learns rules from examples |
| Martensite | The hard phase of the steel |
| Mask, label | The human-coloured answer sheet |
| Micrometre | One thousandth of a millimetre |
| Microstructure | The pattern of regions seen under a microscope |
| Model | The program that learns and then does the colouring |
| Neural network | A model made of millions of adjustable numbers |
| Percentage point | The plain difference between two percentages |
| Phase | One kind of region inside a material |
| Pixel | One dot of a picture |
| Precision | Of what the model marked, how much was right |
| Recall | Of what was really there, how much the model found |
| Segmentation | Colouring every pixel with the name of what it shows |
| SEM | Scanning electron microscope, gives very sharp grey pictures |
| Test set | Pictures kept for the single final check |
| Token | A word piece. The unit for counting LLM use |
| Training | Teaching the model from examples |
| Training set | Pictures the model learns from |
| U-Net | A ready-made neural network design for segmentation |
| Validation set | Pictures for checking progress along the way |

## Where the facts come from

The numbers (170 pictures, 143, 20 and 7, 512 pixels, 32 pixels per micrometre, the labels, B0 to B3, the scores) come from the challenge proposal in the team repo under `topic/github/proposal.md`. The cookie, exam and kitchen comparisons are mine, to make it easier to explain. Not checked yet: the pictures themselves. The inner archives of the dataset are still unopened.
