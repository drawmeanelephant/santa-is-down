import unittest

from north_pole.classification import classify


class ClassificationTests(unittest.TestCase):
    def test_scores_on_either_side(self):
        self.assertEqual(classify(69), "naughty")
        self.assertEqual(classify(71), "nice")
        self.assertEqual(classify(0), "naughty")
        self.assertEqual(classify(100), "nice")

    def test_invalid_scores(self):
        for score in (-1, 101, 70.5, True, "70"):
            with self.subTest(score=score), self.assertRaises(ValueError):
                classify(score)

    def test_threshold_is_nice(self):
        self.assertEqual(classify(70), "nice")
