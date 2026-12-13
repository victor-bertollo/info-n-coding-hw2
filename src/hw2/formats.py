import json
from fractions import Fraction
from pathlib import Path

from hw2.errors import InputError

from hw2.linear_code import Matrix, SyndromeTable


def read_generator_matrix(path: Path) -> Matrix:
    n = -1
    matrix: Matrix = []
    data = path.read_text(encoding="utf-8").splitlines()
    k = len(data)

    if k == 0:
        raise ValueError(f"matrix cannot be empty")

    for i, line in enumerate(data):
        if n != -1 and len(line) != n:
            raise ValueError(f"all rows should be the same length (row {i})")

        if n == -1:
            n = len(line)

            if n == 0:
                raise ValueError(f"matrix rows cannot be empty")

        matrix.append([])

        for bit in line:
            if bit not in "01":
                raise ValueError(f"invalid bit {bit!r} in row {i + 1}")

            matrix[i].append(int(bit))

    if not (1 <= k < n):
        raise ValueError(f"n and k should be 1 <= k < n, got {n!r}, {k!r}")

    for i in range(k):
        for j in range(k):
            if i == j and matrix[i][j] != 1:
                raise ValueError(f"matrix[{i}][{j}] should be 1, got {matrix[i][j]}")
            elif i != j and matrix[i][j] != 0:
                raise ValueError(f"matrix[{i}][{j}] should be 0, got {matrix[i][j]}")

    return matrix

def parse_probability(text: str) -> Fraction:
    try:
        f = Fraction(text)
    except (ValueError, ZeroDivisionError) as exc:
        raise InputError(f"failed to parse {text} as fraction") from exc

    if not (0 < f < Fraction(1, 2)):
        raise InputError(f"expected 0 < p < 1/2, got {f}")

    return f

def write_code_description(
    path: Path,
    generator: Matrix,
    parity_check: Matrix,
    syndrome_table: SyndromeTable,
) -> None:
    data = {}

    data["generator"] = []

    for generator_row in generator:
        data["generator"].append("".join(str(val) for val in generator_row))

    data["parity_check"] = []

    for parity_check_row in parity_check:
        data["parity_check"].append("".join(str(val) for val in parity_check_row))

    data["syndrome_table"] = {}

    for syndrome, vec in syndrome_table.items():
        syndrome_str = "".join(str(val) for val in syndrome)
        vec_str = "".join(str(val) for val in vec)
        data["syndrome_table"][syndrome_str] = vec_str

    with path.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)
