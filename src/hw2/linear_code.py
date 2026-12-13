from collections import deque

type Matrix = list[list[int]]
type SyndromeTable = dict[tuple[int, ...], list[int]]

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

def decode(word: list[int], parity_check: Matrix, syndrome_table: SyndromeTable) -> tuple[int, ...]:
    word_len = len(word)
    syndrome = compute_syndrome(word, parity_check)
    correction_vec = syndrome_table[syndrome]
    correct_word = [word[i] ^ correction_vec[i] for i in range(word_len)]
    k = word_len - len(parity_check)
    return tuple(correct_word[:k])