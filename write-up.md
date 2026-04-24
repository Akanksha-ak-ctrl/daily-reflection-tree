# Daily Reflection Tree — Design Write-up

## 1. Question selection rationale

The three axes (Locus of Control, Contribution Orientation, Self-Transcendence) are each surfaced by **three questions that triangulate** rather than restate the construct, because a tired employee can easily "game" a single direct question. Each axis's three questions sit at different angles to the construct:

| Axis | Q1 – Retrospective (what happened) | Q2 – Reciprocal (what you gave / received) | Q3 – Framing (how you interpret) |
|------|------------------------------------|---------------------------------------------|----------------------------------|
| **Axis 1 — Control** | N03 the hardest moment — attribution | N04 what went well — attribution of the positive | (implicit in the pair: do the negative and positive attributions match?) |
| **Axis 2 — Contribution** | N10 inner response to being helped | N11 what you gave beyond what was required | N12 earned vs. received framing of wins |
| **Axis 3 — Self-Transcendence** | N18 first face imagined in tomorrow | N19 what would make tomorrow "good" | N20 first move when a teammate is visibly struggling |

This design echoes the construct-validity logic of Rotter's **I-E scale** (multiple forced-choice items per construct) and Campbell's **Psychological Entitlement Scale** — no single item carries the judgment; the tally of signals does.

The **opening question (N02)** deliberately does not carry a signal. Its purpose is twofold: (a) lower the activation cost of the first real question by letting the user produce a word, and (b) capture a token (`{opening_word}`) that is interpolated later to ground the reflection in the user's own language.

Options were written to **avoid leading framings**. For example, N03's "A choice I made that I'd now make differently" is not "something I failed at" — the former invites reflection, the latter invites shame. The tree's tone throughout aims at **"wise colleague," not coach or therapist**, per the brief's no-moralizing constraint.

## 2. Branching design philosophy and trade-offs

**One reflection per axis, not one per question.** I considered routing after every question but rejected it: it triples the number of reflection nodes without increasing insight, and it interrupts the rhythm of a tired user. Instead, each axis has three questions that each contribute 0–2 signal tokens, and a single decision node at the end of the axis routes to one of three reflections (A-pole, B-pole, or mixed). This keeps the tree at 27 nodes while still producing up to **27 distinct reflection combinations** (3 × 3 × 3 × summary interpolation).

**Signal weights encode option strength.** Strong-signal options (e.g. N03's "A choice I made that I'd now make differently") contribute two tokens to the same pole; weaker-signal options contribute one; genuinely neutral options (e.g. "Honestly, it was more draining than hard") contribute zero. This lets a user who answers with one clear and two neutral choices still route cleanly, while a user whose answers are split ends up in the "mixed" path — which is the honest outcome, not a consolation prize.

**Routing thresholds.** `net ≥ +2` routes to the B-pole (internal / contribution / altrocentric), `net ≤ −2` to the A-pole, anything in `[−1, +1]` to the mixed reflection. The threshold of ±2 (not ±1) ensures at least two options must agree to earn a directional verdict — a guardrail against over-committing to a path on a single strong answer.

**Why three reflections per axis, not two.** A purely binary (victim / victor) reflection would force users into either pole. Most people's days are mixed; the "mixed" reflection (N08, N16, N24) honours that without being a wishy-washy summary — each explicitly names the tension and asks a different question than the pole reflections do.

**Interpolation over generation.** The summary (N26) pulls stored tokens (`{opening_word}`, `{hard_moment}`, `{receiving}`, etc.) and per-axis verdict phrases from a lookup table. This is deliberately **dumb string interpolation** — identical answer paths always produce identical output, which is the strongest guardrail against hallucination in a reflection tool.

**Trade-off I accepted.** The three-question-per-axis design means a session is ~9 real decisions plus reflections, which is longer than a 3-question version but shorter than a full ipsative questionnaire. For a 7pm-tired user this is the narrow usable band.

**Trade-off I deferred.** The tree does not yet personalise question order (e.g. skipping Axis-3 Q3 if Q1 and Q2 already strongly agree). That would be a next iteration — it would shorten sessions for high-conviction users without hurting construct validity.

## 3. Psychological sources informing design

All citations below are the five sources **the assignment brief itself names**; no external references are invented.

- **Rotter, J. B. (1966)** — Locus of Control (I-E scale). Informs Axis 1's attributional framing: does the user locate cause for today's events internally or externally? The paired N03/N04 design mirrors Rotter's forced-choice item construction.
- **Dweck, C. S. (2006)** — Mindset. Informs the phrasing of the "internal" pole as growth-oriented rather than self-blaming ("a gap in my own preparation I noticed" rather than "I failed at something").
- **Campbell, W. K. et al. (2004)** — Psychological Entitlement Scale. Informs Axis 2's A-pole. N10's "I expected it — that's their job" and N12's "Most of what went right, I earned" are light paraphrases of the entitlement frame.
- **Organ, D. W. (1988)** — Organizational Citizenship Behavior. Informs Axis 2's B-pole — contribution is defined as effort **beyond role**, which is why N11 asks specifically what the user gave "that wasn't strictly required."
- **Maslow, A. H. (1969)** — Self-Transcendence (Theory Z). Informs Axis 3's altrocentric pole as caring about outcomes beyond the self.
- **Batson, C. D. (1991)** — Empathy-Altruism / perspective-taking. Informs N20 ("if someone on your team is struggling…") — this is a perspective-taking probe, not an abstract attitude probe.

## 4. Future improvements

1. **Adaptive length.** Skip Axis-3 Q3 when Q1 and Q2 already agree strongly. Shaves ~20% of session time for high-conviction users.
2. **Return-user paths.** Store per-user tendencies over time; if someone has landed "external" five days running, add a gentle pattern-level reflection. This is state *across* sessions, not an LLM — still deterministic.
3. **Cultural translation.** Some option framings (particularly Axis 2's entitlement pole) read differently across cultures. A v2 would localize the options rather than just translate.
4. **Option-level validation.** Run the tree with a sample of employees and check which options are never selected — dead options indicate leading framings that respondents won't touch.
5. **Separate reflection from diagnosis.** The summary currently names the axis verdict ("leaning internal"). A gentler v2 might hide the verdict and only surface the reflection, removing any residual scoring feel.

---

**Constraint check.** The final tree is deterministic (no randomness, no LLM), uses fixed options only, contains 27 nodes (9 question / 4 decision / 9 reflection / 2 bridge / 1 summary / 1 start / 1 end), and walks Axis 1 → 2 → 3 sequentially. See [`tree/reflection-tree.json`](tree/reflection-tree.json) for the data file and [`tree/tree-diagram.md`](tree/tree-diagram.md) for the diagram.
