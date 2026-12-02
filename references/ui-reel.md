# UI reels: the interface plays every part, measured

> **Read this first.** A UI reel tells a product through its own components. A button, an input, a toggle, a card,
> a counter and a cursor each do the one thing they are known for, and a tagline runs between them. It is the class
> that onetake 2.0's own launch film was made in, after a Google UI reel on X (x.com/Nexoxh/status/2118411690970599718).
> It sits close to a film type that was already rejected. The Krea études were bare grey UI doing small things, and
> they came back as dull. twoclipping's chain of black and white components went viral
> mainly because it was "all code". The ones rated 5/5 below work because **every beat pays**: something the viewer
> recognises does its signature move, and it grows out of a part of the beat before. The payoff comes in one of four
> forms: rationed colour arriving, light (on dark), the copy changing meaning, or a jump in scale. Decide each beat's
> payoff before choosing moves.

30 clips studied on 2026-11-24, found on X (the Nexoxh feed, motionimo's curation, and searches for motion design /
UI animation / launch video). Each was measured frame by frame (still share, curves, cuts) and given a beat sheet.
Clips are cited by `<account>_<post id>`: open x.com/<account>/status/<post id> to watch one. The clips themselves
are not part of this package.

Read a clip's note before using a move from it. The rules below are for our own products, not beats to copy.

## Classes

| class | what it is | n | clips to read first |
|---|---|---|---|
| A · light UI reel | light ground, components centred and small, kinetic tagline, cursor | 13 | Nexoxh_2118411690970599718 (Google), Nexoxh_2113923866833936424 (ChatGPT), motionimo_2113014059805077883 (Notion), motionimo_2117852226592878930 (Cleo), twoclipping_2103273003555402193 |
| B · dark UI reel | the same on black; light is the event | 7 | Nexoxh_2105542043233628508 (Opal), Designedgepro_2116464718747717871, whizz_xD_2124389301320393116, seanaiux_2116162701483528421 |
| C · system film | the motion system itself is the subject: curves, construction, parameters | 6 | motionimo_2121833871041777859 (Buck · Gemini), marcelkargul_2119406341206724799, Nexoxh_2111785576101806339 |
| L · section loop | one landing-page section animating in place, looped | 4 | Kubai087_2115393082472681875 (the seam) |

Outside the class (looked at, not studied): real hands and devices (Apple), generated-footage montage (Nexo's Claude and
Nike pieces), illustrated or 3D-character brand films (Discord, Tuck, everglow), and collage (Harvey). Two clips filed
under A turned out to be kinetic type (Nexoxh_2123433318846971981) and a narrated launch with a UI tail
(motionimo_2114746652850323935).

## The grammar

1. **One component, one verb, one payoff.** A beat is a component the viewer knows doing what it is known for:
   - text selected with handles;
   - a route drawn while its distance counts;
   - an input typed into, over a faint one-hue halo (`aura`);
   - a toggle flipped, a loader becoming a tick;
   - Share pressed.

   Beats last 0.6–1.8 s. Small elements sit on a big ground: type about 3 % H, a component 15–30 % W.
2. **The next component is born from a part of this one.** Examples:
   - the send dot becomes a badge, and the + circle becomes a tile (Nexoxh_2113923866833936424);
   - a selection handle left on screen recolours in 4 frames, widens in 4 into a balance pill, and its content lands
     5 frames later (motionimo_2117852226592878930);
   - the caret block jumps between word tops and finally stretches into a pill that eats a word
     (Nexoxh_2125283991406432651).

   The part flies about 0.3 s. This is Krea's "every element is born from the previous one", but taken down to a
   *part* of a component.
3. **A container never squashes its content.** There are three ways to do it, all measured:
   - **out → morph → in.** The old content blurs out in 0.12 s. The container changes width, height and radius inside
     ~6 px of blur over 0.25–0.3 s. The new content blurs in one element at a time in reading order, 0.08 s apart
     (twoclipping_2103273003555402193). Content lands 3–5 frames after its container.
   - **Content rides the centre.** A button grows into a page over 9 frames. Its label keeps its font size and follows
     the container's centre, and the corner radius stays h/2 until the last 2 frames
     (twoclipping_2104022075782332440).
   - **Crop, don't squash.** A full-frame wall of words is cropped into a pill over 7 frames while its radius grows to
     h/2 (motionimo_2113014059805077883).
4. **Defocus follows speed.** Blur peaks in the middle of a move and is zero at both ends. The outgoing element
   defocuses to ~12 px (1080p) in 0.13 s, while the incoming container arrives blank and its content lands 0.1 s later.
   A 7-frame ×5 push has its solid pixels vanish for 4 frames in the middle (motion_so_2094123213735305359). A
   change of 3D pose (pitch 65° → 0°) hides inside a 0.24 s full-frame defocus (Nexoxh_2105542043233628508). Render
   these films with `--shutter 0` or a small angle, and author the defocus in the comp.
5. **One accent colour is the baton.**
   - **Flood.** Send ripples fill the field in 5 frames, starting from the button's side. The accent floods the frame
     to 98 % in 0.17 s (5 frames, ease-out, 2 % feathered edge), then shrinks over 8 frames into the next component's
     rect (twoclipping_2104022075782332440).
   - **Hand-off.** A leaving colour block thins to a 0.5 % W bar and gives its colour to the next sentence's keyword
     (motionimo_2117852226592878930).
   - **Persistence.** A click's halo lives on in the next component for ≈1 s, its hue still turning
     (Nexoxh_2125283991406432651).
   - **Rationing.** Everything else stays grey or black.
6. **The tagline is the spine, and it has a grammar.**
   - **Entry.** Words come in 0.067–0.13 s apart, each rising from 0.3–0.6 em below the baseline (later words lower)
     through 8–10 px of blur, and settle in 0.13–0.23 s (Google: 0.07 s and 0.23 s).
   - **Exit.** Words leave twice as fast, sinking in reading order 0.07 s apart (BuffetDesigns_2124465419041775709).
   - **Swap.** Swap words one at a time, 1–2 frames apart, instead of clearing the line.
   - **Hot letters.** The newest 4–12 glyphs take the accent and cool to ink in 0.15–0.2 s. That is `heatType`, measured
     again in two more films (whizz_xD_2124389301320393116, Nexoxh_2125283991406432651).
   - **Pacing.** Three sentences in an 18 s film, one keyword per sentence in the accent.
7. **A component can live inside the sentence, and its state is the sentence.**
   - **Toggle.** Clicked mid-line, it flips and recolours in 5 frames. The verb beside it deletes at 1 char/frame and the
     new one types in ≈0.35 s: "Write it your way" → "Organize your way" (motionimo_2113014059805077883).
   - **Mascot.** It takes a word's slot, the line opens a gap, and the component grows from that gap in 0.25 s with
     easeOutBack (BuffetDesigns_2124465419041775709).
   - **Number pill.** It sits in a sentence and jitters every time a piece of evidence lands (2-frame refresh), then
     settles.
8. **At least one jump in scale.**
   - **Crash zoom.** Go from a whole line to one word at ≥ 4×, inside the defocus. At that scale, do one interaction
     only visible close up: selection handles extending by one character in 0.17 s, with a 3–5° tilt.
   - **Push through a letter's counter.** 0.27 s: ×3 over 5 frames, then ×25 over 3. The counter's colour is the next
     round component's ground (motionimo_2113014059805077883).
   - **Macro roam, then reveal.** The interface tilted rotZ −25°, rotX 35°, with only a diagonal band in focus, moving
     0.6–0.7 s between beats. It ends on a 1.4 s pull-back to flat, focus closing over the whole UI
     (seanaiux_2116162701483528421).
9. **The click is the transition.**
   - **Paint.** Colour paints out from the click point in 0.13 s, the button grows 1.0 → 1.35 with a camera push, then
     a whip or a ripple: rings out of the centre, a white disc opening the next scene in ~0.5 s (Google).
   - **Submit.** One white frame, two noise frames and a 0.43 s whip with a 1.6× push. The new state is already one
     step on when it lands (Nexoxh_2111008112442523838).
   - **Bloom.** A light bloom instead of the paint, with the cursor whipped out 3 frames later.
   - **Press fill.** The quiet one: the icon fades and the accent rises inside the button from where it was touched,
     no burst, no bounce (`pressFill`, Nexoxh_2126559058647777440). Pair it with one soft `haloRipple` at most. Both
     references end in a full-frame blue; that flood is theirs, not a step to copy.
10. **Counters tick, they don't roll.** Each frame shows a new whole number on an ease-in-out, 0.7–0.85 s for 0 → 67,
    with parallel counters 0.20 s apart and an outer arc as long as the value (Nexoxh_2105542043233628508). Gauges run
    easeInOutQuint over 1.5–1.9 s with a glow on the arc tip. Two numbers on one card share a clock, and only one is
    coloured. A big number starts at 86 % of its target with easeOutExpo over 0.57 s (MengTo_2103825139964227999).
    A route and its distance draw on one clock (Google: 73 m → 238 m in 1.6 s).

### Dark (B)

- **All brightness comes from coloured light.** The ground stays black (#000) or deep grey (#282828). The light comes
  from a light strip, a leak behind an input, or a card's side lit onto the floor. Saturation of 190–210 still reads
  clean, and the light's colour is the product's state colour: say "blue" and the floor leak turns blue too
  (whizz_xD_2124389301320393116).
- **One saturated component per scene**, with a glow 1.5× its width; the rest is cool white-violet. The ground changes
  per scene (#000, #111, a top-light pool) as the scene signal.
- **Burn to a point.** The subject overexposes to p99 ≈ 255 in 4 frames and shrinks to a 1.5 % H point. Hard cut, and
  the new scene grows from that point. A light line then traces the next button's border (Opal).
- **One gradient as the film's material.** Black → brand → pale, three stops, fills every light and every label. Each
  card is distilled into a one-word label by a 0.33 s gradient sweep. The label parks in 0.2 s, and the labels merge
  into one card showing "+n" for the overflow (Designedgepro_2116464718747717871).
- **What looked muddy:** grey cards with ~1 % H type at 1024 wide (Nexoxh_2111008112442523838).

### System films (C)

- **Cut between the diagram and the thing it drives, about every 0.6 s.** The dot on the curve moves one way, then the
  light grows the same way (×20 in 0.57 s) (Buck · Gemini).
- **Show an equation:** ingredient + ingredient = result, with a 25 % H / 0.9 s pan bringing in the result and three
  leader lines pulled out in 0.2 s, 0.03 s apart.
- **Construction stages as the shot list:** guides, then dimensions, then outline, then fill, then product. About 3 s
  each, one action each, the camera drifting toward the next action. Annotations use a three-segment leader (0.5 s) plus
  0.07 s/char typing at 1.3 % H. Fill comes in as a dot screen in 0.33 s. The brand colour appears only 55 % into the
  film (marcelkargul_2119406341206724799, made in Remotion + React + SVG, with music generated in NumPy from the film's
  own timings).
- **One hero performs every principle:** 7 transformations of 2–5 frames each (Nexoxh_2111785576101806339). The
  measured bounce: period 0.43 s, fall stretch 0.7, impact squash 1.39 for 1 frame. The defocus flood fills the frame
  in 3 frames, holds the flat colour 0.33 s, and shrinks into the next card in 0.17 s, landing sharp.
- **Print the parameters as a HUD:** points, spring k/c, ease name, timecode (cherry_mx_reds_2107904414245613860).

### Loops (L)

- **The rest frame is the last frame.** On replay, the last frame fades out in 0.13 s at 6 px of blur, and the loop
  restarts inside the blur (Kubai087_2115393082472681875).
- Or run every card on a period coprime to the others, so there is no reset frame (adrien_ninet_2120477064772104593).
- Or make the reset the first 0.2 s: clear, scale up 5 %, rebuild (Tanjim38_2097258894129299719).

## Making one in onetake

- **Start from the product's real components and copy.** Rebuild them per product-demo.md, which gives legibility, a
  replica plane and DOM-measured highlights. Highlight only with a glowing rounded rectangle or a colour block (§
  highlights). A text selection is a colour block painting across the words, so it is allowed.
- **Write the beat sheet as part-to-part.** For each beat name: the component, its verb, its payoff, and *which part*
  of it the next beat grows from. If a beat has no payoff, cut it.
- **The concepts this class allows**, still chosen per film in SKILL.md §2:
  - one container through the product's whole flow (twoclipping_2103835273813496100);
  - the sentence as the UI (Notion, Cleo);
  - one accent colour relayed through every component;
  - a macro roam that ends in the reveal (seanaiux).
- **Render** with `--shutter 0` (or ≤ 90°) and authored defocus. Keep sub-pixel creep off text: a quantised camera and
  `--plate` (product-demo.md § 7b).

## What not to carry over

- **The brand material: Google's four colours and G, ChatGPT's knot, Gemini's star.** The mechanism transfers, the look
  never does. Our film uses our product's colours, or a look made for it.
- **twoclipping's black and white on warm grey.** It is the grey-UI look that was rejected, and it went viral for
  "all code", not for its picture.
- **Collage and paper textures (Harvey).** They are out (memory). Keep only its mixed frame rates: craft layers on 2s,
  UI and camera on 1s.
- **A signature transition used more than twice.** MengTo's lightning sweep was predictable by its third use.
- **Fake body text that reads as noise up close** (the Gemini card in the Google reel). Close-ups need real copy.
