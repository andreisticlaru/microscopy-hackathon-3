# Every harness version

All versions of our agent harness, in the order they were built. Versions that ran on the real data with an API key are in [`../registry/`](../registry/README.md), with their prompts, configuration and runs. The others are in this folder. Together they show how the harness developed.

| Version | Commit and git tag | What it is | Did it run? | Where |
|---|---|---|---|---|
| v0.1 | `ce82c0a`, `harness-v0.1` | First skeleton: one prompt, fake proposer, fake score | Only its self-check | [`v0.1/`](v0.1/) |
| v1.0 | `288621c`, `harness-v1.0` | Fixed pipeline on LangChain: main, researcher, critic and analyst; B3 has a model per role | Only tests with a fake model | [`v1.0/`](v1.0/) |
| v2.0 | `4283c3a`, `harness-v2.0` | First loop v2: one free agent per track chooses its own order, plus a critic | Never with an API key | [`v2.0/`](v2.0/) |
| v1.1 | `90e39e9`, `harness-v1.1` | v1.0 with fixes from PR #47: evidence is accepted, 4 literature calls, GPU wait limit | 22 dry runs | [`v1.1/`](v1.1/) |
| v1.2.0 | `27d829f`, `harness-v1.2.0` | Cites passages for and against; the critic checks uncited claims | Yes, Colab L4: B2 twice, B3 once | [registry](../registry/versions/v1.2.0/) |
| v1.2.1 | `3923a17`, `harness-v1.2.1` | v1.2.0 with two logging fixes, same behaviour | Yes, V100: B2 and B3 | [registry](../registry/versions/v1.2.1/) |
| v1.3 | `9adde92`, `harness-v1.3` | New skills, briefing and state text after the v1.2 runs | Never; became part of v3.0.0 | [`v1.3/`](v1.3/README.md) |
| v3.0.0 | `9265960`, `harness-v3.0.0` | Loop v2 with sub-agents, memory, a research phase and 2 to 3 cards per try | Yes, Colab A100: B2 once, B3 twice | [registry](../registry/versions/v3.0.0/) |

v2.0 was built between v1.0 and v1.1, which is why the numbers are not in order. The folders of v1.1 and v1.3 also hold the v2 code of that time; both are versions of the v1 loop.

Also here:

- [`t7-skill-library/`](t7-skill-library/README.md): all 26 skills we wrote for loop v2, with the review of each. v3.0.0 uses some of them; the rest never ran.
- [`v1.2-figures/`](v1.2-figures/): two figures of the v1.2.0 runs on the validation images.

## Read or run an old version

The folders hold the agent code, skills, briefing, menu and literature tool, for reading and comparing:

```bash
git diff --no-index harness/older-versions/v1.0 harness/older-versions/v1.3
```

They are not complete programs. To run a version, check out its tag, which has the whole repository as it was:

```bash
git fetch --tags
git worktree add ../mh3-v1.2.1 harness-v1.2.1
```

These files are a record: don't edit them. Links inside them point to where files were at the time.
