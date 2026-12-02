# Sound — a palette in a room

The first pass gave every visual event its own synthesised tone: sine pops for words, noise ticks for
letters, a "boing" for jelly. Rejected within a minute as 低劣. What was wrong is instructive:

- **raw sines** read as a chiptune; real objects have partials and a noise transient;
- **no space** — nothing shared a room, so the sounds sat on top of the picture instead of in it;
- **one sound per event** — 40 typing ticks plus 10 letter ticks plus 26 confetti pops is a
  slot machine;
- **flat dynamics** — everything at the same level, no rests.

## The palette (`scripts/sfx_palette.py`)

**History, not for a new film.** These synthesised materials scored the films up to 2026-11; old cases' score.py
files still import them. Since 2026-11-10 every sound in a new film is a recording (*Rejected: synthesised imitations*
below); `Score`, the room, `gate`, `varispeed` and `periodicity` are still used on recorded sources.

| material | how it is made | used for |
|---|---|---|
| `air(dur, f0, f1, q, shape)` | noise → resonant band-pass whose centre glides f0→f1, low-passed at 5.5 k, sine-shaped envelope | whooshes: cards in/out, screens flying (pan it with the picture) |
| `glass(f, dur, bright)` | fundamental + inharmonic partials (2.76 f, 5.4 f) with faster decays + a 2 k noise transient | ticks up a scale, PASS chord, word touches |
| `wood(f, dur)` | low body knock with a pitch drop + a 3.2 k filtered snap | keys (one in three, random velocity), mouse down/up as two hits 60 ms apart |
| `sub(f, dur)` | sine with a pitch drop, tanh-saturated, felt transient | hard-cut hits, landings; the deep one under black |
| `bubble(f, dur)` | a resonance rising as it "closes" + tiny noise | rounded pop when a card lands |
| `wobble(f, dur)` | FM'd tone, 8.5 Hz vibrato decaying | the one jelly flick |
| `tick(rng, bright, body)` | sub-ms click + five inharmonic plate modes (2.3–14 kHz) dying in 2–10 ms, detuned at random per call, + a 1.1 kHz knock | every contact of a fast chain (dominoes, phones, keys in a burst) |

`pan_of(x)` maps a screen x to ±0.6; `place(sig, t, gain, pan, send, pan_to)` puts a sound at a time
with an optional pan sweep, and sends a share to the room.

## The room

One synthetic impulse response for everything: 1.1 s T60, 12 ms pre-delay, three early reflections,
low-passed decorrelated stereo. Sent at 15–70 % depending on how far the object is (a key: 0.15; a
long air breath: 0.6). The room is what makes disparate sounds one film.

## Levels

- Palette: soft ceiling `tanh(1.3·x)` then normalise to **−8 dBFS peak**: loud enough alone, room for music.
- Mastered score.py (every accepted film since one-dot): **−16 LUFS integrated**, true-peak ceiling −3.5 dBTP, dropped
  to −4 when the AAC render reads above verify's −3 dBFS (overlap v4: −2.7 at −3.5, −3.8 at −4.0).
- Dynamics follow the picture's energy map: the quiet hold is *silent* after its one breath; the
  hits are the loudest thing in the film.
- Check with `verify_promo.py`: it reports peak, clipping, and the fraction of quiet frames.

## Scoring

`templates/sfx_score.example.py` is the motion-web score: import the palette, `place()` each event
at the composition's own constants (copy them; do not retype numbers), `write()`. Fewer events than
beats. If two sounds would land within 40 ms, keep one.

**Score from the comp, not from retyped times** (knockon, clearing, unbroken). The comp exports what the sound needs:

- `window.__events()` → `{T, events: [{t, kind, pan, v}]}`: every contact, its screen x through the camera at that
  instant as a pan from −1 to 1, and a strength;
- a continuous curve wherever a sound must follow the picture: the marble's speed (`__marbleSpeed`), the zoom's
  d log zoom / dt (`__zoomVel`), each brush's speed × pressure (`__brush` → `[left, right]`).

`dump_events.py` (Playwright) writes `events.json` and the curve at 240 Hz; `score.py` reads both, so a retimed beat
takes its sound with it. The recorded-palette `score.py` from one-dot splits into sources, shaping, synthesis, buses and
master, which each new film copies unchanged, plus the score itself (~60 lines).

Curves that became instruments:

- **the camera's air** (clearing): noise in three bands (150–600 Hz, 0.6–2.4 kHz, 2.4–9 kHz) crossfaded by depth
  `log(zoom) / log(300)`, so closer is brighter, and scaled by `|d log zoom / dt| ^ 1.3`;
- **hair on paper** (unbroken): a 1.8–7.5 kHz rasp over a 350–1,100 Hz body, each scaled by the brush's energy, with
  ~30 Hz fibre flutter; one per side of the split.

**Find mud per window.** knockon's first mix put 41.6 % of its energy in 100–300 Hz, and thinning the obvious suspect
(the rumble) changed nothing. Band shares per 0.5 s window found the cause: 95 % low-mid at 4.5 s, from a marimba run
starting on F3 whose 1.8 s tails piled up. An octave up with 0.7 s notes brought that window to 6 % and the mix to 32 %.
Keep pitched runs at F4 and above, and cut their tails.

**A messy mix: split the stems and measure three things** (infra, v4 → v6). Write the foley bus (with its
room sends) and the music bus to separate files from score.py, then:
1. **Beat phase.** `music_map.py` warns when the full band and the low band disagree on beat0 (`music_map.py --click`). Infra's
   disagreed by 135 ms; moving the track onto the low band's phase changed nothing the user could hear.
   Rule the phase out with `--click`, then keep going.
2. **Band shares per stem.** Infra's foley was 72 % under 300 Hz and the track 87 %: six sub hits plus convolution
   rooms had moved the foley into the track's register. Over a bass-heavy track:
   - one sub at most, on the one landing that matters;
   - high-pass the foley bus at ~220 Hz (4th order) and lift it +5 dB from 3 kHz;
   - the foley's 300 Hz–8 kHz share went 28 → 53 %.
3. **Level gap and count.** Even loudness made the two compete; ~4 LU under the track, in its own band, was clearer.
   Cut the texture layers no one can follow (26 glass patters under the blocks, 9 glints, a key per letter of the
   tagline). Keep the hits the picture causes.

Accepted on the next listen. The rule underneath: two layers at one level in one band read as noise,
even when they are on the beat.

**Judge the arc by K-weighted loudness per beat**, not by RMS. The landing has to read louder than the move into it:
clearing's second dive and its landing both measured −14 LUFS until the dive came down 4 dB.

**Current launch-film sound direction** (user correction, 2026-09-24). The Adventure and Getaway cuts were rejected:
the music was intrusive and the action sounds effectively inaudible. The earlier indie-dance / funk / future-house
recommendation is superseded for this film. The user wants the feel of Apple motion/product films; an exact reference
has not yet been supplied, so do not treat a genre label or a loudness target as proof of matching that taste.
Build the action score first: tactile contacts, paper/ink/brush detail, camera air driven by motion, and deliberate
rests. Use restrained music that leaves these sounds audible; avoid a full-density track playing continuously over
everything. Compare music and SFX in their actual event windows and shared frequency bands, then audition the mix.
In the rejected v3, SFX were 26.8–35.0 dB below music by event-window RMS and 17–23 dB below it at 800–4500 Hz;
normalising the whole mix to −19 LUFS did not repair that balance. Do not reuse whole case mixes and their repeated
end chords when combining films: reuse the independent sources, timing curves and material identities instead.

**Dense chains — the frog** (iPhone domino, v5 → v6). Twelve thousand phones, up to 32 lines falling side by side. v5's
clacks were Kenney glass / plate samples pitched up a little, plus a synthetic ping; the user: 「新的碰撞声我没听出来…后面太
密集了听着也像青蛙在叫，不脆」. Root cause: the lines ran at one pace and were all paced to land on the same beats, so their
contacts arrived in lockstep — summed, one hard pulse train at ~24 Hz carrying a mid-band sample resonance, which the ear
hears as a croak; and thinning it to "≤ 22 a second" kept the period. The principle: many near-identical hits lined up
in time become a tone — break the alignment and the sameness. What that film did (one way, not the recipe):

- **one voice, never the same twice**: `tick()` — modal synthesis, every call a new set of detuned modes, nothing
  below ~700 Hz but a 4 ms knock. No sample, no tonal ping (a 25 ms sine repeated 24 times a second *is* a pitch);
- **accents**: only the contacts the viewer can follow stay countable, loosened in time where it gets dense (phones never
  strike in perfect sync), on their own bus;
- **the swarm**: the rest become grains at random times from a varied bank, their level from how many land together;
- **check it, don't trust it**: `periodicity(x)` per section says whether a buzz is there (that film's dense stretches
  went from ~0.7 to ~0.1). It is a warning light, not a target: a single line's even tick reads high and is the right
  sound. The ear decides.

**Heard, not just present.** Twice the user could not hear the foley (none at all at 11 LU under the track; the new
contacts still unheard with even buses). Bus LUFS says little about transients, so matching numbers proves nothing. What worked there
was making room at each accent's instant rather than pushing the whole track down under density — the heavy density duck
made the back half sound like the music had stopped. Find this film's balance by listening in its densest
and its sparsest windows.

**Retired ending: the vibraphone chord + crotale shimmer.** pith, ebb and the onetake v1 cut all resolved on it; the user
heard it as the stock ending that many videos use. End on the music's own cadence, or a hit that belongs to the film.

## Sound-led edit: the score as a metronome (onetake 2.0's launch film, 2026-11-28)

The user, on a film with one track near wall to wall: the sound was monotonous; they wanted rich sound effects, music
that does not fill everything, the music as the rhythm's metronome.
This is the opposite of the Krea / Higgsfield study above, and it is a known way of cutting (sound-design-led edit, hit
points; overdone it is Mickey Mousing). Asked for reference films, the user said the craft is common knowledge, so these
are working rules, not a measured study:

- **The music keeps time; it does not fill.** It stops, changes and comes back. In the 2.0 film it plays about 60 % of the film; the
  rest is real silence, the track's own drop-outs, and the footage's own sound.
- **Every section is a different stretch of the track** (drop, the run after it, the verse, the last chorus, a light bar,
  the track's own last bar and ring-out). Never the same drop twice: the user heard it as monotony.
- **But it must still sound like one song.** Splicing in a second track was rejected outright (no film uses two
  songs), and so was jumping to far-off sections that share no audible thread with what came before (a breakdown, the
  intro): cut apart, they no longer sounded like one song. And the user's verdict on the six-stretch cut itself: both
  songs were good, they were used badly — six chorus-energy fragments from all over the track is what made it sound
  like one unchanging tune. What replaced it: the song runs
  forward in its own order; every gap is a pause (stop, tape stop, the footage's own sound) and it picks up from where it
  stopped, on the next bar line; the only skips are inside one section and the cut to its own ending. The song's own
  development (drop → its next section) carries the variation; a low-pass under dense UI, opened on the push, adds more.
  Chosen in the end (Bagtalk, 108 BPM): the song's main groove left running, its own half-bar gaps placed on the film's
  breaths (the field, the push into the send key) instead of pauses cut into it, entered on the intro's own bass pickup.
  Map a track's sections at eighth-note resolution first (level per eighth + low / mid / high per bar): the gaps a
  song already has are the best places for the picture to breathe.
- **Use the track's own drop-outs as gaps**, and put a picture event in them (the snap to an app, the swarm heard alone).
  `music_map.txt` lists them; shift a clip's s0 so a drop-out lands where the picture needs a breath.
- **Stop the music where the words say something** ("Not one frame recorded.": a hard stop, a 0.9 s hall tail, then
  digital silence until the next shot). A stop is louder than a hit.
- **Footage with its own sound plays with it.** The vlog's market (fiddles, crowd) replaced the music under the 16:9 crop,
  at 1×, with the vlog's own cut in it. The NLE scrub before it is the vlog's sound skimmed at the playhead (40 ms Hann
  grains every 22 ms along the comp's `scrollAt`), not a whoosh.
- **Every action the eye follows has its own recording**: each typed glyph a key, each diff clump a tick, each timeline
  track a click a sixteenth apart, a body blow where the crop opens, a heavy glass knock where the phone lands. A dense chain
  is Poisson-timed contacts from a 20-sample impact bank (Kenney glass/plate/tin/generic cut to their strike, ±3.5
  semitones by resampling), plus a swarm of quieter, darker grains behind them; periodicity stayed 0.2–0.35.
- **End on the track's own ending**, not a chorus bar with a convolved hall: ORKAS bar 99 and its own 3.5 s decay fit
  the end card exactly.

**Measure the balance in the band where the sounds live.** Film Z's first mix had every sound 10–35 dB under the music
in 1–6 kHz within 60 ms of its onset (broadband it looked worse: the chain −41 dB RMS under music at −5). That alone reads
as monotonous: nothing but the track is heard. Lifting the sound bus +12 dB and dropping the music 3 dB (comp
`__meta.music.bal = {music, sfx}`) put most accents at −3 to +11 dB against the music in that band (the landing +8.5; a click that falls on a music hit still sits −13), the chain window −3 under the music and the swarm +4 over the drop-out.
`STEMS=1 score.py <comp>` writes the music, sound and chain buses apart for this check.
