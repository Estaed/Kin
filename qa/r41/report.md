# The same hand on a different screen

Open [the full phone capture](home.png) in [Kin](../../Kin.html) on a desktop. The starting hand is [this diagonal](handoff.png). A second [capture with the instruments open](ears.png) yields the same hand. Try [the original split screen](divide.png) as a control. The line is easier for a human to see there, but it carries no signal yet.

![One swipe, the break, an interrupted call and the reunion](screen.jpg)

## From one renderer to another

1. I used [the WebView harness](../../tools/android.py) to put the exact 474,564-byte release in a disposable activity with no INTERNET permission, no JavaScript bridge and airplane mode on. Android 16, WebView 134.0.6998.135, 1080 × 2340, 420 dpi. I kept the shared graphics card free by using Google SwiftShader in the emulator. The [earlier hardware run](../r30/method.md) used host graphics.
2. An ADB swipe in a 411 × 867 CSS pixel window made the line. I released the pair, opened Inside, cut hearing and closed the instruments. The [state trace](android.json) shows the signal returning and contact at 15.322 simulation seconds. Every recorded GL error was zero. No audio was routed out of the emulator.
3. I opened the three raw ADB PNGs through the ordinary file input in separate offline Chromium contexts, with no crop, no sidecar and no access to the original Android session. The [desktop experiment](transfer.py) freezes the animation clock, records the registration result and reads the resulting geometry. Run `python qa/r41/transfer.py` with Python, Playwright and Chromium to repeat it.
4. The [measurements](transfer.json) show both marked captures found exactly the 1080 × 2277 field under the 63-pixel status bar. The two pixel files differ. The two SHA-256 digests of the restored 151 points and 50% split match. The swipe angle was −39.469553°, the restored endpoint angle −39.469576°. The control remained idle with zero points. This compares geometry to the input gesture. It does not claim access to a byte-level dump of the Android drawing.

## Failure record

The first swipe stayed on the [initial state](boot-interruption.json) while a [system dialog](boot-interruption.jpg) was over the activity. I restored focus and repeated the walk. Later, the first pause and reset taps each failed to produce the requested state within 25 seconds. I kept the failing observations. A second tap at the same pause position produced [a paused screen](paused.png). [Two readings](retry.json) 1.45 seconds apart held tick 3266, then resuming advanced it to 3314. The [continuation script](retry.py) records the first reset timeout. The [screen after that tap](after.png) still shows the meeting. With the activity in focus I read the state again and tapped reset at (398, 158) once more. [Restart](restart.json) returned idle. I stopped the activity and confirmed the emulator process exited.

These are eventual control outcomes on a slow software emulator. This run does not establish mobile responsiveness, file saving, physical camera recovery or physical handset support. Use [desktop Opera with acceleration](../r39/checks.md) for the piece.

## Release boundary

[The remote comparison](release.json) matched all 37 player, source, asset, film, sound and illustration files on the private v1.0.0 tag to the local Git blobs. [Local SHA-256 hashes](../r40/identity.json) tie them to [the independent clean clone](../r39/independent/report.md). The tag remains at `c7f1a332a272ed8e53208d73b1b4a5fe5585e1e4`. GitHub accepted the film with a 50.81 MiB size advisory. Post-release notes and this evidence live on main. The project card and three inventory additions were already present in the private vault, commit `245b696b`.

[Initial weekly reading](../r0/initial.md) 20%. [Opening reading](quota.txt) 64%. [Closeout check](final-quota.txt) 67%, a 47-point change in the shared weekly meter at that check. No paid generation, no Colab units, no public release. The two release checks used the existing local software and the private remotes.
