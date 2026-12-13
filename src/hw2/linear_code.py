type Matrix = list[list[int]]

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