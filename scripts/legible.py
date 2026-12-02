#!/usr/bin/env python3
# onetake · © 2026 Patrick (github.com/feitangyuan) · PolyForm Noncommercial 1.0.0 · lineage otk-7f3e1c
"""legible.py — is every word the viewer must read readable while it is meant to be read, and is it clear of what sits
on top of the picture? Samples a comp's `window.__legible(t)` at 10 Hz and prints, per word, its worst moment
(em height in px, squash = on-screen height / width of an em square, inFrame), FAIL lines under the thresholds, and with
--zones the words that pass under a screen box that another layer will cover (a subtitle band, a speaker window).

  python3 scripts/legible.py /abs/path/comp.html                       # WebGL on the GPU, viewport 1920×1080
  python3 scripts/legible.py /abs/path/comp.html --zones zones.json    # + COVER lines for those boxes
  python3 scripts/legible.py /abs/path/comp.html --px 24 --squash 0.6 --size 1440x1080 --cpu

zones.json: {"subtitles": [x0, y0, x1, y1], "speaker": [x0, y0, x1, y1]} in fractions of the frame (0–1).

The contract (references/3d.md § text in the world): `__legible(t)` seeks to comp time t and
returns [{word, px, squash, inFrame, pts}] for each word inside its read window — from when it has typed to when the
beat moves on — where pts are the screen points ([x, y] or null) to test against the zones. Words outside their read
window are not listed. What one accepted video held: ≥ 24 px and ≥ 0.6 everywhere, 40–80 px / 0.7–0.9 after its fixes.
This sees size and angle, not occlusion: look at a full-size still for anything printed near objects that pass in front.
"""
import argparse, asyncio, json, pathlib


async def main(a):
    from playwright.async_api import async_playwright
    W, H = (int(v) for v in a.size.lower().split("x"))
    zones = {}
    if a.zones:
        Z = json.loads(pathlib.Path(a.zones).read_text(encoding="utf-8"))
        zones = {k: (v[0] * W, v[1] * H, v[2] * W, v[3] * H) for k, v in Z.items() if isinstance(v, list)}
    covered = lambda pts: [z for z, (x0, y0, x1, y1) in zones.items() if any(p and x0 <= p[0] <= x1 and y0 <= p[1] <= y1 for p in pts)]
    args = [] if a.cpu else ["--use-angle=metal", "--enable-gpu", "--ignore-gpu-blocklist"]
    async with async_playwright() as p:
        b = await p.chromium.launch(args=args); pg = await b.new_page(viewport={"width": W, "height": H})
        await pg.goto(pathlib.Path(a.comp).resolve().as_uri()); await pg.evaluate("window.__ready")
        dur = await pg.evaluate("window.__meta.dur")
        worst, cov, fails = {}, {}, 0
        for i in range(int(dur * 10)):
            t = i / 10
            for k in await pg.evaluate(f"window.__legible({t})"):
                w = worst.get(k["word"]); bad = k["px"] < a.px or k["squash"] < a.squash or not k.get("inFrame", True)
                if w is None or k["px"] * k["squash"] < w[1]["px"] * w[1]["squash"]: worst[k["word"]] = (t, k)
                if bad and "FAIL " + k["word"] not in worst: worst["FAIL " + k["word"]] = (t, k); fails += 1
                z = covered(k.get("pts") or [])
                if z: cov.setdefault(k["word"], []).append((t, z))
        for w, (t, k) in worst.items():
            print(f"{w:22s} worst at {t:5.1f}s  px {k['px']:6.1f}  squash {k['squash']:.2f}  inFrame {k.get('inFrame')}")
        for w, l in cov.items():
            print(f"COVER {w:16s} {len(l) / 10:.1f}s under {sorted(set(z for _, zs in l for z in zs))} from {l[0][0]:.1f}s to {l[-1][0]:.1f}s")
        print(f"{len(worst) - fails} words · {fails} FAIL · {len(cov)} COVER")
        await b.close()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("comp"); ap.add_argument("--zones", default=None, help="a JSON of named screen boxes (fractions)")
    ap.add_argument("--px", type=float, default=24); ap.add_argument("--squash", type=float, default=0.6)
    ap.add_argument("--size", default="1920x1080"); ap.add_argument("--cpu", action="store_true", help="no GPU flags (2D comps)")
    asyncio.run(main(ap.parse_args()))
