# Kin

A single offline work for a person at a laptop. A drawn line develops a body. Split it and the two pieces learn how to move independently toward each other. Divert one by holding a light. A reunion must be caused by the two moving bodies.

## Riskiest assumption

On 15 December 2026 the simplified stroke trial reached 562/576 fixed targets, zero on reversed bearings. Real shape transitions can undo that success. Test varying curvature, separation and no propulsion in the runtime before relying on the effect.

## Stack and layout

| Part | Version | Reason |
|---|---|---|
| Browser | Chromium family, WebGL 2 and Web Audio | Offline, low latency, hardware accelerated, no installation |
| JavaScript | ES2022, classic scripts in src | Same solver in a browser and Node, including on file URLs |
| Training | PyTorch 2.14.1+cu130, RTX 5060 | Many small bodies can be evaluated in one batch. Ship the result locally. |
| Evidence | Python 3.13, Playwright 1.62, Node 26 | Direct file load and headless physics trials |

Start index.html. Use tools for repeatable experiments and capture, qa for evidence by round, design for visual intent and deviations. The release gate runs from the root with python tools/check.py. Require local startup, a real arbitrary drawing, steering, loss of propulsion under a control, contact by motion, audio after a gesture, keyboard and touch. Judge anatomy, motion, readability, framing and the sound of contact in the actual scene.

## Decisions · 15 December 2026

- The experience takes place on one stage. A second dashboard would compete with the moment the two halves meet.
- Use a reduced planar drag law. It admits a decisive control and supports repeated training. No claim of a full fluid solution or modelling any particular species.
- A live drawing is authored locally. No hosted model, personal corpus, capture device or user account belongs in v1.
- See [the choice](../qa/DECISION.md) and [the alternatives](../IDEAS.md).
