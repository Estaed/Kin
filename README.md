# Kin

![Offline](https://img.shields.io/badge/runs-offline-1f2937) ![WebGL 2](https://img.shields.io/badge/WebGL-2-1f2937) ![Web Audio](https://img.shields.io/badge/Web%20Audio-stereo-1f2937) ![Single file](https://img.shields.io/badge/player-one%20HTML%20file-1f2937)

**Draw a line, split it and watch the two halves learn to swim toward each other by ear.**

![One heart, from the split to the reunion](docs/img/heart.gif)

*Drop this GIF into Kin to start with the heart.*

Think of tearing a paper heart in two and watching both halves swim back to each other in the dark, each one listening for the other's call. You can hold one half back. When you let go, the reunion happens because they hear and swim, not because a timer says so.

- **What it does:** your stroke becomes two bodies that learn their own swimming strokes, call to each other and meet; the meeting writes your line into the final chord.
- **Why you can trust it:** no animation is scripted. Remove propulsion or block hearing and they [stop meeting](qa/r36/gate.json); every claim links to evidence in `qa/`.
- **Who decides:** you. You draw, choose the split, lead Blue away and decide when to let go.

Kin was built in one day (15 December 2026) by an AI agent working on a single laptop with local GPU training, as an open-ended capability challenge. The acoustics are synthetic and it models no real animal. No licence has been chosen yet, so all rights are reserved.

## Play

Open [Kin.html](Kin.html) in a desktop browser with hardware acceleration and sound. Everything the piece needs is in that file. From this folder in PowerShell, run

```powershell
Start-Process .\Kin.html
```

Draw one continuous stroke or pick **Use a wave**. Choose where to break it. **Set them free**.

- Hold near an edge to lead Blue away. Let go when you want them to find each other.
- Open **Inside** and block hearing. The music continues. Watch what happens to the bearings.
- Take a portrait, then save the song after they meet. Open each in a fresh window. Try changing the ending by taking over during the replay.

## The last frame

[Watch the 20-second performance with sound](performance/Kin.mp4). Then open [the last frame](performance/Last%20light.png) in Kin. Even after the fade, the dark holds the whole line. [All 1,200 frames](qa/r37/every.json) give the same starting shape. The [separate WAV](performance/Kin.wav) plays the run again.

## How they find each other

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/call-dark.png">
  <img alt="Four receivers measure one call. Amber estimates Blue at 133.4 degrees relative to its heading." src="docs/img/call-light.png">
</picture>

*This diagram can start the performance, too.*

1. Each half inherits 24 links from your stroke. A small neural network proposes motions. Both bodies try [2,178 strokes between them](qa/r36/gate.json) to improve their turns.
2. Every tick, a drag calculation gives the motion that balances force and torque. Body motion drives a visible wake.
3. They take turns calling. Four simulated receivers hear slightly different phases of the same note. Each uses that difference to locate the other. A missed approach can lead to another lap.
4. When their noses meet, the final chord carries [the shape of your line](qa/r37/spectrum.png). Its two channels supply two colors. A reversible flow of 32,768 lights brings it back.

<details>
<summary>Controls, file formats and privacy</summary>

**Enter** picks a wave, releases a pair or replays a meeting when a button does not have focus. **← / →** move the split. **I** opens Inside, **P** saves a portrait, **M** mutes Kin, **Space** pauses, **F** toggles full screen and **R** starts over. The speaker switch leaves their receivers on.

Use the folder icon or drop a file. You can also paste a screenshot as an image.

| Keep | What comes back |
|---|---|
| A portrait PNG, a supported screenshot, the GIF above or the film | Your 151-point normalized drawing and split. You can choose a new split. |
| An original stereo WAV | The drawing, split, sampled steering and hearing interruptions. Hold to take over. |

The player reads light and sound samples. **Someone with a copy can recover the mark.** Share only marks and gestures you want someone else to see. No server, microphone, camera or clipboard polling. Pasting supplies only the image you choose. Avoid personal screenshots.

Use the original files. [Many crops and insets](qa/r36/method.md) survive. Small previews, perspective, strong compression and repeated conversions can lose the line. The GIF reader uses its opening frame. A song needs an untrimmed 24 kHz 16-bit WAV. Keep a recorded pursuit under three minutes. The WAV re-simulates the performance, so individual pixels and audio samples can vary between devices.

Use a Chromium-family desktop browser. MP4 import requires H.264 playback. [Two full Android emulator screenshots](qa/r41/report.md) restored the same stroke on desktop. The software emulator missed some taps. No physical handset was tested. This is a stylized planar simulation with synthetic acoustics. It does not model a particular animal.

</details>

<details>
<summary>Break it, inspect it or build it</summary>

Node and Python with Playwright and Chromium run the local gate. No Python dependency is needed to play. From the root, use

```powershell
python tools/pack.py --check
python tools/check.py
```

After editing the source, use `python tools/pack.py` to regenerate the single-file edition. [The blueprint](docs/blueprint.md) maps the runtime and development tools.

- [Remove propulsion or hearing](qa/r36/gate.json) and see whether they reach contact.
- [Swap just the last five seconds](qa/r33/sheet.jpg) and compare [the measured light](qa/r33/splice.json). The body hashes, contact location and time stay fixed.
- Produce a picture directly from sound with `python tools/trace.py performance/Kin.wav .tmp/trace.png`. It uses NumPy, SciPy and OpenCV. It has no drawing decoder.
- [Review the render and listen](qa/r37/watch.md), [compare the learned reader](qa/r21/comparison.json) or [inspect the training run](qa/r4/learn.json).

</details>

[Independent acceptance](qa/r39/independent/report.md) · [Capability audit](AUDIT.md) · [Experiments and sources](IDEAS.md) · [Round log](QUALITY.md) · [Release notes](CHANGELOG.md)
