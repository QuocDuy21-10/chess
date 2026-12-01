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
import os
import re
import subprocess
import sys
import wave
from fractions import Fraction

import numpy as np

SR = 44100
BPM = 120  # the sheet says "nhanh hoạt", fast and lively
BEAT = 60 / BPM
SCALE = {7, 9, 11, 0, 2, 4}  # the pitch classes the sheet uses: G A B C D E (C only as a passing note)
NAMES = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}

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


def midi(name):
    """'G5' -> 79."""
    return 12 * (int(name[1:]) + 1) + NAMES[name[0]]


def parse(phrase):
    """'D4:1 D4/G4:0.5 B4~:1/3 -:2' -> [(start beat, beats, midi note or None, bend, grace note or None)]. 'D4/G4'
    slides into G4 from D4; '~' presses the string up a tone and lets it back (nhấn); '|' is a bar line."""
    notes, t = [], Fraction(0)
    for token in phrase.split():
        if token == "|":
            continue
        name, beats = token.split(":")
        bend = name.endswith("~")
        grace, _, name = name.rstrip("~").rpartition("/")
        notes.append((float(t), float(Fraction(beats)), None if name == "-" else midi(name), bend,
                      midi(grace) if grace else None))
        t += Fraction(beats)
    return notes


def loop_seconds():
    return len(PASSES) * len(ROOTS.split()) * 4 * BEAT


# ---------------------------------------------------------------- instruments

def freq(note):
    return 440.0 * 2 ** ((note - 69) / 12)


def times(seconds):
    return np.arange(int(seconds * SR)) / SR


def glide(t, note, start=None, bend=False, over=0.07):
    """The frequency over time: sliding from `start` into `note` within `over` seconds, and with `bend` pressed up a
    tone and let back."""
    f = np.full_like(t, freq(note))
    if start is not None:
        f *= 2 ** ((start - note) / 12 * np.clip(1 - t / over, 0, 1))
    if bend:
        press = np.clip((t - 0.12) / 0.1, 0, 1) * np.clip((0.55 - t) / 0.15, 0, 1)
        f *= 2 ** (2 * press / 12)
    return f


def tranh(note, seconds, rng, bend=False, grace=None):
    """The đàn tranh: a steel string plucked near its end, rich in harmonics that die high ones first, and the short
    scratch of the fingerpick."""
    t = times(seconds + 1.5)
    phase = 2 * np.pi * np.cumsum(glide(t, note, grace, bend)) / SR
    tone = sum(abs(np.sin(n * np.pi * 0.17)) / n ** 1.2 * np.sin(n * phase) * np.exp(-t * (1.2 + 0.7 * n ** 1.4))
               for n in range(1, 13))
    pick = np.convolve(rng.standard_normal(len(t)), [1, -1], "same") * np.exp(-t * 400) * 0.3
    return (tone + pick) * np.minimum(1, t / 0.002)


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


def drum(rng, high, strength=1.0):
    """The trống cơm, its skins tuned with rice paste: a short pitched thud, high ('tang') or low ('tình')."""
    t = times(0.5)
    f0 = (210 if high else 140) * (1 + 0.06 * np.exp(-t * 35))
    phase = 2 * np.pi * np.cumsum(f0) / SR
    body = (np.sin(phase) * np.exp(-t * 9) + 0.5 * np.sin(1.59 * phase) * np.exp(-t * 14)
            + 0.25 * np.sin(2.14 * phase) * np.exp(-t * 20))
    slap = np.convolve(rng.standard_normal(len(t)), np.ones(6) / 6, "same") * np.exp(-t * 120) * 0.4
    return (body + slap) * strength


def block():
    """A wood block (mõ): a short hollow knock."""
    t = times(0.09)
    return (np.sin(2 * np.pi * 950 * t) + 0.5 * np.sin(2 * np.pi * 1420 * t)) * np.exp(-t * 70)


# ---------------------------------------------------------------- mixing

class Track:
    """A stereo buffer exactly one loop long. What rings past the end comes back in at the start, so the loop joins
    without a gap."""

    def __init__(self, seconds):
        self.buf = np.zeros((2, round(seconds * SR)))

    def add(self, at, sound, gain=1.0, pan=0.0):
        n = self.buf.shape[1]
        assert len(sound) <= n, "a sound longer than the loop"
        angle = (pan + 1) * np.pi / 4  # constant power: -1 left, 0 centre, 1 right
        stereo = np.outer((np.cos(angle), np.sin(angle)), sound * gain)
        start = round(at * SR) % n
        first = min(len(sound), n - start)
        self.buf[:, start:start + first] += stereo[:, :first]
        self.buf[:, :len(sound) - first] += stereo[:, first:]


TAPS = ((0.023, 0.3), (0.037, 0.25), (0.053, 0.2), (0.071, 0.16), (0.097, 0.12), (0.131, 0.08))


def room(buf):
    """A small room: a cloud of short reflections, each side's from the other for width, a little duller than the
    sound itself, and wrapped round the loop like everything else."""
    wet = np.zeros_like(buf)
    for delay, gain in TAPS:
        wet[0] += gain * np.roll(buf[1], round(delay * SR))
        wet[1] += gain * np.roll(buf[0], round(delay * 1.13 * SR))
    soften = np.ones(5) / 5
    return buf + np.stack([np.convolve(side, soften, "same") for side in wet])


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


def write_wav(path, stereo):
    data = (np.clip(stereo.T, -1, 1) * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())


def loudness(path):
    """Integrated loudness in LUFS, from ffmpeg's ebur128 summary."""
    err = subprocess.run(["ffmpeg", "-nostats", "-i", path, "-filter_complex", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True, check=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", err)[-1])


def main():
    wav, mp3, reference = sys.argv[1:4]
    os.makedirs(os.path.dirname(os.path.abspath(wav)), exist_ok=True)
    write_wav(wav, render())
    target = loudness(reference)
    gain = target - loudness(wav)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-map", "0:a", "-af", f"volume={gain:.1f}dB",
                    "-c:a", "libmp3lame", "-b:a", "128k", "-ac", "2", "-ar", "44100", "-id3v2_version", "3", mp3],
                   check=True)
    final = loudness(mp3)
    print(f"DAIVIET {loop_seconds():.1f} s, gain {gain:+.1f} dB, {final:.1f} LUFS against {target:.1f}")
    if abs(final - target) > 1:
        sys.exit("the track is more than 1 LU off music.mp3: adjust the mix and run again")


if __name__ == "__main__":
    main()
