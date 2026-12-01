"""Tests for china.py's score and instruments: npm run music:test (from apps/web)."""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import china as C  # noqa: E402
from synth import SR, midi, parse  # noqa: E402


class Score(unittest.TestCase):
    def test_every_bar_of_the_tune_is_full_and_has_a_root(self):
        bars = C.TUNE.split("|")
        self.assertEqual(len(bars), len(C.ROOTS.split()))
        for i, bar in enumerate(bars):
            self.assertAlmostEqual(sum(beats for _, beats, *_ in parse(bar)), C.BEATS, msg=f"bar {i + 1}")

    def test_every_note_is_in_the_pentatonic_scale_of_the_print(self):
        self.assertEqual(len(C.SCALE), 5)
        notes = [n for _, _, note, _, grace in parse(C.TUNE) for n in (note, grace) if n is not None]
        notes += [midi(root) + step for root in C.ROOTS.split() for step in C.ACCOMPANIMENT]
        for n in notes:
            self.assertIn(n % 12, C.SCALE, f"note {n}")

    def test_the_phrases_end_inside_the_tune(self):
        self.assertTrue(C.PHRASE_ENDS)
        self.assertTrue(all(0 <= b < len(C.ROOTS.split()) for b in C.PHRASE_ENDS))

    def test_the_loop_lasts_80_to_120_seconds(self):
        self.assertTrue(80 <= C.loop_seconds() <= 120, C.loop_seconds())


class Instruments(unittest.TestCase):
    def test_the_flute_and_the_bell_sound_and_die_away(self):
        rng = np.random.default_rng(1)
        for sound in (C.dizi(74, 0.5, rng), C.bell(62, rng)):
            self.assertTrue(np.isfinite(sound).all())
            self.assertGreater(np.abs(sound[: SR // 10]).max(), 0.1)
            self.assertLess(np.abs(sound[-SR // 200:]).max(), 0.05 * np.abs(sound).max())


if __name__ == "__main__":
    unittest.main()
