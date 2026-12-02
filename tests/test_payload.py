import unittest

from north_pole.payload import Parcel, fits_sleigh, payload_weight


class PayloadTests(unittest.TestCase):
    def test_unwrapped_cargo_and_capacity(self):
        cargo = [Parcel(2.0, 0, 3), Parcel(1.0, 0)]
        self.assertEqual(payload_weight(cargo), 7.0)
        self.assertTrue(fits_sleigh(cargo, 7.0))
        self.assertFalse(fits_sleigh(cargo, 6.9))
        self.assertEqual(payload_weight([]), 0)

    def test_invalid_inputs(self):
        for args in ((-1, 0, 1), (1, -1, 1), (1, 0, 0), (1, 0, True)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                Parcel(*args)
        with self.assertRaises(ValueError):
            fits_sleigh([], -1)

    def test_packaging_counts_for_each_parcel(self):
        cargo = [Parcel(2.0, 0.5, 3)]
        self.assertEqual(payload_weight(cargo), 7.5)
