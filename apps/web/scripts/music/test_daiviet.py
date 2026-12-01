"""Tests for daiviet.py's score and mixing: npm run music:test (from apps/web)."""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import daiviet as D  # noqa: E402


class Score(unittest.TestCase):
    def test_a_phrase_reads_as_notes_rests_slides_and_bends(self):
        self.assertEqual(D.parse("D4:1 D4/G4:0.5 | B4~:1/3 -:2"), [
            (0.0, 1.0, 62, False, None), (1.0, 0.5, 67, False, 62), (1.5, 1 / 3, 71, True, None),
            (11 / 6, 2.0, None, False, None)])

    def test_every_bar_of_the_tune_has_four_beats_and_a_root(self):
        bars = D.TUNE.split("|")
        self.assertEqual(len(bars), len(D.ROOTS.split()))
        for i, bar in enumerate(bars):
            self.assertAlmostEqual(sum(beats for _, beats, *_ in D.parse(bar)), 4, msg=f"bar {i + 1}")

    def test_every_note_is_in_the_songs_scale(self):
        notes = [n for _, _, note, _, grace in D.parse(D.TUNE) for n in (note, grace) if n is not None]
        notes += [D.midi(root) + step for root in D.ROOTS.split() for step in (0, 7, 12)]
        for n in notes:
            self.assertIn(n % 12, D.SCALE, f"note {n}")

    def test_the_loop_lasts_80_to_120_seconds(self):
        self.assertTrue(80 <= D.loop_seconds() <= 120, D.loop_seconds())


class Mixing(unittest.TestCase):
    def test_a_sound_ringing_past_the_end_comes_back_at_the_start(self):
        track = D.Track(1.0)
        track.add(0.9, np.ones(round(0.2 * D.SR)))
        self.assertEqual(track.buf.shape, (2, D.SR))
        self.assertGreater(track.buf[0, 100], 0)  # the last 0.1 s, folded onto the start
        self.assertEqual(track.buf[0, D.SR // 2], 0)  # nothing in the middle
        self.assertGreater(track.buf[0, D.SR - 100], 0)


if __name__ == "__main__":
    unittest.main()
