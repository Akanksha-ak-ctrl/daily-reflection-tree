# Daily Reflection Tree

A deterministic, no-LLM-at-runtime end-of-day reflection tool, built for the DT Fellowship assignment. It walks an employee through three psychological axes in sequence — Locus of Control, Contribution Orientation, and Self-Transcendence — using only fixed options and fixed branching, and closes with an interpolated synthesis of the day.

## Repository layout

```
DailyReflectionTree/
├── tree/
│   ├── reflection-tree.json   # Part A — the tree as data (27 nodes)
│   └── tree-diagram.md        # Part A — Mermaid visual diagram
├── agent/
│   └── reflect.py             # Part B — deterministic CLI agent (Python, stdlib only)
├── transcripts/
│   ├── persona-1-victim-entitled-self-centric.md
│   └── persona-2-victor-contributing-altrocentric.md
├── write-up.md                # Part A — design rationale (≤2 pages)
└── README.md                  # this file
```

## Node composition (all minimums exceeded)

| Type       | Required | Present |
|------------|----------|---------|
| Total      | 25+      | 27      |
| question   | 8+       | 9       |
| decision   | 4+       | 4       |
| reflection | 4+       | 9       |
| bridge     | 2+       | 2       |
| summary    | 1+       | 1       |
| start/end  | —        | 1 / 1   |

## Running the agent

Requires Python 3.9+. No dependencies — stdlib only.

### Interactive

```bash
python agent/reflect.py
```

Pick a number 1–5 at each question prompt. The session walks automatically through reflections, bridges, and summary.

### Scripted (for transcript generation / testing)

```bash
python agent/reflect.py \
  --answers "2,3,3,2,3,1,1,1,4" \
  --transcript transcripts/my-run.md
```

`--answers` takes 1-indexed option numbers for each question node, in the order they are reached. Because the tree is deterministic, the same answer sequence always produces the same reflections and summary.

### Reproducing the two sample transcripts

```bash
# victim / entitled / self-centric path
python agent/reflect.py --answers "2,3,3,2,3,1,1,1,4" \
  --transcript transcripts/persona-1-victim-entitled-self-centric.md

# victor / contributing / altrocentric path
python agent/reflect.py --answers "1,1,1,1,1,2,2,4,1" \
  --transcript transcripts/persona-2-victor-contributing-altrocentric.md
```

## Guardrails against AI hallucination

The brief specifically asks for guardrails; here's what's in place:

1. **No LLM at runtime.** The agent is pure Python stdlib — no model calls, no network. Outputs are constructed by string interpolation into hand-written templates.
2. **Deterministic routing.** Decision nodes evaluate arithmetic comparisons over integer signal tallies; there is no randomness and no sampling.
3. **Fixed options only.** No free-text input is accepted. A scripted answer outside the allowed range is rejected.
4. **Structural validation at load time.** `agent/reflect.py` validates every node target resolves to an existing node and rejects the tree if any dangling reference is found.
5. **Whitelisted decision evaluator.** The small `when`-expression evaluator for decision nodes runs with `__builtins__={}` and a fixed environment of axis-net values and the profile string, so no arbitrary code executes.
6. **Citations limited to the brief's five sources.** The write-up and tree metadata cite only Rotter, Dweck, Campbell, Organ, Maslow, and Batson — the names provided in the assignment — rather than inventing plausible-sounding references.
7. **Graceful interpolation failure.** If a template placeholder is missing from session state, the agent substitutes `(—)` instead of crashing mid-session.

## Design write-up

See [`write-up.md`](write-up.md) for:
- Question selection rationale
- Branching design philosophy and trade-offs
- Psychological sources informing design
- Future improvements

## Diagram

See [`tree/tree-diagram.md`](tree/tree-diagram.md) for the Mermaid-rendered flow. Rendered inline by GitHub.
