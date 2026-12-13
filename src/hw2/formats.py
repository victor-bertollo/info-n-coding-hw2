import json
from fractions import Fraction
from pathlib import Path

from hw2.errors import InputError

from hw2.linear_code import Matrix, SyndromeTable

# Начало фрагмента ChatGPT: импорты для проверки описания кода.
from hw2.linear_code import build_parity_check_matrix, compute_syndrome
# Конец фрагмента ChatGPT.


# Начало фрагмента ChatGPT: общий разбор битовых векторов и порождающей матрицы.
def _parse_binary_vector(
    text: object, *, length: int, label: str
) -> list[int]:
    if not isinstance(text, str):
        raise InputError(f"{label} must be a string")
    if len(text) != length:
        raise InputError(f"{label} must have length {length}, got {len(text)}")
    if any(bit not in "01" for bit in text):
        raise InputError(f"{label} must contain only 0 and 1")
    return [int(bit) for bit in text]


def _parse_generator_rows(rows: object) -> Matrix:
    if not isinstance(rows, list) or not rows:
        raise InputError("generator must be a non-empty list of rows")
    if not isinstance(rows[0], str):
        raise InputError("generator row 1 must be a string")

    k = len(rows)
    n = len(rows[0])
    if not (1 <= k < n):
        raise InputError(f"expected 1 <= k < n, got k={k}, n={n}")

    generator = [
        _parse_binary_vector(row, length=n, label=f"generator row {i}")
        for i, row in enumerate(rows, start=1)
    ]
    for i, row in enumerate(generator):
        for j in range(k):
            if row[j] != int(i == j):
                raise InputError("generator must have I_k in its first k columns")

    return generator


def read_generator_matrix(path: Path) -> Matrix:
    rows = path.read_text(encoding="utf-8").splitlines()
    try:
        return _parse_generator_rows(rows)
    except InputError as exc:
        raise ValueError(str(exc)) from exc
# Конец фрагмента ChatGPT.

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
    data = dict()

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

# Начало фрагмента ChatGPT: чтение и проверка JSON-описания кода.
def read_code_description(path: Path) -> tuple[Matrix, Matrix, SyndromeTable]:
    try:
        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise InputError(f"invalid code description JSON: {exc}") from exc

    required_fields = {"generator", "parity_check", "syndrome_table"}
    if not isinstance(data, dict) or not required_fields.issubset(data):
        raise InputError("expected generator, parity_check and syndrome_table")

    generator = _parse_generator_rows(data["generator"])
    n = len(generator[0])
    r = n - len(generator)
    if r > 16:
        raise InputError(f"r must be at most 16, got {r}")

    raw_parity_check = data["parity_check"]
    if not isinstance(raw_parity_check, list) or len(raw_parity_check) != r:
        raise InputError(f"parity_check must have {r} rows")
    parity_check = [
        _parse_binary_vector(row, length=n, label=f"parity_check row {i}")
        for i, row in enumerate(raw_parity_check, start=1)
    ]
    if parity_check != build_parity_check_matrix(generator):
        raise InputError("parity_check does not match generator")

    raw_table = data["syndrome_table"]
    expected_count = 1 << r
    if not isinstance(raw_table, dict) or len(raw_table) != expected_count:
        raise InputError(f"syndrome_table must have {expected_count} entries")

    syndrome_table: SyndromeTable = {}
    for key, value in raw_table.items():
        syndrome = tuple(_parse_binary_vector(key, length=r, label=f"syndrome {key!r}"))
        leader = _parse_binary_vector(value, length=n, label=f"leader for {key!r}")
        if compute_syndrome(leader, parity_check) != syndrome:
            raise InputError(f"leader for {key!r} has the wrong syndrome")
        syndrome_table[syndrome] = leader

    return generator, parity_check, syndrome_table
# Конец фрагмента ChatGPT.
