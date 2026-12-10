"""Weight accounting for the sleigh's cargo, in kilograms."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Parcel:
    toy_kg: float
    packaging_kg: float
    quantity: int = 1

    def __post_init__(self):
        if self.toy_kg < 0 or self.packaging_kg < 0:
            raise ValueError("weights must be nonnegative")
        if isinstance(self.quantity, bool) or not isinstance(self.quantity, int) or self.quantity <= 0:
            raise ValueError("quantity must be a positive integer")


def payload_weight(parcels):
    """Return total cargo weight, including packaging for every parcel."""
    return sum((parcel.toy_kg + parcel.packaging_kg) * parcel.quantity for parcel in parcels)


def fits_sleigh(parcels, capacity_kg):
    """Return whether the cargo is within the nonnegative capacity in kg."""
    if capacity_kg < 0:
        raise ValueError("capacity must be nonnegative")
    return payload_weight(parcels) <= capacity_kg
