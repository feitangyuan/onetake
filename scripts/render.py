#!/usr/bin/env python3
# onetake · © 2026 Patrick (github.com/feitangyuan) · PolyForm Noncommercial 1.0.0 · lineage otk-7f3e1c
"""render.py — seek a composition frame by frame, screenshot, encode, mux the SFX.

  python3 scripts/render.py comp.html --out draft.mp4 --sfx sfx.wav           # review draft: 1920×1080, 30 fps, shutter 180°
  python3 scripts/render.py comp.html --out film.mp4 --final --sfx sfx.wav    # only after the cut is accepted: 3840×2160, 60 fps
  python3 scripts/render.py comp.html --out raw.mp4 --shutter 0               # no motion blur (to compare)

Drafts are the default: every round before acceptance is a draft, and a 4K60 render of a rejected cut is
wasted minutes. The composition is authored at --width×--height CSS px; --scale 2 captures it at 3840×2160.
Duration comes from window.__meta.dur if the page defines it, else --dur. Every capture awaits `__seek(t)`,
which must resolve only after that frame's images are decoded.

Workers. A capture is a Chrome screenshot, ~150 ms, of which the page's own drawing is under a millisecond. So
--workers browsers (default: cores − 2, at most 8, and no more than free memory allows after a 4 GB reserve:
~1 GB a draft worker, ~2 GB a --final one) run in separate processes, each taking every n-th frame.

Motion blur (--shutter, degrees; 0 = off). A film camera integrates light while its shutter is open; a
screenshot is an instant, so a fast move strobes into separate copies. For each frame the renderer seeks
several times across the open shutter (centred on the frame time) and averages the captures in linear
light. It captures the two ends of the shutter first: if they are identical nothing moved, the frame is
written as is and the other samples are skipped, so holds cost nothing. __seek(t) is pure, so this is the
real integral, not a blur filter.

How many captures. A fixed count strobes fast moves anyway: 8 captures of the one-dot film's 633 px/frame
opening left 40 px between copies and its edges stepped. A page that defines window.__motion(t0, t1) → the
farthest anything travels on screen between two times (its elements and its camera, CSS px) gets enough
captures per frame to keep neighbours --gap px apart, between --samples-min and --samples-max. A page without
it gets --samples per moving frame. A page that has it must return a finite number every time: NaN, null or a throw
stops the render with the frame's time (one comp read `c.z` from a camera that returns `zoom`, and every moving frame
was quietly shot with the fixed 8 — the sign was a single key in samples_per_moving_frame).

A camera never exposes across an edit. When one step between neighbouring captures holds the change (>= 3x
any other step) — a hard cut, a word popping in, a typed character, a footage frame flipping — only the
captures on the frame time's side of it are averaged, so a cut stays a cut instead of a one-frame dissolve.

Plate mode (--plate S, for a DOM UI replica read while the camera creeps). A plain capture re-rasters the page at
every frame's zoom and sub-pixel offset, so each glyph and line snaps to the pixel grid on its own and small type
shimmers against a slow camera (40 px text patches move on their own by p90 0.51 px a frame on 27 px type). In plate
mode the page is shot like a screen being recorded: it rasters the plane at a zoom held fixed over a whole stretch of
the camera path, offset snapped to whole device pixels, at device scale S, and the renderer only resamples that plate
(Lanczos) into the frame — the same move measured p90 0.14 px, sharper too (2,330 vs 2,257). The page must use a stage
with ST.plateMode / ST.plateBox and expose its camera as window.__cam(t) or window.cam(t) → {zoom, …}. The held zooms
come from a pre-pass over the camera: stretches split where zoom would range more than --plate-range (default 1.6,
so the plate is never under 2/1.6 = 1.25× the frame), at the fastest zoom change, where a re-raster can't be seen.
What the stage holds in its HUD layer (ST.hud(): step cards, 花字 in screen space) is not part of the plate: it is
shot in a pass of its own at the frame's scale, with alpha, and laid over each capture; the pass is repeated only
when ST.hudKey() changes.

Read windows (window.__meta.read = [[t0, t1], {t0, t1, live: [[x, y, w, h], …]}, …], comp seconds, frame px). While a
line is meant to be read the picture is still: two neighbouring frames differ only by what the UI itself does (a
caret, a spinner, a growing line, the cursor). Two checks per window. The camera: a page that exposes window.__cam(t)
or window.cam(t) must return the same camera at every frame time of the window — the last quanta of a spring tail come
one frame in five, too sparse for the pixels to convict. The pixels: after the frames are rendered every neighbouring
pair inside a window is compared: the frame is cut into ~120 px tiles and the pair is local when at most --read-local (default 0.12) of
them hold a changed pixel — a camera that has not landed or a creeping scroll changes nearly all of them. A burst of
wider change no longer than --read-burst (default 0.25 s: a column stepping one line, a menu opening) is the UI acting;
a longer run is the picture moving, and the window fails. `live` boxes are left out of the comparison (a video playing
inside the UI). A failed window fails the render: the film is written as <out>.FAILED.mp4 so it can be looked at, the
render.json says read_ok false and lists the runs, and the exit status is 1. What it cannot see: a small card
breathing in place stays local — that rule (§7b of references/product-demo.md) is still checked by eye.

Writes <out>.render.json next to the film (fps, scale, shutter, samples, workers, frames, captures, cut frames,
seconds); verify_promo.py reads it to know whether fast moves were rendered with blur.
"""
import argparse, asyncio, base64, bisect, io, json, math, multiprocessing, os, shutil, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor, wait, FIRST_EXCEPTION
import numpy as np
from PIL import Image
from playwright.async_api import async_playwright


def available_gb():
    """Memory macOS can hand out without swapping: free + inactive + speculative pages."""
    try:
        out = subprocess.run(["vm_stat"], capture_output=True, text=True).stdout
    except OSError:
        return None
    page = int(out.split("page size of ")[1].split(" ")[0]) if "page size of " in out else 16384
    pages = 0
    for line in out.splitlines():
        if line.startswith(("Pages free:", "Pages inactive:", "Pages speculative:")):
            pages += int(line.split(":")[1].strip().rstrip("."))
    return pages * page / 2**30


def auto_workers(final):
    """cores − 2 capped at 8, then capped by memory so a render never pushes the machine into swap."""
    n = max(1, min(8, (os.cpu_count() or 3) - 2))
    avail = available_gb()
    if avail is not None:
        n = max(1, min(n, int((avail - 4.0) // (2.0 if final else 1.0))))
    return n

_u = np.arange(256) / 255.0
SRGB_TO_LIN = np.where(_u <= 0.04045, _u / 12.92, ((_u + 0.055) / 1.055) ** 2.4).astype(np.float32)
_l = np.arange(65536) / 65535.0
LIN_TO_SRGB = np.clip(np.rint(np.where(_l <= 0.0031308, _l * 12.92, 1.055 * np.power(_l, 1 / 2.4) - 0.055) * 255.0), 0, 255).astype(np.uint8)


def decode(png):
    return np.asarray(Image.open(io.BytesIO(png)).convert("RGB"))


def cut_side(small):
    """Indices of the captures to integrate, given each one box-filtered to greyscale: all of them, unless one step
    between neighbours carries the change (a discontinuity, not motion) — then the side holding the frame time, the
    later side if the step straddles it."""
    n = len(small)
    if n < 4:
        return list(range(n))
    d = np.array([np.abs(small[k + 1] - small[k]).mean() for k in range(n - 1)])
    j = int(d.argmax())
    if d[j] <= 0 or d[j] < 3 * np.delete(d, j).max():
        return list(range(n))
    return list(range(j + 1, n)) if j < n // 2 else list(range(j + 1))


def uncut(shots):
    """cut_side for decoded captures."""
    if len(shots) < 4:
        return list(range(len(shots)))
    return cut_side([np.asarray(Image.fromarray(s).convert("L").reduce(8), np.int16) for s in shots])   # box-filtered, so motion changes every step


def integrate(shots):
    """Average decoded captures in linear light, leaving out the far side of a cut. Returns (image, cut)."""
    keep = uncut(shots)
    acc = np.zeros(shots[0].shape, np.float32)
    for k in keep:
        acc += SRGB_TO_LIN[shots[k]]
    idx = np.clip(np.rint(acc * (65535.0 / len(keep))), 0, 65535).astype(np.uint16)
    return LIN_TO_SRGB[idx], len(keep) < len(shots)


def integrate_png(pngs):
    """integrate() over PNG bytes, decoding one capture at a time, so 48 captures of a 4K frame never sit in memory at once."""
    keep = cut_side([np.asarray(Image.open(io.BytesIO(p)).convert("L").reduce(8), np.int16) for p in pngs]) if len(pngs) >= 4 else list(range(len(pngs)))
    acc = None
    for k in keep:
        lin = SRGB_TO_LIN[decode(pngs[k])]
        if acc is None:
            acc = lin
        else:
            acc += lin
    idx = np.clip(np.rint(acc * (65535.0 / len(keep))), 0, 65535).astype(np.uint16)
    return LIN_TO_SRGB[idx], len(keep) < len(pngs)


GPU_ARGS = ["--use-angle=metal", "--enable-gpu", "--ignore-gpu-blocklist", "--enable-gpu-rasterization"]


class CompError(Exception):
    """The composition broke its contract (a __motion that is not a finite number): stop the render, say where."""


def read_gate(fr, windows, fps, N, scale, local, burst, tol=2):
    """Each declared read window against the rendered frames: for every neighbouring pair inside it, the share of
    ~120 px tiles holding a pixel that changed by more than `tol` levels (outside the window's `live` boxes); a pair
    over `local` is wide. Returns [{t0, t1, pairs, same, wide, worst: [frame, share], moving: [[first frame, pairs], …]}]:
    `moving` are the runs of wide pairs longer than `burst` s. main() adds `camera` (the last frame at which the
    page's camera still changes); a window passes with no `moving` and no `camera`."""
    out = []
    for w in windows:
        t0, t1, live = (w["t0"], w["t1"], w.get("live") or []) if isinstance(w, dict) else (w[0], w[1], [])
        f0, f1 = max(0, math.ceil(t0 * fps - 1e-6)), min(N - 1, math.floor(t1 * fps + 1e-6))
        prev, same, worst, wide = None, 0, [None, 0.0], []
        for f in range(f0, f1 + 1):
            im = np.asarray(Image.open(f"{fr}/{f:05d}.png").convert("RGB"), np.int16)
            if prev is not None:
                d = np.abs(im - prev).max(axis=2) > tol
                for x, y, bw, bh in live:
                    d[max(0, int(y * scale)):int(math.ceil((y + bh) * scale)), max(0, int(x * scale)):int(math.ceil((x + bw) * scale))] = False
                if not d.any():
                    same += 1
                else:
                    H, W = d.shape; nx = max(1, round(W / (120 * scale))); ny = max(1, round(H / (120 * scale)))
                    ys = np.linspace(0, H, ny + 1).astype(int)[:-1]; xs = np.linspace(0, W, nx + 1).astype(int)[:-1]
                    tiles = np.logical_or.reduceat(np.logical_or.reduceat(d, ys, axis=0), xs, axis=1)
                    share = float(tiles.mean())
                    if share > worst[1]: worst = [f, round(share, 3)]
                    if share > local: wide.append(f)
            prev = im
        runs = []
        for f in wide:
            if runs and f == runs[-1][0] + runs[-1][1]: runs[-1][1] += 1
            else: runs.append([f, 1])
        out.append({"t0": t0, "t1": t1, "pairs": max(0, f1 - f0), "same": same, "wide": len(wide), "worst": worst,
                    "moving": [r for r in runs if r[1] > round(burst * fps)]})
    return out


def work(job):
    """One browser in its own process, rendering the frames f ≡ job['k'] (mod job['n']). Returns its counters."""
    return asyncio.run(_work(job))


async def _work(j):
    fps, dur, fr, sh = j["fps"], j["dur"], j["fr"], j["shutter"]
    st = {"captures": 0, "still": 0, "cuts": 0, "errors": [], "hist": {}, "hud": 0}
    HUDC = {}                                    # the HUD as last shot: its key, straight RGB and alpha at the output size
    async with async_playwright() as p:
        B = {}                                   # the live browser; relaunched every j["recycle"] frames

        async def launch():
            if B:
                await B["br"].close()
            B["br"] = br = await p.chromium.launch(args=GPU_ARGS if j.get("gpu") else [])
            B["pg"] = pg = await (await br.new_context(viewport={"width": j["width"], "height": j["height"]}, device_scale_factor=j["scale"])).new_page()
            pg.on("pageerror", lambda e: st["errors"].append(str(e))); pg.on("console", lambda m: st["errors"].append(m.text) if m.type == "error" else None)
            await pg.goto("file://" + j["comp"]); await pg.evaluate("window.__ready")
            if j.get("plate"):                   # plates go through CDP: optimizeForSpeed encodes a 4K PNG in 0.14 s, not 0.4
                B["cdp"] = await pg.context.new_cdp_session(pg)

        await launch(); pg = B["pg"]
        adaptive = sh > 0 and await pg.evaluate("typeof window.__motion === 'function'")
        open_s = (sh / 360.0) / fps

        plate = j.get("plate")
        out_wh = (round(j["width"] * j["out_scale"]), round(j["height"] * j["out_scale"]))

        async def grab(t):
            if not plate:
                await B["pg"].evaluate(f"window.__seek({t})"); st["captures"] += 1
                return await B["pg"].screenshot(type="png")
            zc = plate["zoom"][max(0, bisect.bisect_right(plate["t"], t) - 1)]
            box, key = await B["pg"].evaluate(f"(async () => {{ ST.plateMode({{zoom: {zc}, s: {j['scale']}}}); await window.__seek({t}); return [ST.plateBox, ST.hudKey ? ST.hudKey() : null]; }})()")
            st["captures"] += 1
            s, W, H = j["scale"], j["width"], j["height"]           # capture only the CSS px the box reads (+1 px of filter support)
            # a held zoom equal to the camera's: the snapped plate offset can put the box a sub-pixel outside the page
            box = [max(0.0, box[0]), max(0.0, box[1]), min(W * s, box[2]), min(H * s, box[3])]
            x0, y0 = max(0, math.floor(box[0] / s) - 1), max(0, math.floor(box[1] / s) - 1)
            x1, y1 = min(W, math.ceil(box[2] / s) + 1), min(H, math.ceil(box[3] / s) + 1)
            r = await B["cdp"].send("Page.captureScreenshot", {"format": "png", "optimizeForSpeed": True,
                                                               "clip": {"x": x0, "y": y0, "width": x1 - x0, "height": y1 - y0, "scale": s}})
            im = Image.open(io.BytesIO(base64.b64decode(r["data"]))).convert("RGB")
            img = np.asarray(im.resize(out_wh, Image.LANCZOS, box=(box[0] - x0 * s, box[1] - y0 * s, box[2] - x0 * s, box[3] - y0 * s)))
            if key is None:
                return img
            if HUDC.get("key") != key or HUDC.get("br") is not B["br"]:   # the stage's HUD layer: its own pass, not resampled with the plate
                await B["pg"].evaluate("ST.hudPass(true)")
                try:
                    await B["cdp"].send("Emulation.setDefaultBackgroundColorOverride", {"color": {"r": 0, "g": 0, "b": 0, "a": 0}})
                    r = await B["cdp"].send("Page.captureScreenshot", {"format": "png", "clip": {"x": 0, "y": 0, "width": W, "height": H, "scale": s}})
                    await B["cdp"].send("Emulation.setDefaultBackgroundColorOverride", {})
                finally:
                    await B["pg"].evaluate("ST.hudPass(false)")
                h = np.asarray(Image.open(io.BytesIO(base64.b64decode(r["data"]))).convert("RGBA").resize(out_wh, Image.LANCZOS), np.uint16)
                HUDC.update(key=key, br=B["br"], rgb=h[..., :3], a=h[..., 3:4]); st["hud"] += 1
            a = HUDC["a"]                                            # over, in sRGB like the browser's own compositing
            return ((HUDC["rgb"] * a + img.astype(np.uint16) * (255 - a) + 127) // 255).astype(np.uint8)

        def save(img, path):
            if isinstance(img, bytes):
                open(path, "wb").write(img)
            else:
                Image.fromarray(img).save(path, compress_level=1)

        async def frame(t, path):
            """One output frame: a still capture, or the shutter's captures averaged in linear light."""
            if sh <= 0:
                save(await grab(t), path)
                return
            S = j["samples"]
            if adaptive:
                ta, tb = max(t - open_s / 2, 0.0), min(t + open_s / 2, dur - 1e-6)
                try:                                                # NaN / Infinity / null come back as a string: JSON has no NaN
                    far = await B["pg"].evaluate(f"(() => {{ const d = window.__motion({ta}, {tb}); return typeof d === 'number' && isFinite(d) ? d : String(d); }})()")
                except Exception as e:
                    if not B["br"].is_connected():
                        raise
                    raise CompError(f"window.__motion({ta:.4f}, {tb:.4f}) threw at frame {round(t * fps)} (t = {t:.3f} s): {str(e).splitlines()[0]}") from None
                if isinstance(far, str):                            # never fall back to the fixed count: that hid a camera read by the wrong field name
                    raise CompError(f"window.__motion({ta:.4f}, {tb:.4f}) returned {far} at frame {round(t * fps)} (t = {t:.3f} s): it must be a finite "
                                    "number of px — look for a field read by the wrong name (cam.z for cam.zoom) or a division by zero")
                S = min(j["smax"], max(j["smin"], math.ceil(far * j["scale"] / j["gap"])))
            times = [min(max(t + open_s * ((k + 0.5) / S - 0.5), 0.0), dur - 1e-6) for k in range(S)]
            first = await grab(times[0]); last = await grab(times[-1])
            if first == last if isinstance(first, bytes) else np.array_equal(first, last):   # nothing moved while the shutter was open
                save(first, path); st["still"] += 1
                return
            caps = [first] + [await grab(tk) for tk in times[1:-1]] + [last]
            img, cut = integrate(caps) if plate else integrate_png(caps); st["cuts"] += cut
            Image.fromarray(img).save(path, compress_level=1)
            st["hist"][S] = st["hist"].get(S, 0) + 1

        done = 0
        for f in range(j["k"], j["N"], j["n"]):
            t = f / fps; path = f"{fr}/{f:05d}.png"
            if os.path.exists(j["abort"]):       # another worker hit a CompError: close the browser and leave
                break
            if j.get("resume") and os.path.exists(path):
                continue
            if done and j.get("recycle") and done % j["recycle"] == 0:
                await launch()                   # a Chrome taking 4K screenshots for ~30 min grows until the OS closes it
            done += 1
            for attempt in range(4):
                try:
                    await frame(t, path)
                    break
                except CompError:
                    raise
                except Exception as e:           # a 4K Chrome can still be closed mid-frame: lose the frame, not the run
                    if "closed" not in str(e) or attempt == 3:
                        raise
                    st["relaunched"] = st.get("relaunched", 0) + 1
                    try:
                        await B["br"].close()
                    except Exception:
                        pass
                    B.clear(); await launch()
        await B["br"].close()
    return st


async def page_info(comp, width, height, gpu=False, dur=None, zoom_hz=0, fps=30):
    """The page's duration, whether it sizes its own shutter, its read windows and, for each, the last frame at which its
    camera still changes (None = held throughout); with zoom_hz, also its camera zoom sampled at that rate."""
    async with async_playwright() as p:
        br = await p.chromium.launch(args=GPU_ARGS if gpu else [])
        pg = await (await br.new_context(viewport={"width": width, "height": height})).new_page()
        await pg.goto("file://" + comp); await pg.evaluate("window.__ready")
        info = await pg.evaluate("({dur: (window.__meta && window.__meta.dur) || null, w: (window.__meta && window.__meta.w) || null, "
                                 "h: (window.__meta && window.__meta.h) || null, read: (window.__meta && window.__meta.read) || null, motion: typeof window.__motion === 'function', "
                                 "plate: typeof window.ST === 'object' && typeof ST.plateMode === 'function' && typeof (window.__cam || window.cam) === 'function'})")
        if zoom_hz and info["plate"]:
            n = int(math.ceil((dur or info["dur"] or 15) * zoom_hz)) + 1
            info["zoom"] = await pg.evaluate(f"(() => {{ const f = window.__cam || window.cam; return [...Array({n}).keys()].map(i => f(i / {zoom_hz}).zoom); }})()")
        if info["read"]:
            info["read_cam"] = await pg.evaluate(f"""(() => {{ const f = window.__cam || window.cam; if (typeof f !== 'function') return null;
                return window.__meta.read.map(w => {{ const [t0, t1] = Array.isArray(w) ? w : [w.t0, w.t1]; let last = null, prev = null;
                    for (let i = Math.max(0, Math.ceil(t0 * {fps} - 1e-6)); i <= Math.floor(t1 * {fps} + 1e-6); i++) {{
                        const c = f(i / {fps}), s = [c.x, c.y, c.zoom, c.rx || 0, c.ry || 0, c.rz || 0].join();
                        if (prev !== null && s !== prev) last = i;
                        prev = s; }}
                    return last; }}); }})()""")
        await br.close()
    return info


def plate_zooms(zoom, hz, rng, margin=1.004):
    """Split the camera path into stretches over which one plate zoom serves, each spanning at most `rng` in zoom. A
    split re-rasters the type, which is invisible mid-move and a visible tick in a slow creep, so splits are chosen by
    dynamic programming: each costs 1, plus up to 10 more the slower the zoom is changing there (log-zoom speed ω /s:
    cost 1 + 10·e^(−ω/0.15)) — as few as possible, all in fast moves. Each stretch's plate zoom is its lowest zoom /
    margin, so the plate always covers the frame. Returns (start times, zooms)."""
    from collections import deque
    lz = np.log(np.asarray(zoom, float)); n = len(lz); L = math.log(rng)
    w = np.convolve(np.abs(np.diff(lz, prepend=lz[0])), np.ones(9) / 9, 'same') * hz   # smoothed: the rig rounds log zoom to 1/2000
    cost = 1 + 10 * np.exp(-w / 0.15); cost[0] = 0
    INF = float("inf"); dp = np.full(n + 1, INF); dp[0] = 0; back = np.zeros(n + 1, int)
    g = lambda s: dp[s] + cost[s]                                # a stretch starting at s, after the best cover of [0, s)
    qmin, qmax, qg = deque(), deque(), deque(); a = 0             # window [a, e]: feasible starts for a stretch ending at e
    for e in range(n):
        while qmin and lz[qmin[-1]] >= lz[e]: qmin.pop()
        while qmax and lz[qmax[-1]] <= lz[e]: qmax.pop()
        qmin.append(e); qmax.append(e)
        while lz[qmax[0]] - lz[qmin[0]] > L:                      # shrink from the left until [a, e] fits
            a += 1
            if qmin[0] < a: qmin.popleft()
            if qmax[0] < a: qmax.popleft()
        while qg and g(qg[-1]) >= g(e): qg.pop()                  # dp[e] is final here: it covers [0, e)
        qg.append(e)
        while qg[0] < a: qg.popleft()
        dp[e + 1] = g(qg[0]); back[e + 1] = qg[0]
    starts, e = [], n
    while e > 0:
        s = back[e]; starts.append(s); e = s
    starts.reverse(); bounds = starts + [n]
    return [s / hz for s in starts], [float(math.exp(lz[x:y].min()) / margin) for x, y in zip(bounds, bounds[1:])]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("comp", nargs="?"); ap.add_argument("--out", default="draft.mp4")
    ap.add_argument("--fps", type=int, default=30); ap.add_argument("--scale", type=float, default=1)
    ap.add_argument("--final", action="store_true", help="3840×2160 at 60 fps (sets --fps 60 --scale 2) — only once the cut is accepted")
    ap.add_argument("--shutter", type=float, default=180.0, help="shutter angle in degrees; 0 = no motion blur")
    ap.add_argument("--samples", type=int, default=8, help="captures per moving frame when the page has no window.__motion")
    ap.add_argument("--gap", type=float, default=6.0, help="px between neighbouring captures, for a page with window.__motion")
    ap.add_argument("--samples-min", type=int, default=4); ap.add_argument("--samples-max", type=int, default=48)
    ap.add_argument("--workers", type=int, default=None, help="browsers rendering in parallel processes (default: cores − 2, max 8, capped by free memory)")
    ap.add_argument("--width", type=int, default=None, help="default: the comp's __meta.w, else 1920")
    ap.add_argument("--height", type=int, default=None, help="default: the comp's __meta.h, else 1080")
    ap.add_argument("--dur", type=float, default=None); ap.add_argument("--sfx", default=None); ap.add_argument("--crf", type=int, default=16)
    ap.add_argument("--keep-frames", action="store_true")
    ap.add_argument("--gpu", action="store_true", help="launch Chromium on the GPU (ANGLE/Metal) — WebGL comps: 11k instanced PBR meshes 652 → 168 ms a capture")
    ap.add_argument("--recycle", type=int, default=150, help="relaunch each worker's browser after this many frames (0 = never)")
    ap.add_argument("--remux", default=None, metavar="FILM.mp4", help="put --sfx into an already rendered film in place (video stream copied, no comp needed)")
    ap.add_argument("--resume", action="store_true", help="keep _frames/ from a run that died and render only the missing frames (counts in the log cover this run only)")
    ap.add_argument("--plate", type=float, default=0, metavar="S", help="plate mode at device scale S (2 for a 1080 film): raster at held zooms, only resample per frame — for small type under a slow camera")
    ap.add_argument("--plate-range", type=float, default=1.6, help="most a stretch's zoom may range over one plate zoom")
    ap.add_argument("--read-local", type=float, default=0.12, help="inside a window of __meta.read, the largest share of ~120 px tiles a local change may touch between neighbouring frames")
    ap.add_argument("--read-burst", type=float, default=0.25, help="seconds a wider change may last inside a read window (a line step, a menu opening)")
    a = ap.parse_args()
    if a.remux:                                                        # a new mix, same picture: no re-render
        if not a.sfx: ap.error("--remux needs --sfx")
        src = os.path.abspath(a.remux); tmp = src + ".remux.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-i", os.path.abspath(a.sfx), "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-af", "apad", "-c:a", "aac", "-b:a", "256k", "-shortest", tmp], check=True)
        os.replace(tmp, src); print(f"remuxed {a.sfx} into {src}"); return
    if not a.comp: ap.error("comp is required (or --remux FILM.mp4 --sfx mix.wav)")
    if a.final:
        a.fps, a.scale = 60, 2
    if a.workers is None:
        a.workers = auto_workers(a.final)
    comp = os.path.abspath(a.comp); out = os.path.abspath(a.out); fr = os.path.join(os.path.dirname(out), "_frames")
    if not a.resume:
        shutil.rmtree(fr, ignore_errors=True)
    os.makedirs(fr, exist_ok=True)
    zhz = 240
    info = asyncio.run(page_info(comp, a.width or 1920, a.height or 1080, a.gpu, a.dur, zhz if a.plate else 0, a.fps))
    # the comp says its own size: a 1440×1080 insert rendered at the 1920 default came out letterboxed
    if (a.width is None and info.get("w")) or (a.height is None and info.get("h")):
        a.width, a.height = a.width or info["w"], a.height or info["h"]
        if a.plate: info = asyncio.run(page_info(comp, a.width, a.height, a.gpu, a.dur, zhz, a.fps))
    a.width, a.height = a.width or 1920, a.height or 1080
    dur = a.dur or info["dur"] or 15; N = int(round(dur * a.fps)); nw = max(1, min(a.workers, N))
    plate = None
    if a.plate:
        if not info["plate"]: ap.error("--plate needs a page with ST.plateMode and window.__cam(t) or window.cam(t)")
        if a.plate < a.scale: ap.error("--plate S must be at least --scale")
        pt, pz = plate_zooms(info["zoom"], zhz, a.plate_range); plate = {"t": pt, "zoom": pz}
        print(f"plate ×{a.plate:g}: {len(pz)} held zoom{'s' if len(pz) > 1 else ''} " + " ".join(f"{t:.2f}s→{z:.3f}" for t, z in zip(pt, pz)), flush=True)
    adaptive = a.shutter > 0 and info["motion"]
    how = "no shutter" if a.shutter <= 0 else f"shutter {a.shutter:g}°, " + (
        f"captures per frame sized by __motion (gap {a.gap:g} px, {a.samples_min}–{a.samples_max})" if adaptive else f"{a.samples} captures per moving frame")
    print(f"{N} frames on {nw} workers · {how}", flush=True)
    abort = fr + ".abort"
    if os.path.exists(abort): os.remove(abort)
    job = dict(comp=comp, fr=fr, abort=abort, fps=a.fps, dur=dur, N=N, n=nw, width=a.width, height=a.height, scale=a.plate or a.scale, out_scale=a.scale, plate=plate, shutter=a.shutter,
               samples=max(2, a.samples), gap=a.gap, smin=max(2, a.samples_min), smax=max(2, a.samples_max), resume=a.resume, recycle=a.recycle, gpu=a.gpu)
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=nw, mp_context=multiprocessing.get_context("spawn")) as ex:
        futs = [ex.submit(work, dict(job, k=k)) for k in range(nw)]
        pending = set(futs)
        while pending:
            done, pending = wait(pending, timeout=15, return_when=FIRST_EXCEPTION)
            if any(f.exception() for f in done):
                open(abort, "w").close()                              # the other workers stop at their next frame and close their browsers
            elif pending:
                print(f"  {len(os.listdir(fr))}/{N}  {time.time() - t0:.0f}s", flush=True)
        if os.path.exists(abort): os.remove(abort)
        broke = [f.exception() for f in futs if isinstance(f.exception(), CompError)]
        if broke:
            sys.exit(f"render.py: {broke[0]}\nno film written ({len(os.listdir(fr))}/{N} frames left in {fr})")
        res = [f.result() for f in futs]
    secs = time.time() - t0
    captures, still, cuts = (sum(r[k] for r in res) for k in ("captures", "still", "cuts"))
    errs = [e for r in res for e in r["errors"]]; hist = {}
    for r in res:
        for k, v in r["hist"].items():
            hist[k] = hist.get(k, 0) + v
    print(f"{N} frames, {captures} captures ({still} still frames skipped the shutter, {cuts} kept a cut hard) in {secs:.0f}s on {nw} workers; page errors: {errs[:3] or 'none'}"
          + (f"; relaunched a closed browser {rel}×" if (rel := sum(r.get('relaunched', 0) for r in res)) else ""))
    read = read_gate(fr, info["read"], a.fps, N, a.scale, a.read_local, a.read_burst) if info.get("read") else []
    for r, c in zip(read, info.get("read_cam") or [None] * len(read)):
        r["camera"] = c if c is None or c < N else N - 1
    bad = [r for r in read if r["moving"] or r["camera"] is not None]
    for r in read:
        print(f"read window {r['t0']:g}–{r['t1']:g} s: {r['same']}/{r['pairs']} neighbouring frames identical, "
              + (f"NOT STILL — the camera has not landed: it still changes at frame {r['camera']} ({r['camera'] / a.fps:.2f} s)" if r["camera"] is not None else
                 "NOT STILL — the picture moves for " + ", ".join(f"{n / a.fps:.2f} s from frame {f}" for f, n in r["moving"][:4])
                 + f" (worst frame {r['worst'][0]}: {r['worst'][1]:.0%} of tiles)" if r["moving"] else
                 f"{r['wide']} in short bursts, the rest change locally (at most {r['worst'][1]:.0%} of tiles)" if r["same"] < r["pairs"] else "still"))
    film = out
    if bad:
        out = os.path.splitext(out)[0] + ".FAILED.mp4"
    cmd = ["ffmpeg", "-v", "error", "-y", "-framerate", str(a.fps), "-i", f"{fr}/%05d.png"]
    if a.sfx: cmd += ["-i", os.path.abspath(a.sfx)]
    # BT.709 matrix + tags: untagged HD is decoded as 709, so ffmpeg's default 601 conversion shifted every colour (#C02020 played as #CD2F1D).
    # setparams, not -color_* flags: on ffmpeg 8 the frame's own unknown properties override the output flags
    cmd += ["-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv"]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", str(a.crf), "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "5.2", "-movflags", "+faststart"]
    if a.sfx: cmd += ["-af", "apad", "-c:a", "aac", "-b:a", "256k", "-shortest"]   # apad: a short mix ends in silence, the film keeps its end card
    subprocess.run(cmd + [out], check=True)
    if not a.keep_frames: shutil.rmtree(fr, ignore_errors=True)
    meta = {"comp": comp, "fps": a.fps, "scale": a.scale, "size": [a.width * a.scale, a.height * a.scale], "shutter": a.shutter if a.shutter > 0 else 0,
            "samples": ("adaptive" if adaptive else max(2, a.samples)) if a.shutter > 0 else 1}
    if adaptive:
        meta.update(gap_px=a.gap, samples_per_moving_frame={str(k): hist[k] for k in sorted(hist)})
    if plate:
        meta.update(plate={"scale": a.plate, "range": a.plate_range, "held": [[round(t, 3), round(z, 4)] for t, z in zip(plate["t"], plate["zoom"])]})
    if read:
        meta.update(read_ok=not bad, read_local=a.read_local, read_burst=a.read_burst, read_windows=read)
    else:
        meta.update(read_windows=[])             # the gate ran and the comp declared no window (cutcheck.py renders tells this from an older renderer)
    if hud := sum(r.get("hud", 0) for r in res):
        meta.update(hud_captures=hud)
    meta.update(workers=nw, frames=N, still_frames=still, cut_frames=cuts, captures=captures, seconds=round(secs, 1), final=a.final)
    json.dump(meta, open(os.path.splitext(film)[0] + ".render.json", "w"), indent=1)
    print("wrote", out)
    if bad:
        sys.exit(f"render.py: {len(bad)} read window{'s' if len(bad) > 1 else ''} not still — the film is {out}, not {film}; "
                 "land the camera (OM.rig) and step or snap the scroll (ST.follow / ST.scroll) before the window opens")


if __name__ == "__main__":
    main()
