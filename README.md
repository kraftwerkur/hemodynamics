# Hemodynamics

Watch several models answer the same questions. Each instrument strip shares a
clock and a reply-time scale. Open a beat to read the question, the reference
and the recorded answers side by side.

![Six simulated models in the command center](docs/running.png)

[Inspect a reply](docs/answer.png) | [Narrow screen](docs/phone.png) | [Recorded run](docs/recorded.png)

The **SAMPLE** views use fictional answers, tokens, timings and prices.
Use `./hd` for the recorded Precision 40 run, `./hd --sample` for the
simulation or `./hd --follow PATH` for a growing [timeline](docs/recording.md).
The monitor itself never contacts a provider.

## Build from a clean checkout

On Linux x86-64 or WSLg install bubblewrap, util-linux, SDL2 and Cairo
development libraries and Liberation fonts. Use a host with user namespaces,
CPU cores 0 and 1 available and display :0 for interactive use. Headless
captures and checks use the same renderer. The offline Bloodshot 0.1.1
bundle supplies the [pinned viewer toolchain](monitor/version.txt).
Set these paths to your installed directories. The evaluator uses Blood 0.0.21.

    export BLOODSHOT=/opt/bloodshot
    export HD_TOOLCHAIN=/opt/blood
    export LLVM_ROOT="$HD_TOOLCHAIN/llvm/usr"
    export PATH="$HD_TOOLCHAIN/blood:$LLVM_ROOT/bin:$PATH"
    export LD_LIBRARY_PATH="$LLVM_ROOT/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
    export BLOOD_CC="$LLVM_ROOT/bin/clang"
    blood check && blood test && blood build evalbench.main -o evalbench
    ./hd --build
    (cd monitor && ./sandbox blood check && ./sandbox blood test)
    ./hd --smoke
    ./hd

Use `./hd` from this directory. The evaluator and monitor are written in
[Blood](https://github.com/anomalyco/blood), including direct SDL2 and Cairo
bindings. Build dependencies and fonts are separate installations.

## What it does

- **Scores** replies in one small program, `hd`: run, show, compare, HTML report.
- **Flags regressions** between two runs in accuracy, speed, tokens and cost.
- **Replays** recorded runs, with one to eight models.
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

The nine archived code-reading prompts appear as topic summaries. All 200
replies, reference values, timings and marks are preserved.

- [Guide and controls](docs/guide.md)
- [Recording format](docs/recording.md)

## Licence

[MIT](LICENSE). Blood, Bloodshot, SDL2, Cairo and the fonts are separate
projects with their own licences and are not included here.
