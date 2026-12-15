"""Independent release acceptance. Run with: python acceptance.py /path/to/clean-checkout."""
import argparse
import hashlib
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory
import wave

from playwright.sync_api import sync_playwright


LINE = [(271, 439), (310, 408), (339, 384), (365, 373), (399, 371),
        (429, 385), (470, 416), (512, 430), (548, 425), (588, 401),
        (623, 382), (665, 388), (707, 414), (745, 451), (780, 454)]
TICK = """(n) => {
  for (let i=0; i<n && !pair.contact; i++) tick();
  paint();
  return {
    ticks: pair.ticks, contact: pair.contact, meeting: pair.meeting ?? null,
    gap: pair.gap ?? null, positions: pair.kids.map(k => k.pos),
    phase: pair.kids.map(k => k.w.phase),
    designs: pair.kids.map(k => k.w.body.hash),
    trained: pair.kids.map(k => k.mind.generation),
    aim: pair.aim, guidedSamples: moves.filter(Boolean).length,
    callCount: pair.calls.filter(c => c.hearing).length,
    mode, gl: lens.gl.getError(), audio: music?.ac.state
  };
}"""
MOTION_CHECK = "Both swimmers must translate under their own strokes"


def digest(value):
    return hashlib.sha256(value).hexdigest()


def add_page(browser, path, errors, network):
    context = browser.new_context(viewport={"width": 1056, "height": 704}, offline=True)
    def block(route):
        network.append(route.request.url.split(":", 1)[0])
        route.abort()
    context.route("http://**/*", block)
    context.route("https://**/*", block)
    page = context.new_page()
    page.set_default_timeout(15000)
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(path.as_uri())
    page.wait_for_function("mode === 'idle'")
    page.evaluate("requestAnimationFrame = () => 0")
    page.wait_for_timeout(50)
    return page


def draw(page):
    page.mouse.move(*LINE[0])
    page.mouse.down()
    for x, y in LINE[1:]:
        page.mouse.move(x, y, steps=3)
    page.mouse.up()
    page.wait_for_function("mode === 'divide'")
    for _ in range(4):
        page.keyboard.press("ArrowRight")
    info = page.evaluate("({points: drawing.length, left: drawing[0], right: drawing.at(-1), cut, line: JSON.stringify([drawing,cut])})")
    assert info["points"] == 151 and info["left"][0] < -0.7 < 0.7 < info["right"][0], info
    assert abs(info["cut"] - 0.58) < 1e-9, info
    page.locator("#split").click()
    return info


def move_check(start, after):
    shifts = [math.dist(a, b) for a, b in zip(start["positions"], after["positions"])]
    assert min(shifts) > 0.20, f"{MOTION_CHECK}: observed {shifts}"
    return shifts


def meet(page):
    info = page.evaluate(TICK, 2900)
    assert info["gl"] == 0 and info["mode"] == "meet", info
    assert 3 < info["contact"] <= 32 and info["gap"] < 0.16, info
    assert min(info["trained"]) >= 12 and info["callCount"] > 20, info
    assert info["audio"] == "running", info
    assert "Together" in page.locator("#prompt").inner_text()
    return info


def reopen(page, file, expected_mode):
    page.keyboard.press("r")
    page.locator("#file").set_input_files(file)
    page.wait_for_function("(target) => mode === target || (mode === 'idle' && !$('notice').hidden)", arg=expected_mode)
    actual = page.evaluate("({mode, notice: $('notice').hidden ? '' : $('notice').textContent, line: JSON.stringify([drawing,cut])})")
    assert actual["mode"] == expected_mode, {"file": file.name, "notice": actual["notice"]}
    return actual


def crossing_count(path):
    # Count strictly transverse intersections between nonadjacent segments.
    def side(p, q, r):
        return (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
    return sum(side(a,b,c)*side(a,b,d) < 0 and side(c,d,a)*side(c,d,b) < 0
               for i, (a,b) in enumerate(zip(path, path[1:]))
               for c,d in zip(path[i+2:], path[i+3:]))


def run(browser, root, tmp):
    packed = root / "Kin.html"
    html = packed.read_bytes()
    errors, network = [], []
    log = {"packed_html_sha256": digest(html)}
    page = add_page(browser, packed, errors, network)
    line = draw(page)
    initial = page.evaluate(TICK, 0)
    assert len(set(initial["designs"])) == 2, initial
    approach = page.evaluate(TICK, 255)
    log["unassisted_displacement"] = move_check(initial, approach)
    idle_held_interval = page.evaluate(TICK, 117)
    naturally = meet(page)
    page.context.close()

    page = add_page(browser, packed, errors, network)
    assert draw(page)["line"] == line["line"]
    assert page.evaluate(TICK, 255) == approach
    page.mouse.move(260, 269)
    page.mouse.down()
    turned = page.evaluate(TICK, 117)
    changes = [math.dist(a, b) for a,b in zip(turned["positions"], idle_held_interval["positions"])]
    assert turned["aim"] and turned["guidedSamples"] >= 35 and changes[0] > 0.12, (turned, changes)
    page.mouse.up()
    released = page.evaluate(TICK, 12)
    assert released["aim"] is None, released
    guided = meet(page)
    assert guided["contact"] != naturally["contact"] or guided["meeting"] != naturally["meeting"]
    log["stroke"] = {"input_vertices": len(LINE), "render_spine_points": line["points"],
                     "cut": line["cut"], "body_ids": initial["designs"]}
    log["intervention"] = {"at_tick": approach["ticks"], "held_for_sim_seconds": 117/90,
                           "released_aim": released["aim"], "aim_samples": turned["guidedSamples"],
                           "positional_change_vs_unassisted": changes}
    log["natural"] = naturally
    log["guided"] = guided

    with page.expect_download() as download:
        page.locator("#save").click()
    artifact = tmp / "exported.wav"
    download.value.save_as(artifact)
    with wave.open(str(artifact)) as wav:
        log["export"] = {"bytes": artifact.stat().st_size, "channels": wav.getnchannels(),
                         "rate": wav.getframerate(), "frames": wav.getnframes()}
        assert wav.getnchannels() == 2 and wav.getnframes() > wav.getframerate() * 10
    page.context.close()

    page = add_page(browser, packed, errors, network)
    assert reopen(page, artifact, "swim")["line"] == line["line"]
    restored = meet(page)
    for field in ("contact", "meeting", "designs", "guidedSamples", "gap"):
        assert restored[field] == guided[field], (field, restored, guided)
    log["export"]["replay_matches"] = True
    log["export"]["replayed_guided_samples"] = restored["guidedSamples"]
    page.context.close()

    page = add_page(browser, packed, errors, network)
    files = {"performance/Kin.wav": "swim", "performance/Kin.mp4": "divide",
             "performance/Last light.png": "divide", "docs/img/call-dark.png": "divide",
             "docs/img/call-light.png": "divide", "docs/img/heart.gif": "divide"}
    log["release_media"] = {}
    for name, expected in files.items():
        media = reopen(page, root / name, expected)
        path, cut = json.loads(media["line"])
        log["release_media"][name] = {"mode": media["mode"], "points": len(path), "cut": cut,
                                     "shape_digest": digest(media["line"].encode()),
                                     "transverse_crossings": crossing_count(path),
                                     "endpoint_gap": math.dist(path[0], path[-1])}
        assert len(path) == 151
    page.context.close()
    signatures = [item["shape_digest"] for item in log["release_media"].values()]
    assert len(set(signatures[:-1])) == 1 and signatures[-1] != signatures[0], log["release_media"]
    assert log["release_media"]["performance/Kin.mp4"]["transverse_crossings"] >= 1
    assert log["release_media"]["docs/img/heart.gif"]["transverse_crossings"] == 0

    target = b"w.advance(tau*dt*k.speed,k.mind.command(k.turn),this.ratio,.09,this.grow)"
    replacement = b"const [qaX,qaY]=[w.x,w.y]; " + target + b"; w.x=qaX; w.y=qaY"
    assert html.count(target) == 1
    mutant = tmp / "Kin-motion-control.html"
    mutant.write_bytes(html.replace(target, replacement))
    page = add_page(browser, mutant, errors, network)
    assert draw(page)["line"] == line["line"]
    mutant_initial = page.evaluate(TICK, 0)
    mutant_after = page.evaluate(TICK, 255)
    assert mutant_after["mode"] == "swim" and mutant_after["gl"] == 0 and mutant_after["callCount"] > 0
    assert mutant_initial["phase"] != mutant_after["phase"] and mutant_after["designs"] == initial["designs"]
    try:
        move_check(mutant_initial, mutant_after)
    except AssertionError as error:
        assert str(error).startswith(MOTION_CHECK)
        log["negative_control"] = {"normal_assertion_rejected_mutation": str(error),
                                   "body_motion_phase_advanced": True,
                                   "successful_calls": mutant_after["callCount"],
                                   "gl": mutant_after["gl"]}
    else:
        raise AssertionError("Disabled translation passed ordinary motion assertion")
    assert page.evaluate(TICK, 2900)["contact"] == 0
    log["negative_control"]["contact"] = 0
    page.context.close()

    assert not errors and not network, (errors, network)
    log.update(page_errors=errors, http_attempts=network, verdict="pass")
    return log


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    root = parser.parse_args().checkout.resolve()
    scratch = Path(__file__).resolve().parent.parent
    with TemporaryDirectory(prefix="browser-test-", dir=scratch) as folder, sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chromium",
                                     args=["--use-angle=d3d11", "--force_high_performance_gpu"])
        try:
            print(json.dumps(run(browser, root, Path(folder)), indent=2))
        finally:
            browser.close()

