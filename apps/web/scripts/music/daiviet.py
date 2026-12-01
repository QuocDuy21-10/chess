"""
The Đại Việt music: "Trống cơm", a song of northern Vietnam, arranged for this game and synthesised from scratch: no
existing recording or arrangement is used. Most sources give it as a folk song (dân ca Bắc Bộ); the 1973 Saigon sheet
the melody is transcribed from (Sơn Châu press, permit 2165-PTUDV/KBCNT/KSALP) credits Y Vân with music and lyrics.
The owner accepted that ambiguity on 2026-12-01 (public/audio/CREDITS.md).

The tune is played twice (28 bars each, 4/4 at 120 BPM): first the đàn tranh (zither) leads over a light rice drum,
then the đàn bầu (monochord) takes it, the zither following softly, over the full drum and the wood block.

Run (from apps/web):  npm run music:daiviet
  -> assets-src/music/daiviet.wav, then public/audio/music-daiviet.mp3 at the loudness of public/audio/music.mp3
Tests:                npm run music:test
"""
import sys

import numpy as np

from synth import SR, Track, drum, glide, midi, parse, publish, room, times, tranh

BPM = 120  # the sheet says "nhanh hoạt", fast and lively
BEAT = 60 / BPM
SCALE = {7, 9, 11, 0, 2, 4}  # the pitch classes the sheet uses: G A B C D E (C only as a passing note)

# The melody at the sheet's pitch, bar by bar. Its pickup (D4) ends bar 28, so the loop runs straight into bar 1.
TUNE = (
    "D4:1 G4:1 G4:1 G4:0.5 D4:0.5 | D4:1.5 D4:0.5 D4:1 G4:1 | "
    "D4/G4:1 G4:0.5 G4:0.5 D4:1 D4:0.5 C4:0.5 | D4:1 G4:0.5 G4:0.5 D4:1 D4:0.5 C4:0.5 | D4~:2 -:1 G4:1 | "
    "G4:1.5 A4:0.5 G4:1 G4:0.5 A4:0.5 | B4~:2 -:1 G4:1 | G4:1.5 A4:0.5 G4:1 G4:0.5 A4:0.5 | "
    "B4:1 B4:0.5 B4:0.5 D4:1 E4:0.5 -:0.5 | D4:1 E4:0.5 -:0.5 D4:0.5 E4:0.5 D4:0.5 E4:0.5 | "
    "G4:1 G4:0.5 G4:0.5 E4:0.5 D4:0.5 E4:0.5 G4:0.5 | D4:1 D4:0.5 E4:0.5 G4:1 E4:0.5 D4:0.5 | D4:2 -:0.5 D4:1 D4:0.5 | "
    "G4:1 G4:0.5 G4:0.5 D4:0.5 E4:0.5 D4:0.5 E4:0.5 | G4:2 -:0.5 D4:1 D4:0.5 | "
    "G4:1 G4:0.5 G4:0.5 D4:0.5 E4:0.5 D4:0.5 E4:0.5 | G4:2 -:1 G4:1 | G4:1.5 A4:0.5 G4:1 A4:1 | "
    "D4/D5:2 D5:1 E5:1 | D5:1 -:0.5 D5:0.5 D5:1 B4:0.5 A4:0.5 | B4~:2 -:1 B4:1 | B4:1.5 D5:0.5 D5:1 B4:0.5 A4:0.5 | "
    "G4:1 E4:1 G4:1 E4:1 | D4:2 -:1 D4:1/3 E4:1/3 D4:1/3 | B3:1 D4:1 B3:0.5 D4:0.5 B3:0.5 A3:0.5 | "
    "G3:2 -:1 D4:1/3 E4:1/3 D4:1/3 | B3:1 D4:1 B3:0.5 D4:0.5 B3:0.5 A3:0.5 | G3:2 -:1 D4:1"
)
# The zither's low accompaniment, one root per bar: root, fifth, octave, fifth.
ROOTS = "G2 D2 G2 G2 D2 G2 G2 G2 G2 D2 G2 D2 D2 G2 G2 G2 G2 G2 D2 D2 G2 G2 E2 D2 G2 G2 G2 G2"
LIGHT = ((0, False, 1.0), (2, False, 0.7))  # rice drum strokes: (beat, high, strength)
FULL = ((0, False, 1.0), (1.5, True, 0.6), (2, False, 0.8), (3, True, 0.7), (3.5, True, 0.5))
PASSES = [
    {"lead": "tranh", "drums": LIGHT, "block": False, "accomp": 0.09},
    {"lead": "bau", "drums": FULL, "block": True, "accomp": 0.11},
]


def loop_seconds():
    return len(PASSES) * len(ROOTS.split()) * 4 * BEAT


# ---------------------------------------------------------------- instruments

def bau(note, seconds, rng, start=None):
    """The đàn bầu: one string played in harmonics, so a nearly pure tone; the player glides into each note from the
    last and rocks the rod for a slow, wide vibrato."""
    t = times(seconds + 0.25)
    f = glide(t, note, start, over=0.09)
    f = f * 2 ** (0.25 / 12 * np.sin(2 * np.pi * 5.0 * t) * np.clip((t - 0.2) / 0.3, 0, 1))
    phase = 2 * np.pi * np.cumsum(f) / SR
    tone = np.sin(phase) + 0.12 * np.sin(2 * phase) + 0.04 * np.sin(3 * phase)
    env = np.minimum(1, t / 0.008) * (0.55 + 0.45 * np.exp(-t * 6)) * np.exp(-t * 0.7)
    env *= np.clip((seconds + 0.25 - t) / 0.25, 0, 1)
    pluck = rng.standard_normal(len(t)) * np.exp(-t * 300) * 0.15
    return tone * env + pluck


def block():
    """A wood block (mõ): a short hollow knock."""
    t = times(0.09)
    return (np.sin(2 * np.pi * 950 * t) + 0.5 * np.sin(2 * np.pi * 1420 * t)) * np.exp(-t * 70)


def render(seed=1):
    rng = np.random.default_rng(seed)
    track = Track(loop_seconds())
    tune, roots = parse(TUNE), ROOTS.split()
    bar = 4 * BEAT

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
            if part["lead"] == "tranh":
                track.add(at, tranh(note, seconds, rng, bend, grace), 0.3 * vel(), -0.15)
            else:  # the monochord an octave up, gliding from its last note; the zither follows softly at pitch
                track.add(at, bau(note + 12, seconds, rng, grace + 12 if grace else prev), 0.34 * vel(), 0.15)
                track.add(at, tranh(note, seconds, rng, False, grace), 0.12 * vel(), -0.3)
                prev = note + 12
        for b, root in enumerate(roots):
            downbeat = start + b * bar
            for k, step in enumerate((0, 7, 12, 7)):
                track.add(downbeat + k * BEAT + nudge(), tranh(midi(root) + step, BEAT, rng), part["accomp"] * vel(), 0.35)
            for beat, high, strength in part["drums"]:
                track.add(downbeat + beat * BEAT + nudge(), drum(rng, high, strength), 0.45 * vel())
            if part["block"]:
                for beat in (1, 3):
                    track.add(downbeat + beat * BEAT + nudge(), block(), 0.05 * vel(), 0.4)
    out = room(track.buf)
    return out / np.abs(out).max() * 0.89  # peak at -1 dBFS


def main():
    publish(render(), loop_seconds(), "DAIVIET", *sys.argv[1:4])


if __name__ == "__main__":
    main()
