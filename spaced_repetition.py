from datetime import date, timedelta
from enum import IntEnum
from typing import Tuple
from config import SM2_INITIAL_EASE_FACTOR, SM2_MIN_EASE_FACTOR


class SM2Rating(IntEnum):
    AGAIN = 1  # Complete blackout / incorrect recall
    HARD = 2   # Recalled with substantial difficulty
    GOOD = 3   # Correct response after slight hesitation
    EASY = 4   # Perfect, immediate recall


def map_rating_to_quality(rating: SM2Rating) -> int:
    """Map 4-point UI rating to standard SM-2 0-5 quality score."""
    mapping = {
        SM2Rating.AGAIN: 1,
        SM2Rating.HARD: 3,
        SM2Rating.GOOD: 4,
        SM2Rating.EASY: 5,
    }
    return mapping.get(rating, 3)


def calculate_next_review(
    repetition_number: int,
    interval_days: int,
    ease_factor: float,
    rating: SM2Rating,
    review_date: date = None,
) -> Tuple[date, int, int, float]:
    """
    Implements the SuperMemo SM-2 spaced repetition algorithm.

    Args:
        repetition_number: Count of successful reviews in current streak.
        interval_days: Previous interval in days.
        ease_factor: Current ease factor (default starts at 2.5).
        rating: User rating (Again, Hard, Good, Easy).
        review_date: The date on which the review is performed.

    Returns:
        Tuple of (next_review_date, new_repetition_number, new_interval_days, new_ease_factor)
    """
    if review_date is None:
        review_date = date.today()

    quality = map_rating_to_quality(rating)

    # 1. Update Ease Factor
    # EF' = EF + (0.1 - (5 - q) * (0.08 + (5 - q) * 0.02))
    new_ef = ease_factor + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
    if new_ef < SM2_MIN_EASE_FACTOR:
        new_ef = SM2_MIN_EASE_FACTOR

    # 2. Determine new interval and repetition count
    if quality < 3:
        # Failed recall - reset streak
        new_rep = 0
        new_interval = 1
    else:
        # Successful recall
        if repetition_number == 0:
            new_interval = 1
        elif repetition_number == 1:
            new_interval = 4 if rating == SM2Rating.HARD else 6
        else:
            multiplier = new_ef
            if rating == SM2Rating.HARD:
                multiplier *= 0.8
            elif rating == SM2Rating.EASY:
                multiplier *= 1.3
            new_interval = max(1, round(interval_days * multiplier))
        new_rep = repetition_number + 1

    next_date = review_date + timedelta(days=new_interval)
    return next_date, new_rep, new_interval, round(new_ef, 2)
