from collections import deque
from dataclasses import dataclass
from fractions import Fraction
from math import comb
import random

type Matrix = list[list[int]]
type SyndromeTable = dict[tuple[int, ...], list[int]]

@dataclass(frozen=True)
class DecodeResult:
    syndrome: tuple[int, ...]
    error: tuple[int, ...]
    corrected_word: tuple[int, ...]
    message: tuple[int, ...]

def build_parity_check_matrix(generator: Matrix) -> Matrix:
    k = len(generator)

    if k == 0:
        raise ValueError("matrix is empty")

    n = len(generator[0])

    for i in range(1, k):
        l = len(generator[i])

        if l != n:
            raise ValueError(f"rows are not equal. expected {n}, got {l} in {i + 1} row")

    if not (1 <= k < n):
        raise ValueError(f"n and k should be 1 <= k < n, got {n!r}, {k!r}")

    r = n - k
    h: Matrix = [[0 for _ in range(n)] for _ in range(r)]

    for i in range(r):
        for j in range(k):
            h[i][j] = generator[j][k + i]

    for i in range(r):
        h[i][k + i] = 1

    return h

def encode(message: list[int], generator: Matrix) -> list[int]:
    k = len(generator)
    n = len(generator[0])

    if len(message) != k:
        raise ValueError(f"message has {len(message)} length, expected {k}")

    word = [0 for _ in range(n)]

    for i, bit in enumerate(message):
        if not bit:
            continue

        for j in range(n):
            word[j] ^= generator[i][j]

    return word

def compute_syndrome(word: list[int], parity_check: Matrix) -> tuple[int, ...]:
    r = len(parity_check)
    n = len(parity_check[0])

    if len(word) != n:
        raise ValueError("word and parity check should have same length")

    syndrome = [0 for _ in range(r)]

    for i in range(r):
        for j in range(n):
            syndrome[i] ^= word[j] * parity_check[i][j]

    return tuple(syndrome)

def build_syndrome_table(parity_check: Matrix) -> SyndromeTable:
    r = len(parity_check)
    n = len(parity_check[0])
    size = 1 << r

    vec_by_syndrome: SyndromeTable = {tuple(0 for _ in range(r)): [0 for _ in range(n)]}
    dq: deque[tuple[int, ...]] = deque([tuple(0 for _ in range(r))])

    while len(vec_by_syndrome) < size:
        syndrome = dq.popleft()
        vec = vec_by_syndrome[syndrome]

        for i in range(n):
            new_vec = vec.copy()
            new_vec[i] ^= 1
            raw_new_syndrome = list(syndrome)

            for j in range(r):
                raw_new_syndrome[j] ^= parity_check[j][i]

            new_syndrome = tuple(raw_new_syndrome)

            if new_syndrome not in vec_by_syndrome:
                vec_by_syndrome[new_syndrome] = new_vec
                dq.append(new_syndrome)

    return vec_by_syndrome

def decode(word: list[int], parity_check: Matrix, syndrome_table: SyndromeTable) -> DecodeResult:
    word_len = len(word)
    syndrome = compute_syndrome(word, parity_check)
    correction_vec = syndrome_table[syndrome]
    corrected_word = [word[i] ^ correction_vec[i] for i in range(word_len)]
    k = word_len - len(parity_check)
    return DecodeResult(syndrome, tuple(correction_vec), tuple(corrected_word), tuple(corrected_word[:k]))

def leader_weight_spectrum(syndrome_table: SyndromeTable, n: int) -> list[int]:
    spectrum = [0 for _ in range(n + 1)]

    for leader in syndrome_table.values():
        spectrum[sum(leader)] += 1

    return spectrum

def decoding_error_probability(spectrum: list[int], p: Fraction) -> Fraction:
    s = Fraction(0)
    n = len(spectrum) - 1

    for i in range(len(spectrum)):
        s += spectrum[i] * (p ** i) * ((1 - p) ** (n - i))

    return 1 - s

def minimum_distance(parity_check: Matrix) -> int:
    r = len(parity_check)
    n = len(parity_check[0])
    unreachable = n + 1
    size = 1 << r
    min_weights = bytearray([unreachable for _ in range(size)])
    min_weights[0] = 0
    best = unreachable

    for bits in zip(*parity_check):
        c = 0

        for bit in bits:
            c = (c << 1) | bit

        prev_weight = min_weights[c]

        if prev_weight != unreachable:
            best = min(best, prev_weight + 1)

        updated_weights = min_weights.copy()

        for syndrome, weight in enumerate(updated_weights):
            if weight == unreachable:
                continue

            next_syndrome = syndrome ^ c
            updated_weights[next_syndrome] = min(
                updated_weights[next_syndrome],
                weight + 1
            )

        min_weights = updated_weights

    return best

def hamming_upper_bound(n: int, r: int) -> int:
    limit = 1 << r
    s = 0
    t = 0

    while True:
        s += comb(n, t)

        if s > limit:
            break

        t += 1

    return 2 * t

def singleton_upper_bound(r: int) -> int:
    return r + 1

def gilbert_varshamov_lower_bound(n: int, r: int) -> int:
    limit = 1 << r
    s = 0
    d = 0

    while True:
        s += comb(n - 1, d)

        if s >= limit:
            break

        d += 1

    return d + 1

def generate_generator_matrix(n: int, k: int, seed: int) -> Matrix:
    if not (1 <= k < n):
        raise ValueError(f"n and k should be 1 <= k < n, got {n!r}, {k!r}")

    rng = random.Random(seed)
    matrix: Matrix = [[0 for _ in range(n)] for _ in range(k)]


    # I_k
    for i in range(k):
        matrix[i][i] = 1

    # G_0
    for c in range(k, n):
        for r in range(k):
            matrix[r][c] = rng.choice([0, 1])

    return matrix

def evaluate_rate_candidates(n: int, p: Fraction, seed: int) -> list[tuple[int, Fraction]]:
    candidates: list[tuple[int, Fraction]] = []
    min_k = max(1, n - 16)

    for k in range(n - 1, min_k  - 1, -1):
        generator = generate_generator_matrix(n, k, seed)
        parity_check = build_parity_check_matrix(generator)
        syndrome_table = build_syndrome_table(parity_check)
        spectrum = leader_weight_spectrum(syndrome_table, n)
        error = decoding_error_probability(spectrum, p)
        candidates.append((k, error))

    return candidates

def prange_bound(n: int, r: int, w: int) -> tuple[int, Fraction, int, Fraction]:
    if not (1 <= r < n):
        raise ValueError(f"n and r should be 1 <= r < n, got {n!r}, {r!r}")

    if not (0 <= w <= r):
        raise ValueError(f"w and r should be 0 <= w <= r, got {w!r}, {r!r}")

    size = 1 << r
    a = Fraction(comb(n, w), comb(r, w))
    volume = n * size
    cond_a = a * r ** 2 * n

    return size, a, volume, cond_a