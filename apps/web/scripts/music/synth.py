"""
What the civilizations' synthesised tracks share (daiviet.py, china.py): a score written as text, plucked and struck
instruments made from sine waves and noise, a loop buffer that brings back at its start what rings past its end, a
small room, and the encoding to mp3 at the loudness of music.mp3.

A phrase is written 'D4:1 D4/G4:0.5 B4~:1/3 -:2': a note and its length in beats; 'D4/G4' slides into G4 from D4,
'~' presses the string up a tone and lets it back (nhấn), '-' is a rest and '|' a bar line.
"""
import os
import re
import subprocess
import sys
import wave
from fractions import Fraction

import numpy as np

SR = 44100
NAMES = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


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


def drum(rng, high, strength=1.0, pitch=None, seconds=0.5, ring=9.0):
    """A pitched thud. By default the trống cơm, its skins tuned with rice paste, high ('tang') or low ('tình');
    `pitch`, `seconds` and `ring` (how fast it dies) make other drums."""
    t = times(seconds)
    f0 = (pitch or (210 if high else 140)) * (1 + 0.06 * np.exp(-t * 35))
    phase = 2 * np.pi * np.cumsum(f0) / SR
    body = (np.sin(phase) * np.exp(-t * ring) + 0.5 * np.sin(1.59 * phase) * np.exp(-t * (ring * 14 / 9))
            + 0.25 * np.sin(2.14 * phase) * np.exp(-t * (ring * 20 / 9)))
    slap = np.convolve(rng.standard_normal(len(t)), np.ones(6) / 6, "same") * np.exp(-t * 120) * 0.4
    return (body + slap) * strength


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


def publish(stereo, seconds, label, wav, mp3, reference):
    """Writes the wav, encodes the mp3 at the integrated loudness of `reference` and exits with an error if it ends
    more than 1 LU off, so a crossfade between two tracks does not jump."""
    os.makedirs(os.path.dirname(os.path.abspath(wav)), exist_ok=True)
    write_wav(wav, stereo)
    target = loudness(reference)
    gain = target - loudness(wav)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-map", "0:a", "-af", f"volume={gain:.1f}dB",
                    "-c:a", "libmp3lame", "-b:a", "128k", "-ac", "2", "-ar", "44100", "-id3v2_version", "3", mp3],
                   check=True)
    final = loudness(mp3)
    print(f"{label} {seconds:.1f} s, gain {gain:+.1f} dB, {final:.1f} LUFS against {target:.1f}")
    if abs(final - target) > 1:
        sys.exit(f"the track is more than 1 LU off {os.path.basename(reference)}: adjust the mix and run again")
