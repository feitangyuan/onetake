# onetake 2.0 — the launch film (36.0 s, a UI reel)

`onetake-2-launch.mp4` is the accepted cut, 1080p30, with its full mix: recorded foley and the music bed. The music is
a licensed instrumental (Artlist) and belongs to this film; it is not there to be reused. The film's source code is not
included; the method it followed is in `references/ui-reel.md`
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
| 12.40–14.05 | "Not one frame recorded." rides in on the whip; the music dips under a low-pass and keeps going | the halo gathers under the line |
| 14.05–19.95 | one lateral take: "Any UI. Rebuilt in HTML." → a coding-agent desktop app writing this film's comp → a second agent making its keyframes → a third typing the render settings, then one push into its send key | the halo travels from element to element |
| 19.95–21.50 | the send key leaves as a dot and opens into the pill under "Edit included." | the dot |
| 21.50–23.90 | an edit's timeline rises under the headline (five tracks; the shots are one of our own animations, a mosaic floor), its tracks landing a sixteenth apart; a scrub to one shot | the pill becomes the first track |
| 23.90–27.30 | that shot crops open into 16:9 and plays: the mosaic laying itself, a cat and a fish | the shot's block |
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
- **One song, unbroken.** A second track spliced in was rejected outright, and so were jumps to far-off sections. A
  cut where the song stopped and restarted every few seconds was rejected too: it read as chopped. What was accepted:
  the song runs once, from the bass pickup to the end card; where the picture needs room (the lateral strip of apps,
  the closing pull-back) it dips under a low-pass instead of stopping.
- **The edit beat plays our own picture.** It first played a real vlog shot; one of our own animations suited the
  film better, and the timeline's thumbnails changed with it.
- **Sound-led.** The first mix had every sound 10–35 dB under the music in 1–6 kHz; it read as monotonous. With the
  sounds lifted and the music as the metronome (it runs from 4.5 s to the end), every action the eye follows has its
  own recorded sound: a key per glyph, a click per track, a body blow where the crop opens, a Poisson-timed contact
  chain from Kenney impacts under the dominoes.

## Numbers

36.0 s, 1080 frames. Render: 4 workers, ~95 s, `--shutter 0` (a UI film: defocus instead of shutter blur).
analyze_ref: still 22.2 % over the whole film, the 3 s end card included.
Mix: −16.3 LUFS, peak −5.3 dBFS.
