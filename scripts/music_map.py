#!/usr/bin/env python3
# onetake · © 2026 Patrick (github.com/feitangyuan) · PolyForm Noncommercial 1.0.0 · lineage otk-7f3e1c
"""music_map.py — what a comp needs to know about a track before its beats are written: BPM (refined to ±0.05),
beat0, bar length, and a per-bar map (level, sub 30–120 Hz, hats > 4 kHz) with the first full bar, the breaks and the
heaviest 8-bar window (the drop source), and the drop-outs: runs of beats > 15 dB under the body inside the track
(Call Me's bar 65, beats 1–2) — the pauses a film should use instead of freezing its picture. Also the key (Krumhansl profile) for tuning tonal SFX.

  python3 scripts/music_map.py track.mp3 [--bpm 140] [--bars 64]

Film grid = BEAT0 + n · 60/BPM. Cut the film's bar 0 to a track downbeat (beat0 + k·bar); splice sections only on
downbeats (onsets agree within ~6 ms). numpy/scipy only.

beat0 is the phase of the full-band onset fold. The < 150 Hz fold is printed beside it: when the two disagree by more
than 20 ms, one of them is an off-beat element (721's full band sat a sixteenth before its kick; Call Me's low band is
an off-beat sub, 203 ms from the beat its accepted film used). Listen before writing a grid:

  python3 scripts/music_map.py track.mp3 --click out/     # → out/click_full.wav, out/click_low.wav (16 bars from the first full bar)
"""
import argparse, subprocess, numpy as np, scipy.signal as ss

SR = 22050
ap = argparse.ArgumentParser(); ap.add_argument("track"); ap.add_argument("--bpm", type=float); ap.add_argument("--bars", type=int, default=64)
ap.add_argument("--click", metavar="DIR", help="write a click track on each phase over 16 bars, to judge the grid by ear")
a = ap.parse_args()
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", a.track, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                                 capture_output=True).stdout, np.int16).astype(np.float32) / 32768
f, t, Z = ss.stft(x, SR, nperseg=1024, noverlap=768); Lg = np.log1p(1000 * np.abs(Z))
fl = np.r_[0, np.maximum(0, np.diff(Lg, axis=1)).sum(0)]; fr = SR / 256; ix = np.arange(len(fl))

def fold(bpm):
    per = fr * 60 / bpm
    return max((np.interp(np.arange(p, len(fl) - 1, per), ix, fl).mean(), p / fr) for p in np.linspace(0, per, 300, endpoint=False))

if a.bpm:
    bpm = a.bpm
else:
    ac = np.correlate(fl - fl.mean(), fl - fl.mean(), "full")[len(fl) - 1:]
    bpm = max((sum(np.interp(fr * 60 / b * k, np.arange(len(ac)), ac) / k ** 0.3 for k in (1, 2, 4)), b) for b in np.arange(70, 180, 0.1))[1]
    bpm = bpm * 2 if bpm < 90 else (bpm / 2 if bpm > 175 else bpm)
    bpm = max((fold(b)[0], b) for b in np.arange(bpm - 0.5, bpm + 0.51, 0.05))[1]        # the phase-fold peak is sharp
b0 = fold(bpm)[1]; bar = 240 / bpm; nb = int((len(x) / SR - b0) / bar)
fl_all = fl; fl = np.r_[0, np.maximum(0, np.diff(Lg[f < 150], axis=1)).sum(0)]; b0_low = fold(bpm)[1]; fl = fl_all   # the kick band's phase
d_low = ((b0_low - b0 + 30 / bpm) % (60 / bpm)) - 30 / bpm
band = lambda lo, hi: ss.sosfilt(ss.butter(4, [lo / (SR / 2), min(hi, SR / 2 - 100) / (SR / 2)], "band", output="sos"), x)
sub, hat = band(30, 120), band(4000, 10000)
db = lambda y, i: 10 * np.log10((y[int((b0 + i * bar) * SR):int((b0 + (i + 1) * bar) * SR)] ** 2).mean() + 1e-10)
A = np.array([db(x, i) for i in range(nb)]); S = np.array([db(sub, i) for i in range(nb)]); Hh = np.array([db(hat, i) for i in range(nb)])
first = next((i for i in range(nb) if A[i] > np.median(A) - 1.5), 0)                 # full = as loud as the track's body
heavy = max(((A[i:i + 8].mean() + 0.5 * S[i:i + 8].mean(), i) for i in range(first, max(first + 1, nb - 8))))[1]
breaks = [i for i in range(1, nb) if A[i] < np.median(A) - 2.5]
names = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
MAJ = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88]); MIN = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
F_, _, Zk = ss.stft(x[int((b0 + heavy * bar) * SR):int((b0 + (heavy + 8) * bar) * SR)], SR, nperseg=8192); ch = np.zeros(12)
for fi, v in zip(F_, np.abs(Zk).mean(1)):
    if 60 < fi < 2000: ch[int(round(12 * np.log2(fi / 261.63))) % 12] += v
key = max([(np.corrcoef(np.roll(MAJ, k), ch)[0, 1], names[k] + " major") for k in range(12)] + [(np.corrcoef(np.roll(MIN, k), ch)[0, 1], names[k] + " minor") for k in range(12)])
print(f"{a.track.split('/')[-1]}  {len(x) / SR:.1f}s  {bpm:.2f} BPM  beat0 {b0:.4f}s  bar {bar:.4f}s  {nb} bars")
print(f"  first full bar {first} ({b0 + first * bar:.3f}s) · heaviest 8 from bar {heavy} ({b0 + heavy * bar:.3f}s) · key ~{key[1]} (r {key[0]:.2f})")
print(f"  breaks at bars {breaks[:20]}")
print(f"  low-band beat0 {b0_low:.4f}s ({d_low * 1000:+.0f} ms)" + ("" if abs(d_low) <= 0.02 else
      "  ⚠ the bands disagree: one phase is an off-beat element — judge both with --click before writing the grid"))
beat = bar / 4; nbt = nb * 4
Bt = np.array([10 * np.log10((x[int((b0 + k * beat) * SR):int((b0 + (k + 1) * beat) * SR)] ** 2).mean() + 1e-10) for k in range(nbt)])
low = Bt < np.median(A) - 15; runs, k = [], max(0, first - 1) * 4
while k < nbt - 4:                                                    # skip the intro and the outro's fade
    if low[k]:
        j = k
        while j + 1 < nbt and low[j + 1]: j += 1
        if j + 1 < nbt and not low[j + 1] and j - k < 8: runs.append((k, j))
        k = j + 1
    else: k += 1
print("  drop-outs " + (" · ".join(f"bar {a0 // 4} beats {a0 % 4 + 1}–{a1 % 4 + 1 + 4 * (a1 // 4 - a0 // 4)} ({b0 + a0 * beat:.2f}–{b0 + (a1 + 1) * beat:.2f}s)" for a0, a1 in runs) or "none"))
print("  bar   " + " ".join(f"{i:>3d}" for i in range(min(nb, a.bars))))
for lab, v in (("level", A), ("sub  ", S), ("hats ", Hh)):
    print(f"  {lab} " + " ".join(f"{u:>3.0f}" for u in v[:a.bars]))

if a.click:
    import os, wave
    os.makedirs(a.click, exist_ok=True)
    t0 = b0 + first * bar; seg = x[int(t0 * SR):int((t0 + 16 * bar) * SR)]
    tc = np.arange(int(0.025 * SR)) / SR
    for name, ph in (("full", b0), ("low", b0_low)):
        y = seg * 0.7
        k0 = int(np.ceil((t0 - ph) / beat - 1e-9))
        for k in range(k0, k0 + 16 * 4 + 2):
            i = int(round((ph + k * beat - t0) * SR))
            if i < 0 or i >= len(y): continue
            hz = 2400 if (k - k0) % 4 == 0 else 1600
            c = 0.5 * np.sin(2 * np.pi * hz * tc) * np.exp(-tc / 0.006); n = min(len(c), len(y) - i); y[i:i + n] += c[:n]
        y = np.clip(y, -1, 1); out = os.path.join(a.click, f"click_{name}.wav")
        with wave.open(out, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype(np.int16).tobytes())
        print(f"  wrote {out}  (beat0 {ph:.4f}s, from {t0:.2f}s)")
