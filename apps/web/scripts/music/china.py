"""
The Chinese music: "Mo Li Hua" (茉莉花), a folk song, arranged for this game and synthesised from scratch: no existing
recording or arrangement is used. The melody is the one John Barrow printed in Travels in China (London, 1804),
page 316 ("Moo-lee-wha", taken down by Mr. Hüttner), read from the archive.org scan travelsinchinaco00barr; it is
public domain. It is not the version sung today. A song of the Qing era, not music of the Qin or Han.

The print is in common time with two sharps, 14 bars, no pickup and no ornaments; it uses only G A B D E and ends on D.
One reading: in bar 7 the beam joining the last two eighths printed only as a stub on the second.

The tune is played three times: the guzheng alone, bells closing each phrase; then the dizi (flute) leads, at the
printed pitch since the tune climbs to G5, over the guzheng and a light drum; then both lead over the full drum.

Run (from apps/web):  npm run music:china
  -> assets-src/music/china.wav, then public/audio/music-china.mp3 at the loudness of public/audio/music.mp3
Tests:                npm run music:test
"""
import sys

import numpy as np

from synth import SR, Track, drum, freq, glide, midi, parse, publish, room, times, tranh

BEATS = 4  # quarter-note beats per bar: common time
SCALE = {7, 9, 11, 2, 4}  # the five pitch classes the plate uses: G A B D E
# The melody at the plate's pitch, bar by bar.
TUNE = (
    "B4:1 B4:0.5 D5:0.5 E5:0.5 G5:0.5 G5:0.5 E5:0.5 | D5:1 D5:0.5 E5:0.5 D5:1 -:1 | "
    "B4:1 B4:0.5 D5:0.5 E5:0.5 G5:0.5 G5:0.5 E5:0.5 | D5:1 D5:0.5 E5:0.5 D5:1 -:1 | "
    "D5:1 D5:1 D5:1 B4:0.5 D5:0.5 | E5:1 E5:1 D5:2 | B4:1 A4:0.5 B4:0.5 D5:1 B4:0.5 A4:0.5 | "
    "G4:1 G4:0.5 A4:0.5 G4:2 | B4:0.5 A4:0.5 G4:0.5 B4:0.5 A4:1.5 B4:0.5 | D5:1 E5:0.5 G5:0.5 D5:2 | "
    "A4:1 B4:0.5 D5:0.5 A4:0.5 B4:0.5 G4:0.5 E4:0.5 | D4:2 E4:1 G4:1 | "
    "A4:1.5 B4:0.5 G4:0.5 A4:0.5 G4:0.5 E4:0.5 | D4:2 -:2"
)
# One root per bar: the final, D, or its fifth, A, in the bars that dwell on A.
ROOTS = "D2 D2 D2 D2 D2 D2 D2 D2 A2 D2 A2 D2 A2 D2"
PHRASE_ENDS = (1, 3, 5, 7, 9, 11, 13)  # 0-based bars where a phrase closes

BPM = 90  # a song's walking pace
BEAT = 60 / BPM
ACCOMPANIMENT = (0, 7, 12, 7)  # the guzheng's low notes, one a beat, above the bar's root
LIGHT = ((0, 0.8),)  # drum strokes: (beat, strength)
FULL = ((0, 1.0),) + tuple((b, 0.45) for b in range(1, BEATS))
PASSES = [
    {"lead": "zheng", "drum": ()},
    {"lead": "dizi", "drum": LIGHT},
    {"lead": "both", "drum": FULL},
]
# A bell's partials: (ratio to the strike note, level, how fast it dies)
BELL = ((1.0, 1.0, 1.1), (2.0, 0.55, 1.7), (2.4, 0.45, 2.1), (3.0, 0.3, 2.9), (4.2, 0.2, 4.2), (5.4, 0.12, 5.6))


def loop_seconds():
    return len(PASSES) * len(ROOTS.split()) * BEATS * BEAT


# ---------------------------------------------------------------- instruments

def dizi(note, seconds, rng, start=None):
    """The dizi: a bamboo flute, nearly a pure tone with a few harmonics, a breath as each note starts, a slow vibrato
    that comes in on long notes, and the faint buzz of its membrane."""
    t = times(seconds + 0.15)
    f = glide(t, note, start, over=0.05)
    f = f * 2 ** (0.2 / 12 * np.sin(2 * np.pi * 5.5 * t) * np.clip((t - 0.3) / 0.3, 0, 1))
    phase = 2 * np.pi * np.cumsum(f) / SR
    tone = np.sin(phase) + 0.25 * np.sin(2 * phase) + 0.1 * np.sin(3 * phase) + 0.04 * np.sin(4 * phase)
    noise = rng.standard_normal(len(t))
    breath = np.convolve(noise, np.ones(8) / 8, "same") * np.exp(-t * 20) * 0.3
    buzz = np.diff(noise, prepend=0.0) * 0.02 * np.abs(np.sin(phase))
    fade = np.clip((seconds + 0.15 - t) / 0.15, 0, 1)
    return ((tone + buzz) * np.minimum(1, t / 0.03) + breath) * fade


def bell(note, rng, seconds=3.0):
    """A bianzhong bell: bronze, so its partials are not harmonic and the high ones die first, after a bright strike."""
    t = times(seconds)
    tone = sum(level * np.sin(2 * np.pi * freq(note) * ratio * t) * np.exp(-t * decay) for ratio, level, decay in BELL)
    strike = np.convolve(rng.standard_normal(len(t)), [1, -1], "same") * np.exp(-t * 300) * 0.25
    return (tone + strike) * np.minimum(1, t / 0.001)


def render(seed=2):
    rng = np.random.default_rng(seed)
    track = Track(loop_seconds())
    tune, roots = parse(TUNE), ROOTS.split()
    bar = BEATS * BEAT

    def nudge():  # a player is never exactly on the beat
        return rng.normal(0, 0.004)

    def vel():  # nor exactly as loud twice
        return 1 + rng.normal(0, 0.06)

    for p, part in enumerate(PASSES):
        start, prev = p * len(roots) * bar, None
        for beat, beats, note, bend, grace in tune:
            if note is None:
                continue
            at, seconds = start + beat * BEAT + nudge(), beats * BEAT
            if part["lead"] != "dizi":  # the guzheng leads alone, or alongside the flute
                gain = 0.3 if part["lead"] == "zheng" else 0.16
                track.add(at, tranh(note, seconds, rng, bend, grace), gain * vel(), -0.15)
            if part["lead"] != "zheng":  # the flute, gliding from its last note
                track.add(at, dizi(note, seconds, rng, grace or prev), 0.3 * vel(), 0.15)
                prev = note
            if part["lead"] == "dizi":  # the guzheng follows softly
                track.add(at, tranh(note, seconds, rng, False, grace), 0.12 * vel(), -0.3)
        for b, root in enumerate(roots):
            downbeat = start + b * bar
            for k in range(BEATS):
                step = ACCOMPANIMENT[k % len(ACCOMPANIMENT)]
                track.add(downbeat + k * BEAT + nudge(), tranh(midi(root) + step, BEAT, rng), 0.1 * vel(), 0.35)
            for beat, strength in part["drum"]:
                track.add(downbeat + beat * BEAT + nudge(), drum(rng, False, strength, pitch=70, seconds=1.2, ring=3.5),
                          0.5 * vel())
            if b in PHRASE_ENDS:
                track.add(downbeat + nudge(), bell(midi(root) + 24, rng), 0.2 * vel(), -0.4)
    out = room(track.buf)
    return out / np.abs(out).max() * 0.89  # peak at -1 dBFS


def main():
    publish(render(), loop_seconds(), "CHINA", *sys.argv[1:4])


if __name__ == "__main__":
    main()
