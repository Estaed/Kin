# Resume here · R41 · 15 December 2026 Darwin

**Released privately.** [Kin](Kin.html) is a self-contained desktop experience. Run `Start-Process 'D:/Projects/Challenge26/Kin.html'` in PowerShell. Start with [the film](performance/Kin.mp4), then open [the last frame](performance/Last%20light.png) in the player.

**Decision and history.** [Sealed choice](qa/DECISION.md), [24 alternatives and trials](IDEAS.md), [blueprint](docs/blueprint.md), [capability audit](AUDIT.md), [rounds 0–41](QUALITY.md). The target is offline desktop WebGL 2 and Web Audio. Touch and screenshot recovery were also exercised on the [Android emulator](qa/r41/report.md). A physical handset and arbitrary transcoding remain outside the claim.

**Release.** The [independent clean clone](qa/r39/independent/report.md) is at `893e07fe41e7a5c08ae6638c9acf4469a46f84a8`. [37 files match](qa/r40/identity.json) the accepted distribution. The [private v1.0.0 tag](qa/r41/release.json) stays at `c7f1a332a272ed8e53208d73b1b4a5fe5585e1e4`. Later commits carry only evidence, state and handoff text. The project card and inventory are in the private vault at `245b696b`, the receipt and emulator observation at `207cd429`.

**Next step.** No pending build step or user decision. For a fresh check in D:/Projects/Challenge26, set `$env:PYTHONUTF8='1'`, run `python tools/pack.py --check` and `python tools/check.py`, then `python qa/r41/transfer.py` to read the Android captures. Keep the release tag fixed.

**Challenge boundary.** [Initial reading](qa/r0/initial.md) 7% five-hour and 20% weekly. [R41 checkpoint](qa/r41/final-quota.txt) 21% and 67%. For any further challenge round, first run `python D:/TarikOS/.brain/scripts/limit.py`. Stop at the 55-point weekly cap or if weekly exceeds 75%. Over 90% five-hour, finish the step, checkpoint and commit, then suspend through the reset plus two minutes. Keep the GPU shared, run heavy jobs serially, no paid calls or outside review, private Git only.
