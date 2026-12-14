from fractions import Fraction
from math import log2
from random import Random


def sample_error_vector(n: int, p: Fraction, rng: Random) -> list[int]:
    return [1 if rng.randrange(p.denominator) < p.numerator else 0 for _ in range(n)]

def bsc_capacity(p: Fraction) -> float:
    # Начало фрагмента ChatGPT: округление очень малой вероятности до нуля.
    if float(p) == 0.0:
        return 1.0
    # Конец фрагмента ChatGPT.
    return 1 + p * log2(p) + (1 - p) * log2(1 - p)
