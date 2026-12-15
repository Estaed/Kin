# Give the same call sheet to a local orchestra

I transcribed the 64 calls of the demonstration into [a D-major score](call.abc) with six attacks per second, using quantized prelude and release cues. ACE Music V1 Flash 0.1.0 ran in a dedicated local library and process on the RTX 5060, staged vLLM MXFP8, CUDA PyTorch DiT and decoder, audio budget 5.4 GiB, offline model cache. The [request](prompt.txt) specified two marimbas, bowed low strings and a quiet ending. The [actual plan](plan.json) substituted piano and a solo cello. Seed 3421. The cold process was ready after 189.27 seconds, produced its 960,000 samples at 292.37, then exited. Its port reported no running service. The RTX reported 818 MiB in use and 0% utilization. No project model was left resident.

I auditioned [the alternative](alternative.flac) against the same film via Codex Video Understanding. The rounded, almost wooden plucks are lovely. A string melody asserts itself around the halfway mark, several seconds before contact. It competes with the interaction and the piece cuts off on an active phrase. The [current score](../../performance/Kin.mp4) leaves the first three seconds more spacious and reserves its brightest chord for physical contact. It can do the same after an intervention lasting an unknown time. Prefer the local event score.

## Timing check

The first [spectral flux check](timing.json) recognized a pulse train. With overlapping sustained notes it ranked the reference below an off-tempo metronome. I discarded that metric. The last half-second RMS values still explain why the model’s track sounds abruptly cut.

The [second test](../../tools/notes.py) asks how well the written pitches follow the clock. It compares the fraction of spectral energy at each expected fundamental relative to all the distinct requested fundamentals in 125 ms Hann windows. Each recording is AAC at 48 kHz, 192 kbps before the same mono conversion. For each recording, shuffle the same notes a thousand times without changing the windows. This is a test of score fidelity at an exact time, sensitive to octaves and shifts. It cannot assess musical taste.

| Input | Mean fraction | Shuffled | Shuffles beaten |
|---|---:|---:|---:|
| Ideal | .994 | .137 | 1,000 |
| Reversed sequence | .063 | .138 | 31 |
| Silence | .000 | .000 | 0 |
| Responsive performance | .212 | .093 | 1,000 |
| ACE take | .145 | .129 | 720 |

[Measurements](notes.json) cover one take. The guest can change the moment of reunion. Even a perfectly timed fixed score would give up that property.
