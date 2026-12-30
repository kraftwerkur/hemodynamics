![Five Arteries: five AI models racing through 40 questions](docs/demo.png)

# Hemodynamics

**AI model testing you can watch. Written in [Blood](https://github.com/anomalyco/blood).**

Give several AI models the same questions, score every reply, then replay the
whole run as a race. Each model is a glass vessel that fills as it answers.
Each peak is one reply, and a tall peak was a slow one. An X marks a wrong answer.
A ring marks a right answer in the wrong format. Both count as strict misses.
Click any peak to read the question, the expected answer and what each model said.

| Mid-race | Finish | One question, every reply |
| --- | --- | --- |
| ![Mid-race](docs/running.png) | ![Finish](docs/final.png) | ![Answer panel](docs/answer.png) |

## What it does

- **Scores** replies in one small program, `hd`: run, show, compare, HTML report.
- **Flags regressions** between two runs in accuracy, speed, tokens and cost.
- **Replays** any recorded run, with any number of models and questions.
- **Keeps gaps honest.** A value nobody measured shows as unknown, never zero.
  A missing reply is never counted as a wrong one.
- **Works offline.** Replay and scoring need no account, key or network.

## The included run: Precision 40

Five models, 40 questions each, 200 recorded replies. 34 questions have one
exact answer. Six are explanations, judged out of 10.

| Model | Exact answers right | Middle reply time | Explanations |
| --- | --- | --- | --- |
| Haiku | 34 of 34 | 1.68 s | 9.83 |
| Opus | 30 of 34 | 1.58 s | 10.00 |
| Sonnet | 16 of 34 | 1.79 s | 9.83 |
| Luna | 14 of 34 | 1.88 s | 8.83 |
| Astra | 34 of 34 | 3.87 s | 10.00 |

Read this as a demo, not a ranking. Each question was asked once, and the exact
score is strict: a right answer wrapped in extra words counts as a miss.
Times include starting the command-line client. Tokens and cost were not measured.

These questions are also too easy to separate the strongest models. Haiku and Astra
both got every one right, so this run says nothing about how far apart they are on
hard work. A harder question set is being built.

## Run it

It needs Linux x86-64 (or WSLg on Windows), Blood and an offline Bloodshot
0.1.1 bundle. This is an early release and setup takes several steps:
see [Install and run](docs/guide.md#install-and-run).

    blood test && blood build -o evalbench
    ./hd --build
    ./hd

On Debian and Ubuntu `hd` can already mean hexdump, so use `./hd` from this folder.

## How it is made

Blood runs the scoring, the replay, the layout and the controls. A small C file
connects it to SDL2 and Cairo for the window. The glass and liquid are PNG
layers painted ahead of time by a C++ tool in `tools/`. Blood routines
import recordings, classify misses, calculate ranges and check the results.

- [Full guide](docs/guide.md): your own runs, controls, scoring rules, live runs, checks
- [Recording format](docs/recording.md)
- [Timing measurements](docs/measurements.txt)

## Licence

[MIT](LICENSE). Blood, Bloodshot, SDL2, Cairo and the fonts are separate
projects with their own licences and are not included here.
