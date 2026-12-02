# Product demos without a screen recording — rebuild the UI, narrate it, cut it in any language

A **product feature demo** (产品功能演示 / 功能展示动效): the film shows the product being used — open it, pick a mode,
upload, get the result — usually with a voice and subtitles, 30–60 s. The obvious route is a screen recording; the
cheaper and more controllable one is to **rebuild the product's UI in HTML** from a few reference takes and drive it
from `seek(t)` like everything else in the composition. This page is the method; `lib/ui_kit.js`,
`scripts/vo_tools.py` and `scripts/frame_diff.py` are its tools. It carries no look — see the last section.

## Why a replica beats a recording

- **Every string is data.** A second language is a strings table, not a re-shoot; the product need not even ship that
  language's UI.
- **The camera can go anywhere.** A replica is vector and DOM: a 2.5× close-up on a dropdown is as sharp as the wide.
  A recording is capped by its pixels and its window size.
- **No account, no timing, no leaks.** Nobody waits for a slow run; there are no names, tokens or placeholder strings
  on screen by accident; nothing moves that the film didn't author.
- **It is cheaper than it sounds.** One app screen is a few hundred lines of absolutely positioned HTML, and it only
  needs the states the film shows.

What it costs: the replica must be checked against the real thing side by side, and **content must be real** (below).

## 1 · Reference takes: the smallest ask

The user records or screenshots only **reference takes** — the screens and states the film will show, at DPR 2
(a Retina screenshot or `screencapture -l <window id>`; computer-use screenshots are scaled 0.5× and blur once the
camera pushes in).
Asking a non-technical user for a shot list fails (they can't tell what to record). Ask for one concrete thing: "open X, click
Y, type /, screenshot each step". Pull frames from the takes (`ffmpeg -ss … -frames:v 1`), and note every state: the
default, the dropdown open, the menu, the chip after picking, the button lit.

**Content comes from the product's real output only.** The data on screen, the generated file names, the numbers in
the charts: all read by a script from the files the product actually produced (`gen_data.py` → `data.js`, "nothing
typed by hand"). Numbers invented because they look good are a claim the product never made.

## 2 · Build the replica

- **Lay it out in the reference's own pixel frame** (a Retina screenshot halved, e.g. 1918 × 1080), every element
  absolutely placed at its measured position; show it scaled by `s` inside a window on the plane
  (`UIK.stage({x, y, s, chrome})`).
- **Put every string in `STR[lang]` from the first line.** A `build({S})` writes the DOM once; a
  `set(el, state)` writer changes it per frame (mode, placeholder, menu open, hover row, chip shown, send lit) —
  pure, so `seek(t)` can call it at any t.
- **Namespace the CSS under one root class.** A generic class name in the replica (`.ph`) collided with the
  composition's own and painted dashed yellow boxes.
- **Build and measure while visible.** A `display:none` container measures zero; measure after fonts load.
- **Fixed lefts only fit one language.** Keep the reference's measured lefts for the source language, and lay rows
  out by measured width (`UIK.flow`) for every other one.
- **Hide what the client doesn't want seen**: account names, download buttons, workspace names.
- **Compare against the reference.** A `compare.html?s=<state>` shows the replica beside the reference frame at 1:1;
  go state by state until the only differences are deliberate.

## 3 · Show it so it reads

- **Legibility is arithmetic**: text on screen = font px × replica scale × camera zoom (`UIK.screenPx`). Anything
  the VO names should be ≥ 26 px. A 13 px dropdown label in a 0.75-scaled replica needs zoom ≈ 2.7
  (`UIK.zoomFor(13, 0.75)`). A window that must be read should be ~70–80 % of the frame width. Fitting cards, the
  window and a result into one wide shot made the UI unreadable and was sent back.
- **Type that must be read moves like footage, not like a page re-typeset every frame.** A DOM replica (or canvas
  `fillText`) is re-rasterised at every frame's zoom and sub-pixel offset; on small UI type (27 px on screen, 1.5 px
  strokes) that shows as heat haze, the type trembling — two delivered videos shipped it, big kinetic type hides
  it. Three layers, each measured on one tutorial video's inserts (2026-10-10):
  1. **3D lean → soft.** Any `rotateX` / `rotateY` (even 0.06°) rasters the plane at scale 1 and stretches it by the
     zoom: 0.35 of the flat sharpness at zoom 1.6, 0.28 at 2.2. A lean fading with speed stays on through the spring's
     slow settle — exactly while the viewer reads. Rule: no lean on a readable plane; its transform 2D-only.
  2. **Promoted layers keep a stale raster scale → soft, only in the film.** A `<canvas>` is always a composited layer
     (Chrome 140, `willReadFrequently` too); what's painted over it is promoted, and a promoted layer keeps the raster
     scale of the zoom it was made at: 1,267 after a render-worker walk vs 2,199 for the same frame in a fresh page.
     Rule: nothing composited under the type (SVG ground; a scene `<canvas>` shown only while needed, an `<img>` of its
     final state otherwise).
  3. **Re-rasterising every frame → jitter. Fixed: `render.py --plate 2`.** The original was blurred and shaking; 1 and 2
     cured the blur (keep them), the jitter stayed and the user saw no difference — both must pass. Each glyph and line
     lands on the pixel grid on its own: through a slow settle, text patches move against the camera by median
     0.165 px / p90 0.52 px; one bitmap only moved and scaled (a screen recording) 0.062 / 0.20. Plate mode shoots the
     replica like footage: the stage rasters the plane at a zoom held over a whole stretch of the camera path (split
     only mid-move, 4–7 times an insert), its offset snapped to whole device pixels so an unchanged glyph rasters
     identically, at 2× device scale; render.py only resamples that plate (Lanczos) into the frame. Measured on the
     same settle in the film: p90 0.444 → 0.150 px, pairs over 0.5 px 13/35 → 2/35, sharpness 1,823 → 1,828 (holds
     1,050 / 1,034, 1,169 / 1,168). Cost ~4.5× render time (i4a 158 → 717 s). Comp side: the comp tells render.py which zoom the plane is held at and
     which screen-space content must stay exact while visible, or it would be resampled with the plane (the plate
     contract in render.py's docstring).
  4. **Invisible but present → soft again.** A 花字 at opacity 0 before its entrance or after its exit, a glow ring
     whose `drop-shadow` is transparent, a card left with a `clip-path` after its wipe: each is still a layer and
     promotes the window beside it (text sharpness 4.05 → 3.59). Rule: not showing = `display:none`; set a clip
     only for the wipe itself. A "never exits" time in
     these helpers is `1e9`, not `99` — a comp on the narration clock passes 99 s.
  Not the cause, measured: resolution (`--scale 2`: line jitter 0.125 vs 0.16 px at 1×, 4× the render time), x264
  (crf 16 costs ~1 % of this type's sharpness), shutter averaging (at rest its captures are pixel-identical).
- **How to check type in motion — never from a fresh still.** A one-off screenshot or `stills.py` frame is drawn fresh
  and hides layers 2 and 3; judge the film. (a) History: walk one page like a render worker (every 8th frame from 0)
  and diff against fresh-page captures of the same times — identical pixels = no stale layers. (b) Sharpness through a
  settle: one capture per frame, gradient energy of a text crop — high and steady is right; a low plateau, a one-frame
  spike, then a jump is the lean. (c) Jitter: 40 px text patches, phase correlation frame to frame, a zoom + shift fitted
  as the camera, the residual is what moves on its own — compare with the same frames resampled from one bitmap.
  (d) What is promoted: CDP `LayerTree.enable` + `compositingReasons`. (e) Look where it shows: the slow tail of a
  camera move over small type, at 1:1 pixels, side by side with the reference.
- **One close-up per operation**: each step (mode → pick → upload → send) gets its own framing, and the camera
  follows the hand between them. The wide shot is for moments where the relation *is* the point.
- **Highlights come from the DOM, drawn on the canvas.** `UIK.domLocal(el, rootClass)` walks the offset chain, not
  `getBoundingClientRect`, which already includes the camera. `stage.box()` turns that into a plane rect.
  `UIK.rectCache()` keeps the last rect so a ring can fade out after its element hides.
- **The user's standing highlight preference — local emphasis has exactly two forms:**
  1. a glowing rounded rectangle sized to the content (`UIK.glowRing`, drawn on, then out) — never a thin frame, never
     a circle. For a menu row, ring the icon and name, not the whole row;
  2. a block of colour that paints across the passage, left to right, behind the text (a marker fill: `scaleX` 0 → 1 from
     the left edge, ~0.3 s, a few px wider than the words, text stays its own colour).

  Nothing else: no underline, no text turning red or bold, no pills or tags behind a value, no stickers, no arrows
  (the user's rule: local emphasis comes in exactly two forms). Colour, padding, glow and timing are free per film.
- **The cause is visible.** A cursor clicks real element centres, with a press/release pair (~75 ms apart) on each click.

## 4 · Narration

```bash
KPY=~/.cache/kokoro/venv/bin/python
$KPY    scripts/vo_tools.py tts vo/lines.txt --voice <v> --lang en-gb --lines 2,4 --sample --out vo/samples   # audition voices on 2 lines
$KPY    scripts/vo_tools.py tts vo/lines.txt --voice <v> --lang en-gb --out vo/<v>
python3 scripts/vo_tools.py words vo/<v> --lang en --lines vo/lines.txt
python3 scripts/vo_tools.py plan  vo/<v> --lead 0.5 --breath 0.45 [--gap 7:2.45]
python3 scripts/vo_tools.py subs  vo/lines.txt vo/<v>
```

- **Audition before you commit.** Render the same two lines in 5–8 voices and let the client pick. Clients change
  their mind: the timeline has to survive a voice swap (below).
- **Continuous narration**: 0.45 s breaths. A longer gap only where the picture carries on alone (a scroll with the
  music). Never space lines out to fill a length. The film's length follows the VO.
- **Beats sit on words**: `T.PICK: 15.3, // "select"`. Every beat names the word it lands on, so a new VO means
  re-reading `words.json`, not re-deciding the film.
- **Measure before promising a length.** "Cutting 8–10 words will do" was wrong once. TTS pauses at punctuation don't
  shrink with speed.
- **Music under a voice**: duck it under the VO envelope (fast attack, ~350 ms release), ~11 dB under the voice RMS.
  Cut the track on its beat grid so its drop lands on the film's big moment. A narrated film is never quiet, so
  verify's audio leg fails. That is structural: don't tune for it.

## 5 · Languages: one composition, many cuts

- **One file, `?lang=xx`.** No parameter means the source language, and it must stay **pixel-identical**. Freeze
  the accepted comp, then check it with `scripts/frame_diff.py frozen/comp.html comp.html --times …`. Byte-compare the
  source language's mix and events too. Render with the query in the path: `render.py "comp.html?lang=ja"`. Copying
  the comp per language means every later motion fix is made twice.
- **Write, don't translate.** Rewrite each VO line for the new language: the natural order and length of that
  language, about the same seconds. Any line that names a UI label must use the **localised** label the replica
  shows.
- **Text through one helper** (`UIK.tr(lang)` or `J(en, xx)`). Display names for products, channels and statuses
  map at draw time, and the data keeps its keys.
- **Localise the mess too.** If "messy data" is part of the story, make it messy the way that locale is messy.
  Japanese: half-width vs full-width katakana and digits, 9月15日 vs 2026/9/16. Values stay the same.
- **Currency follows the client's rule.** Switching the symbol without converting the numbers is a legitimate brief
  (¥12 where the source said £12); converting is a different claim. Ask if unstated.
- **Fonts**: a CJK face is local and loaded only for that language: `UIK.loadFont('Noto Sans JP',
  'brand/fonts/…ttf', {need: lang === 'ja'})`, awaited in `__ready`. Put it second in the stack (`Inter, 'Noto Sans
  JP'`), so Latin keeps the house face.
- **Japanese TTS**: Kokoro's espeak path can't read kanji. Write a kana reading per line (`read.txt`, brand names as
  said: エクセル, エイチティーエムエル) and phonemise it with misaki[ja] (`--read`). Subtitles still use `lines.txt`.

### Timing another language: warp the clock, not the beats

The beats, camera keys, hand path and events are authored once, on the source VO. Another language gets
`const {U, Ui} = UIK.timeWarp(KNOTS)`: knots `[filmT, authorT]` placed on **words that mean the same thing**, not
just line starts. Word order moves: the Japanese says "Pro mode, switch", so the dropdown opens on 「プロ」 and Pro
is chosen on 「切り替え」.

- `seek(tf)` draws at `t = U(tf)`: the camera (`camAt(U(tf))`), scroll, every `T`. Subtitles use film time
  `tf`. `__meta.dur = Ui(authorDur)`. `__events()` maps each `t`
  through `Ui`, so sound lands in film time. `__motion(t0, t1)` samples `camAt(U(t))`.
- **Check `slopes`**: authoring s per film s. Keep it between ~0.5 and ~1.4. Below that a move plays in visible slow
  motion, above it the move rushes. Where one language talks longer before the payoff, let the payoff start earlier
  in the sentence rather than slowing a burst to a crawl.
- **A voice swap is a knot rewrite.** Take the new `words.json` and move each knot to the same word. Drop a knot when
  two anchors fall closer than the move between them needs; the new voice may not pause where the old one did.
- **Loudness per language.** A peak-normalised mix of a denser voice came out 5 LU louder than the source cut. Match
  each language's integrated loudness to the source mix's (ffmpeg `ebur128`) as the last step.
- **Per-language end clips.** Brand kits often ship one per market; extract the right one at the film's fps.

## 6 · Ending on the brand's own clip

Extract the official end clip to frames at the film's fps. From its first frame on, the composition draws those frames
full-screen. Before that, land the film's subject on the **exact screen spot** of the logo in frame 1 (`OM.unproject`
from that point), then cross over to a crop of that logo while the ground fades to the clip's background. The cut
into the clip is then invisible.

## 7 · Things that bit

- **A preview that cuts away and back is two cuts.** Showing the result early then returning made the base shot
  reappear, and each reappearance read as a cut. A lens or window *over* the base shot shows the future without
  leaving it.
- **Camera shake at 30 fps with a 180° shutter becomes double images.** Every letter in that frame ghosted. Narrated
  UI films want no shake.
- **`__motion` must track everything that moves**, including copies and scroll. Undercounting left fast tiles
  stepping in bands.
- **79 concurrent `img.decode()` calls reject in Chrome.** Wait on `onload` instead.
- **A `//` comment pasted mid-line swallows the rest of that line.** It ate a string (on screen as `undefined`) and
  two camera keys.
- **Whisper mishears brand names** (a made-up name comes back as a real word, or as an unrelated kanji). Use its times, the script's words.

## 7b · Held, clicked, sharp (audit of a talking-head video's UI inserts, 2026-11-23)

The user, on delivered rebuilt-UI inserts: the interface was slightly unsteady, a faint wobble, and the export not sharp. Measured on those
files (1440×1080, `--plate 2`): the picture was identical between frames on 4 % of them (S07: 10 still frames of 465);
20 % of frames travelled 0.05–1 px; S07 crept at 0.1–1.5 px/frame for 5 s while a reply streamed. Type the viewer was
meant to read was 16–23 px on screen (replica 12–14.5 px × held zoom 1.3–1.6), the HUD cards 11.5–15 px. None of it
came from this skill's parts: the project had forked a footage kit and rebuilt the camera and plate mode by hand.

It was not one project. The same day every earlier project's inserts were measured (148 renders, neighbouring
frames compared): each had written its own camera, none rendered with a plate, and three rested on fewer still frames
than that one's 19.2 % (7.5 %, 9.1 %, 12.8 %). Two of the drifts were written on purpose: one pushed 3–4 % over every
whole insert, another crept on every hold (“a hold reads as a held breath, not a frozen frame”). Shown a 3× crop of a
creep, a spring tail and a line-stepped control, the user confirmed that was it: it wobbles, not like a real screen
recording. It is the third layer of § 3's heat haze, small type redrawn on every frame the camera moves under a pixel;
the plate that fixed it existed, and those kits never used it. Don't copy a camera from kit to kit.

- **A read window is still.** While a line is meant to be read, the camera has landed and two consecutive frames
  differ only by what the UI itself does (a caret, a spinner, a growing line). Quantise the camera's
  output (1/16 px, 0.05 % zoom) so a held camera repeats its frame. A hand-written spring chain with no
  quantise never lands before the next key. Check `still_frames` in the render.json: a 15 s UI insert with 10 still
  frames has no read window in it.
- **A project kit does not re-implement the camera or plate mode.** One shared stage owns both. The forked kit rounded
  the camera only inside plate mode and counter-scaled its HUD every frame, so cards and 花字 were re-rastered
  through every spring tail.
- **Nothing inside the plane moves by a fraction of a device pixel.** Scroll, follow-scroll under a streaming reply
  and entry offsets are rounded to device pixels (plate scale counted) or stepped a line at a time. Under 1 px/frame
  every glyph re-snaps each frame, and that is the wobble.
- **No idle breathing over type.** A sine scale (1→1.06) and a sine opacity ran for 11 s over 14 px labels.
- **No creep on a hold over type.** A slow push or pan kept running while text is read is the same fault as a
  spring tail, for the whole hold. The picture stays alive through the move between two reads and through what the
  UI itself does. On the same picture, a follow-scroll creeping 2.7 px/frame left the type at half the sharpness of a
  line-stepped one (Laplacian variance 5,077 against 10,628).
- **`__motion` returns a finite number, always.** One comp read `c.z` from a camera that returns `zoom`; `__motion`
  became NaN and the render fell back to a fixed 8 captures on every moving frame (S03, S07). The sign in the
  render.json: `samples_per_moving_frame` has a single key.
- **A click has four parts and one consequence.** The cursor arrives and rests on the element's centre; the element
  shows its own pressed state for ~75 ms while the cursor squeezes; release; the interface answers within a few
  frames (the message is sent, the menu opens, the row turns). Never click something whose state does not change
  (an option that is already on, a send that sends nothing), and never let the element flash an `off` state after
  the click. Every click goes in the comp's `__events` table, and foley is placed from that table, not typed by hand.
- **Type size is the sharpness.** Inserts ship at the editor's canvas size, so no later step adds detail. `legible.py`
  gates every piece of type the viewer is meant to read, HUD cards and 花字 included, at the delivery canvas. When a
  film is called soft, check in this order: type px on screen, canvas size against the export, then bitrate (three
  earlier 1440×1080 exports sat at 11.7–11.9 Mbps).

**What enforces it.** `render.py --plate 2` rasters the plane once per held zoom and resamples it per frame; it needs a
page that implements the small stage interface render.py's docstring describes (`ST.plateMode`, `ST.plateBox`,
`ST.hudKey`, `ST.hudPass`, and `window.__cam(t)`). Its read gate below works on any comp. onetake Pro ships
`lib/stage.js`, a stage that implements that interface and these rules: a quantised camera, clicks with their four
parts written into `__events`, line-stepped follow-scroll and a screen-space HUD shot in its own plate pass.

- **render.py gates.** `__motion` that is NaN, null or throws stops the render with the frame's time and writes no
  film. `__meta.read` windows are checked twice: the comp's `__cam` must not change inside a window (the last quanta of
  a spring tail come one frame in five and look local to a pixel test), and no run of frame pairs changing more than
  `--read-local` (12 %) of the frame's tiles may last longer than `--read-burst` (0.25 s). A failed window writes
  `<out>.FAILED.mp4`, `read_ok: false` and the offending frames in the render.json, and exits 1. Leave the window out
  until the camera has landed (a spring camera took 1.5 s to land a 430 px, ×1.8 move); `{t0, t1, live: [[x, y, w,
  h]]}` leaves boxes out of the comparison. Not seen by the gate: a creep in a column narrower than 12 % of the tiles,
  and a small card breathing in place — both stay rules.

## 8 · What is *not* in this method — decide it fresh every film

The replica, the narration pipeline and the warp are tools. They say nothing about how the film looks, so don't carry
the last demo's look into the next one:

- **the concept**, per §2 of SKILL.md: what the film is made of. "The data records are tiles that become the
  charts" was one film's idea. Others: the UI itself as the only material, a single object passed through the
  product, a before/after split, a scale dive into one control…;
- **the palette**: light or dark, one accent or tonal planes, how issues are coloured. Show 2–3 stills and pick;
- **the stage**: a window on an infinite plane, the UI full-frame, a device, several windows side by side;
- **the camera grammar**: an operator chasing the hand, locked close-ups with cuts, one continuous take;
- **the transitions**: an iris, a card that becomes the next scene, a lens over the base shot, a scroll;
- **type and captions**: the caption style, whether there are kinetic words at all.

Name these choices in the concept round and make them differ from the previous film's.
