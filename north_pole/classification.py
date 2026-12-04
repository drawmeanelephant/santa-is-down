"""The annual behavioral review, reduced to a number by management."""


NICE_THRESHOLD = 70


def classify(score):
    """Classify an integer score from 0 through 100, inclusive.

    Scores of 70 and above are nice; lower scores are naughty.
    """
    if isinstance(score, bool) or not isinstance(score, int) or not 0 <= score <= 100:
        raise ValueError("score must be an integer between 0 and 100")
    return "nice" if score >= NICE_THRESHOLD else "naughty"
