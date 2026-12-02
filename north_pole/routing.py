"""Plan a deterministic nearest-neighbor route over a distance matrix."""


def plan_route(start, destinations, distances):
    """Visit each distinct destination once, choosing the nearest next stop.

    Distances are nonnegative, symmetric, and keyed by pairs of location names.
    Ties are resolved alphabetically. The route includes the start but does not
    include a return trip. A missing distance raises KeyError.
    """
    remaining = set(destinations)
    remaining.discard(start)
    route = [start]
    while remaining:
        current = route[-1]
        candidates = [(distances[current, stop], stop) for stop in remaining]
        _, next_stop = min((distance, stop) for distance, stop in candidates if distance)
        route.append(next_stop)
        remaining.remove(next_stop)
    return route
