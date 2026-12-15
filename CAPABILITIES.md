# Capability map · 15 December 2026

This is the workspace map for Kin. Start with the [audit](AUDIT.md) for the decisions. The machine inventory in TarikOS was current at the start. This pass records differences and the operations the piece actually needed. A local pathname, a registered connection and a successful operation are different levels of evidence.

## From the workshop into the work

| Layer | What was present | What was exercised |
|---|---|---|
| Hardware | Windows 11, Ryzen 7 250, 8 cores, 16 threads, 31.3 GiB usable RAM. RTX 5060 Laptop 8 GB and Radeon 780M. | [Real GPU readback](qa/r0/machine.json), [CUDA](qa/r0/cuda.json), [Radeon](qa/r16/opera.json) and [OptiX](qa/r26/optix.json). One heavy GPU job at a time. |
| Python and numeric tools | Python 3.13, CPU torch in the main interpreter, separate CUDA torch 2.14.1+cu130 environment, uv cache, NumPy, SciPy, OpenCV, Pillow. | [Wave and physical experiments](qa/r1/spikes.py), [384,000 training examples](qa/r4/learn.json), [pixel reader training](qa/r21/fit.json), [JPEG export and reload](qa/r23/photo.json), [waveform alignment](qa/r25/master.json). No new shared dependency. |
| Runtime | Node, PowerShell, Chromium, Playwright, Opera, WebGL 2, WebGPU, Web Audio, local file access. | [Offline browser and Node checks](qa/r28/gate.json). [Blackwell WGSL result](qa/r0/machine.json) 31² = 961 with float targets and shader-f16 support. [The first shell failed at requestDevice](qa/r0/initial.md). |
| Media | FFmpeg and ffprobe with software and hardware encoders, HyperFrames, Blender 5.2.3, local speech and music runtimes, a source copy of Earshot. | [H.264 and stereo AAC](qa/r25/master.json), [frame-by-frame decode](qa/r25/every.json), [five optical strengths plus a control](qa/r24/cost.md), [Cycles study](qa/r26/materials.md), [actual listening and observation](qa/r25/watch.md). |
| Memory | Project cards and code, dictionary, skill references, reusable fonts and tokens, indexed concepts, past failures, production records, automation scripts. | [139 source fingerprints](qa/r0/read.json) include 73 distinct skill files, 10 technical references, one dictionary, 16 eligible project cards, 22 lessons and 17 project files. Work touching excluded material was omitted. Only craft, software and original nonpersonal art entered the output. |
| Retrieval and models | Hugging Face snapshots, Ollama on localhost, existing CUDA environments and local model executables. | [Cache census and local BGE](qa/r0/machine.json), [DINOv2 and gradients](qa/r0/cuda.json), two task-specific networks. Model inventory below. |
| Interaction | Logged-in Opera, local developer tools, Android SDK, fare, Dexter and the desktop controller. | [Isolated Opera profile](qa/r16/opera.json), [responsive browser](qa/r23/photo.json), [Android 16 WebView on an isolated emulator](qa/r30/android.json), [keyboard and pointer transitions](qa/r28/after.json). No personal browser or account data needed. |
| Coordination | Git, GitHub CLI, Codex, Claude, local quotas, private project bootstrap and brain receipts. | [Candidate mechanism comparison](IDEAS.md), [sealed choice](qa/DECISION.md), [round log](QUALITY.md), [resume point](STATE.md). The release has no agent, model server or account dependency. |

## Models and caches

[File-level survey](qa/r0/machine.json) lists every one of the 29 Hugging Face snapshot roots seen. Twenty-five had at least one recognized weight file larger than 1 MB. This is a presence check. An incomplete set of shards can still meet it. The four exceptions were an Alibaba implementation folder, BGE-M3, OWLv2 large and Whisper small.en. Local Ollama served BGE separately. A PowerShell link with an apparent size of zero can point to a nonempty file. The inventory now includes the follow-the-link check and the full Chromium route for WebGPU.

- **Vision** includes DINOv2 small and base, a DINOv3 family checkpoint, SigLIP 2, BioCLIP 2, SAM 2.1, OWLv2, Grounding DINO, OmDet and regional detection weights. A real offline DINOv2-small batch on the RTX returned 2 × 257 × 384. No claim that every detector loaded.
- **Language and search** include Qwen 3.5 at three snapshot sizes, EmbeddingGemma, multilingual E5 and local Ollama entries for BGE, Qwen3 embedding, Qwen3 8B, Qwen3.5 9B and Nomic. Three BGE queries returned 1,024-dimensional embeddings. Their cosine similarities to the first were 1.000, 0.733 and 0.442. That tiny check establishes execution. Retrieval quality would require a separate benchmark.
- **Audio** includes multilingual Whisper variants, VoxCPM2, a Turkish voice model, Chatterbox and an independent ACE Music V1 Flash runtime. The baseline notes a PyAV decoding mismatch and a missing CLAP cache in Earshot. Both observations predate this release.
- **New local inference** uses [the policy](src/policy.js) for inverse movement and [the patch model](src/retina.js) for optical recovery. The CPU runs both without a library. The renderer has no access to photographs, microphones, remote model endpoints or the vault.

## Working knowledge

[The source list](qa/r0/read.json) identifies files by group and digest. The 18 workshop skills span design, mechanism drawing, visual explanation, production review, research, coordination, quota, project planning, training and handover. The other 55 cover the system, installed plugins and artifact templates. Reading a skill did not authorize its external actions.

| Existing evidence | Choice it changed here |
|---|---|
| Afterimage and its reviews | A new three-view object would repeat an earlier success. Reject it. Carry over the discipline of reading GPU state back and intervening on one element. |
| Evolve and the candidate-diversity lesson | Search different mechanisms first. During play keep three candidate strokes for each requested turn and evaluate the actual motion. |
| Scalpel and the lesson about correlated failure | Intervene on the communication channel. Keep a silent receiver and a reversed one. Measure both the full packet and the wrong bits, then compare readers on identical held-out drawings. |
| FishNT production lessons | Separate training examples, runtime bodies and nuisance tests. Record the GPU and the target file's decoded behavior. |
| Studio, WhatIf and timing failures | The picture and the notes advance from a single simulated clock. Measure timing after encoding. Hear the file with its ending. |
| Mechanical and design toolkit | Read actual GPU vertices for the 3D study. Use the same signal for the sensor graphic and check the graphic by feeding it back to the player. |
| Project bootstrap, quota and receipt scripts | Persist the experiment and its limits across sessions. Keep the private production history apart from the portable work. |

The setup supplies a particular history of experiments and a path for taking an output apart. It does not give exclusive access to the underlying mathematics. A fresh session could reproduce the methods from the source in this repository.
