# Daily Reflection Tree — Visual Diagram

Node-type legend: `((start))` · `[question]` · `{decision}` · `[/reflection\]` · `[bridge]` · `[[summary]]` · `(end)`

```mermaid
flowchart TD
    N01((N01 · start<br/>Open session))
    N02[N02 · Q: one-word day<br/>stores opening_word]
    N03[N03 · Q: hardest moment<br/>axis1 signal]
    N04[N04 · Q: what went well<br/>axis1 signal]
    N05{N05 · decide<br/>axis1 net}
    N06[/N06 · reflection<br/>external-leaning\]
    N07[/N07 · reflection<br/>internal-leaning\]
    N08[/N08 · reflection<br/>mixed\]
    N09[N09 · bridge<br/>axis1 → axis2]
    N10[N10 · Q: receiving<br/>axis2 signal]
    N11[N11 · Q: giving<br/>axis2 signal]
    N12[N12 · Q: earned vs received<br/>axis2 signal]
    N13{N13 · decide<br/>axis2 net}
    N14[/N14 · reflection<br/>entitlement-leaning\]
    N15[/N15 · reflection<br/>contribution-leaning\]
    N16[/N16 · reflection<br/>mixed\]
    N17[N17 · bridge<br/>axis2 → axis3]
    N18[N18 · Q: first face<br/>axis3 signal]
    N19[N19 · Q: good tomorrow<br/>axis3 signal]
    N20[N20 · Q: struggling teammate<br/>axis3 signal]
    N21{N21 · decide<br/>axis3 net}
    N22[/N22 · reflection<br/>self-centric\]
    N23[/N23 · reflection<br/>altrocentric\]
    N24[/N24 · reflection<br/>mixed\]
    N25{N25 · decide<br/>summary profile}
    N26[[N26 · summary<br/>interpolated synthesis]]
    N27((N27 · end))

    N01 --> N02 --> N03 --> N04 --> N05
    N05 -->|net <= -2| N06
    N05 -->|-1..+1 mixed| N08
    N05 -->|net >= +2| N07
    N06 --> N09
    N07 --> N09
    N08 --> N09
    N09 --> N10 --> N11 --> N12 --> N13
    N13 -->|net <= -2| N14
    N13 -->|-1..+1 mixed| N16
    N13 -->|net >= +2| N15
    N14 --> N17
    N15 --> N17
    N16 --> N17
    N17 --> N18 --> N19 --> N20 --> N21
    N21 -->|net <= -2| N22
    N21 -->|-1..+1 mixed| N24
    N21 -->|net >= +2| N23
    N22 --> N25
    N23 --> N25
    N24 --> N25
    N25 --> N26 --> N27
```

## Signal flow

Each question option carries 0–2 tokens like `axis1:internal` or `axis2:contribution`. The decision nodes compute a **net score per axis** (`sum(B_pole_tokens) − sum(A_pole_tokens)`) and route:

| Net    | Route           |
|--------|-----------------|
| ≤ −2   | A-pole reflection (external / entitlement / self-centric) |
| −1..+1 | Mixed reflection |
| ≥ +2   | B-pole reflection (internal / contribution / altrocentric) |

This keeps paths deterministic: the same option sequence always produces the same reflection and the same summary.

## Axis sequence

Axis 1 (control) → Axis 2 (contribution) → Axis 3 (self-transcendence). Each axis ends with a single reflection node — chosen by the decision node — before a bridge carries the user into the next axis. The final summary interpolates stored answers (`{opening_word}`, `{hard_moment}`, `{receiving}`, etc.) and per-axis verdicts, so every path surfaces a distinct synthesis without any LLM call.
