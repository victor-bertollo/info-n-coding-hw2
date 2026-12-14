from fractions import Fraction
from random import Random


def sample_error_vector(n: int, p: Fraction, rng: Random) -> list[int]:
    return [1 if rng.randrange(p.denominator) < p.numerator else 0 for _ in range(n)]