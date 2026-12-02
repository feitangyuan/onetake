# onetake 2.0 — the launch film (36.0 s, a UI reel)

`onetake-2-launch.mp4` is the accepted cut, 1080p30, with its foley only: the music bed (an Artlist instrumental) is
licensed, not shipped. The film's source code is not included; the method it followed is in `references/ui-reel.md`
and `references/sound.md` § *Sound-led edit*.

**Concept.** A viewer sees one line typed into an agent's input, watches a launch film, and at the end finds the film
was the reply to that line. One carrier runs through all of it: a faint one-hue halo with a dot screen that hugs
whatever is active, and one blue dot.

## Beat sheet

| t (s) | beat | carried by |
|---|---|---|
| 0.00–4.30 | silence, keys only: `/onetake make an iPhone domino animation`; the send button fills from the touched edge | the halo round the input |
| 4.24–5.24 | the send dot grows into the blue phone's screen; the 3D footage grows out of it | the dot |
| 5.32–12.55 | the domino film (`cases/domino-25s`): lands on the drop; 1×, then ~4.5× on a bar-line jump; held; the footage's own whip into the light ground | the footage's own camera |
| 12.40–14.05 | "Not one frame recorded." rides in on the whip; the music stops hard, a short hall tail, then real silence | the halo gathers under the line |
| 14.05–19.95 | one lateral take: "Any UI. Rebuilt in HTML." → a coding-agent desktop app writing this film's comp → a second agent making its keyframes → a third typing the render settings, then one push into its send key | the halo travels from element to element |
| 19.95–21.50 | the send key leaves as a dot and opens into the pill under "Edit included." | the dot |
| 21.50–23.90 | the real edit's timeline rises under the headline (a landscape vlog), its tracks landing a sixteenth apart; a scrub to one shot | the pill becomes the first track |
| 23.90–27.30 | that shot crops open into 16:9 footage and plays, with the vlog's own sound and its own cut | the shot's block |
| 27.30–28.90 | "Each from one line." rises where the footage was | the footage's frame |
| 28.90–31.30 | pull back: the whole frame was the last reply card in the agent window — four one-line prompts, four cards | the frame shrinks into the card |
| 31.30–36.00 | one push into the window's input, the halo back round it; the input gives way to the wordmark drawing itself | the halo |

## What it took (the verdicts, paraphrased)

- **Grey UI doing small things is dull.** An earlier direction of bare components was rejected; every beat here pays
  off in one of four ways: rationed colour arriving, light, the copy changing meaning, or a jump in scale.
- **Open silent, just type.** Openings with a colour ball, a block of colour or a big gradient were rejected; the
  halo is a single faint hue hugging the input.
- **Show each app whole and named, then its one action.** Three white chat windows on one white ground read as the
  same app: each got its real icon and name above it and one structural detail of its own (status dots in one
  sidebar, the other's real composer row).
- **No repeated footage.** Two footage sources shared 69 frames; the overlap was cut.
- **Rhythm that is not predictable.** Cuts that land on every beat read as a metronome; the picture breathes in the
  song's own gaps instead.
- **One song, moving forward.** A second track spliced in was rejected outright, and so were jumps to far-off sections.
  What was accepted: the song runs in its own order from the drop, each gap is a pause (a stop, a tape stop, the
  footage's own sound), and it picks up on the next bar line.
- **Sound-led.** The first mix had every sound 10–35 dB under the music in 1–6 kHz; it read as monotonous. With the
  sounds lifted and the music as the metronome (about 60 % of the film has music), every action the eye follows has its
  own recorded sound: a key per glyph, a click per track, a body blow where the crop opens, a Poisson-timed contact
  chain from Kenney impacts under the dominoes.

## Numbers

36.0 s, 1080 frames. Render: 4 workers, ~95 s, `--shutter 0` (a UI film: defocus instead of shutter blur).
analyze_ref: still 22.9 % over the whole film, 16.7 % without the 3 s end card; longest quiet 1.67 s before the end card.
Mix (with music): −16.3 LUFS. This foley-only cut: −21.9 LUFS, true peak −5.1 dBFS.
