"""Tests for synth.py, shared by the civilizations' tracks: npm run music:test (from apps/web)."""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import synth as S  # noqa: E402


class Score(unittest.TestCase):
    def test_a_phrase_reads_as_notes_rests_slides_and_bends(self):
        self.assertEqual(S.parse("D4:1 D4/G4:0.5 | B4~:1/3 -:2"), [
            (0.0, 1.0, 62, False, None), (1.0, 0.5, 67, False, 62), (1.5, 1 / 3, 71, True, None),
            (11 / 6, 2.0, None, False, None)])


class Mixing(unittest.TestCase):
    def test_a_sound_ringing_past_the_end_comes_back_at_the_start(self):
        track = S.Track(1.0)
        track.add(0.9, np.ones(round(0.2 * S.SR)))
        self.assertEqual(track.buf.shape, (2, S.SR))
        self.assertGreater(track.buf[0, 100], 0)  # the last 0.1 s, folded onto the start
        self.assertEqual(track.buf[0, S.SR // 2], 0)  # nothing in the middle
        self.assertGreater(track.buf[0, S.SR - 100], 0)

    def test_a_drum_can_be_lower_and_longer(self):
        rng = np.random.default_rng(1)
        self.assertEqual(len(S.drum(rng, False)), round(0.5 * S.SR))
        self.assertEqual(len(S.drum(rng, False, pitch=70, seconds=1.2, ring=3.5)), round(1.2 * S.SR))


if __name__ == "__main__":
    unittest.main()
