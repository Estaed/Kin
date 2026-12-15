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

Play Kin.html. Start index.html for development. Use tools for repeatable experiments and capture, qa for evidence by round, design for visual intent and deviations. The release gate runs from the root with python tools/check.py. Require local startup, a real arbitrary drawing, steering, loss of propulsion under a control, contact by motion, audio after a gesture, keyboard and touch. Judge anatomy, motion, readability, framing and the sound of contact in the actual scene.

## Decisions · 15 December 2026

- The experience takes place on one stage. A second dashboard would compete with the moment the two halves meet.
- Use a reduced planar drag law. It admits a decisive control and supports repeated training. No claim of a full fluid solution or modelling any particular species.
- A live drawing is authored locally. No hosted model, personal corpus, capture device or user account belongs in v1.
- See [the choice](../qa/DECISION.md) and [the alternatives](../IDEAS.md).

## Release implementation

The split chooses sample 38 through 112 of 151. Each half learns nine signed turn commands. The bodies solve planar force and torque at 90 Hz. Initial separation has a shared axis. During pursuit the velocity controller has its own state and the estimates from four synthetic receivers. A held pointer supplies Blue a new target. World-space distances enter the acoustic environment, camera, diagnostic display and contact test. Contact requires the nose tips to be closer than 0.16 length units. Neither a timer nor a distance easing function can end pursuit.

| Source in src | Role |
|---|---|
| water, mind, policy, tide, song | Geometry, drag, learned prior, trial selection, control, sound propagation and sensing |
| deep, lens, organism, current | WebGL 2 anatomy and light. Float targets enable the separate 512 × 512 projected wake. |
| score, record | Event synthesis, signed gesture samples at 30 Hz, hearing blocks, 48 orthogonal carriers, extended Hamming and CRC in 24 kHz WAV |
| overtone, spectrum, after | Stereo line engraving and analysis, then reversible integer transport. When loading a recording the return comes from its last five seconds. Playback synthesizes the audible score locally. |
| portrait, retina, parity, register | 620 bytes, four shortened Reed–Solomon words, a rate 1/3 convolutional code, learned soft decisions and Viterbi. Lost borders use the second harmonic and known jitter. |
| main, listener, kin.css | One accessible stage with optional instruments, gestures, pause and local file exchange |

### Development

The player contains its own weights and fonts. Keep changes in source. Regenerate Kin.html with `python tools/pack.py`. The local gate needs Node, Python, Playwright and its full Chromium executable. The wider lab uses FFmpeg, NumPy, OpenCV, SciPy and optional CUDA PyTorch. Vertex recovery needs WebGL transform feedback. The diagram also uses Blender and the local obje kit, whose path can be set through KIN_OBJE. These production dependencies stay outside the distribution.

From a clean clone, use a fresh directory for reports. Start with the read-only tests. The full-frame test takes the MP4 and WAV in performance and writes a comparison under qa.

```powershell
python tools/check.py
New-Item -ItemType Directory -Force qa/local | Out-Null
node tools/every.cjs local
python tools/open_film.py local performance
python tools/trace.py performance/Kin.wav .tmp/trace.png
```

`python tools/take.py .tmp/new --width 1920 --fps 60` captures a new cut. Compare it before replacing the release. Historical lab scripts in tools reproduce individual experiments, some with fixed paths to their original evidence directories or scratch inputs. Training changes the exported weights. Use a disposable clone for those jobs. See [the audit](../AUDIT.md) for measured effects and limits.
