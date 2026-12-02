#!/usr/bin/env python3
# onetake · © 2026 Patrick (github.com/feitangyuan) · PolyForm Noncommercial 1.0.0 · lineage otk-7f3e1c
"""step_record.py — footage from a live page (a three.js world, a game, any WebGL/canvas app) on a stepped clock, with
real shutter motion blur. Real-time capture drops frames and can't blur; this steps the page's own clock instead.

  python3 scripts/step_record.py "http://localhost:8765/?ui=0" --out rec/walk --dur 6 --wait "window.__HOOKS__" \
      --setup "const H = window.__HOOKS__; H.pause(); window.__step = (t, dt) => { H.setClock(t); H.render(); }" --mp4 rec/walk.mp4
  python3 scripts/step_record.py game.html --out rec/game --dur 4 --readback screenshot --sub 1

The page contract: a synchronous `window.__step(t, dt)` that puts the scene at clock t (seconds; dt = time since the
previous call, for pages that can only integrate) and renders one frame before it returns. A page with other hooks gets
one from --setup, which runs once after --wait is true, e.g.
  --setup "const H = window.__THREE_SCENE_TEST_HOOKS__; H.setPausedForScreenshot(true);
           window.__step = (t, dt) => { H.setClock(t); H.step(dt, 1); }"
Pause the page's own animation loop in --setup: it keeps rendering between our steps otherwise.

Each output frame averages --sub renders spread over --shutter of the frame interval, centred on the frame time
(default 4 × 0.5 = a 180° shutter). Water sparkle, grain and fast camera moves stop crawling; --sub 1 = no blur.
--readback canvas (default): render and read the canvas back inside the same evaluate as the step, accumulate in the
  page. Reading it later (or screenshotting) can catch a render from the page's own loop instead of ours.
--readback screenshot: step, wait two requestAnimationFrames, take a page screenshot — for pages that only draw from
  their rAF loop (a game whose renderer runs there). Hide the page's UI in --setup.
Frames go to <out>/NNNN.png (frame i = clock t0 + i / fps); --mp4 also encodes them (libx264 crf 16, yuv420p).
Needs playwright (Python) and numpy; ffmpeg for --mp4. Runs Chromium on the GPU (ANGLE/Metal) unless --no-gpu.
"""
import argparse, base64, io, os, subprocess, sys
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

# one frame, all its sub-renders, in one evaluate: step → drawImage the canvas right away → accumulate → PNG
CANVAS_FRAME = """({ ts, sel }) => {
  const c = document.querySelector(sel);
  if (!c) throw new Error('no canvas ' + sel);
  const g = document.createElement('canvas'); g.width = c.width; g.height = c.height;
  const x = g.getContext('2d', { willReadFrequently: true });
  let acc = null;
  for (const [t, dt] of ts) {
    window.__step(t, dt);
    x.clearRect(0, 0, g.width, g.height); x.drawImage(c, 0, 0);
    const d = x.getImageData(0, 0, g.width, g.height).data;
    if (!acc) acc = new Float32Array(d.length);
    for (let p = 0; p < d.length; p++) acc[p] += d[p];
  }
  const im = x.createImageData(g.width, g.height);
  for (let p = 0; p < acc.length; p++) im.data[p] = Math.round(acc[p] / ts.length);
  x.putImageData(im, 0, 0); return g.toDataURL('image/png');
}"""
TWO_RAF = "() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("url", help="http(s) URL or a local .html path")
    ap.add_argument("--out", required=True); ap.add_argument("--dur", type=float, required=True)
    ap.add_argument("--t0", type=float, default=0.0, help="clock at the first frame")
    ap.add_argument("--fps", type=float, default=30); ap.add_argument("--sub", type=int, default=4)
    ap.add_argument("--shutter", type=float, default=0.5, help="open fraction of the frame interval (0.5 = 180°)")
    ap.add_argument("--width", type=int, default=1440); ap.add_argument("--height", type=int, default=1080)
    ap.add_argument("--dpr", type=float, default=1)
    ap.add_argument("--wait", default="true", help="JS expression to wait for before --setup (the page's hooks exist)")
    ap.add_argument("--setup", default="", help="JS run once after load, before recording")
    ap.add_argument("--settle", type=float, default=1.0, help="seconds to wait after load (assets, shader compiles)")
    ap.add_argument("--canvas", default="canvas", help="selector of the canvas to read back")
    ap.add_argument("--readback", choices=["canvas", "screenshot"], default="canvas")
    ap.add_argument("--mp4"); ap.add_argument("--no-gpu", action="store_true")
    a = ap.parse_args()
    url = a.url if "://" in a.url else "file://" + os.path.abspath(a.url)
    os.makedirs(a.out, exist_ok=True)
    n = max(1, round(a.dur * a.fps))
    # sub-sample times for frame i, centred on its clock time
    offs = [a.shutter * ((k + 0.5) / a.sub - 0.5) for k in range(a.sub)]
    args = [] if a.no_gpu else ["--use-angle=metal", "--enable-gpu", "--ignore-gpu-blocklist", "--enable-gpu-rasterization"]
    with sync_playwright() as p:
        b = p.chromium.launch(args=args)
        pg = b.new_page(viewport={"width": a.width, "height": a.height}, device_scale_factor=a.dpr)
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(url, wait_until="load")
        try: pg.wait_for_function(a.wait, timeout=60000)
        except Exception: sys.exit(f"--wait never became true: {a.wait}")
        pg.wait_for_timeout(a.settle * 1000)
        if a.setup: pg.evaluate("() => { " + a.setup + "\n}")
        if not pg.evaluate("typeof window.__step === 'function'"):
            sys.exit("no window.__step(t, dt): define it in the page or with --setup")
        last = a.t0 + offs[0] / a.fps - 1 / a.fps
        for i in range(n):
            ts = []
            for o in offs:
                t = a.t0 + (i + o) / a.fps; ts.append([t, t - last]); last = t
            path = os.path.join(a.out, f"{i:04d}.png")
            if a.readback == "canvas":
                url_ = pg.evaluate(CANVAS_FRAME, {"ts": ts, "sel": a.canvas})
                open(path, "wb").write(base64.b64decode(url_.split(",", 1)[1]))
            else:
                acc = None
                for t, dt in ts:
                    pg.evaluate("([t, dt]) => window.__step(t, dt)", [t, dt]); pg.evaluate(TWO_RAF)
                    im = np.asarray(Image.open(io.BytesIO(pg.screenshot())).convert("RGB"), dtype=np.float32)
                    acc = im if acc is None else acc + im
                Image.fromarray(np.round(acc / len(ts)).astype(np.uint8)).save(path)
            if errs: break
        b.close()
    if errs: sys.exit(f"page error at frame {i}: {errs[0]}")
    print(f"{n} frames → {a.out} ({a.sub} × {a.shutter} shutter, {a.readback})")
    if a.mp4:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", f"{a.fps:g}", "-i", os.path.join(a.out, "%04d.png"),
                        "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", a.mp4], check=True)
        print("wrote", a.mp4)


if __name__ == "__main__":
    main()
