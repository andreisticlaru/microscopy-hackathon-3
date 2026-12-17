# Voice-over for the walkthrough video

Read at a calm pace. Each line belongs to one picture. Pictures stay 7 seconds, the two clips run at their own length.
It also works as narration text for ElevenLabs, one paragraph per line.

| # | Picture | Say |
|---|---|---|
| 1 | The problem | Steel looks plain, but under a microscope it has two kinds of grain. Colouring them by hand takes an expert hours per photo. |
| 2 | The idea | The soft grain is called ferrite, the hard one martensite. We teach a computer to colour them for us. |
| 3 | The first try | The first attempt is close, but it misses small hard islands. That matters, because the share of hard grain sets how strong the steel is. |
| 4 | Real steel photos | These are real photos from our data. Left the photo, middle the expert's answer, right both together. Yellow marks damage, which we do not score. |
| 5 | SEM clip | The photos come from an electron microscope. A thin beam scans the steel line by line, and each point becomes one point of the picture. |
| 6 | The model guesses | The model is a machine with millions of small dials. At first they are random, so its colouring is nonsense. |
| 7 | Compare with the answer | We lay its guess over the expert's answer and measure how wrong it is. |
| 8 | Turn the dials | Then the maths turns every dial a tiny bit, so the next guess is less wrong. No person touches the dials. |
| 9 | Repeat | This repeats thousands of times over all training photos. One full pass is called an epoch. |
| 10 | Final exam | Twenty photos are kept as practice exams to pick the best version. Seven more are the final exam, used only once. |
| 11 | Network clip | Here a tiny real network learns on one of our photos. It stops at 76 percent, because it sees brightness but not shapes. The real model is far bigger. |
| 12 | The contest | Now the actual challenge. Everyone starts from the same model, B0. A human improves it in track B1. One AI agent does it in B2. In B3 the same agent picks a different AI model for each job. |
| 13 | The judge | One script scores every result the same way: how well the map matches, how far off the martensite share is, and how much human time, computer time and AI cost it took. |
| 14 | The goal | The question is not who wins. It is whether an AI agent gets the same quality for less human work, and what that costs. |
| 15 | Four shares | We split the work in four shares. One shared folder layout, one judge and one logbook hold them together. |

Limits to say out loud if there is time: this is one public set of about 170 photos of one steel, so the result holds for that steel only.
