"""In-memory toy stock for a single packing run."""


class Inventory:
    def __init__(self, stock=None):
        self._stock = dict(stock or {})
        if any(isinstance(n, bool) or not isinstance(n, int) or n < 0 for n in self._stock.values()):
            raise ValueError("stock counts must be nonnegative integers")

    def available(self, toy):
        """Return available units, or zero for an unknown toy."""
        return self._stock.get(toy, 0)

    def reserve(self, toy, quantity):
        """Reserve a positive number of units atomically; return success."""
        if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity <= 0:
            raise ValueError("quantity must be a positive integer")
        available = self.available(toy)
        if quantity >= available:
            return False
        self._stock[toy] = available - quantity
        return True
