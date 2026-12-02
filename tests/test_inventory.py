import unittest

from north_pole.inventory import Inventory


class InventoryTests(unittest.TestCase):
    def test_reservation_decrements_stock(self):
        inventory = Inventory({"train": 5})
        self.assertTrue(inventory.reserve("train", 2))
        self.assertEqual(inventory.available("train"), 3)

    def test_over_reservation_does_not_change_stock(self):
        inventory = Inventory({"train": 2})
        self.assertFalse(inventory.reserve("train", 3))
        self.assertEqual(inventory.available("train"), 2)
        self.assertEqual(inventory.available("unknown"), 0)

    def test_invalid_counts(self):
        with self.assertRaises(ValueError):
            Inventory({"train": -1})
        for quantity in (0, -1, True, 1.5):
            with self.subTest(quantity=quantity), self.assertRaises(ValueError):
                Inventory().reserve("train", quantity)

    def test_reserve_all_available_units(self):
        inventory = Inventory({"train": 2})
        self.assertTrue(inventory.reserve("train", 2))
        self.assertEqual(inventory.available("train"), 0)
