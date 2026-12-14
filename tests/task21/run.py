import argparse
from itertools import product
import json
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from hw2.linear_code import build_syndrome_table


HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]


def check_arbitrary_matrix() -> int:
    rows = (HERE / "inputs/arbitrary.h.txt").read_text(encoding="utf-8").splitlines()
    matrix = [list(map(int, row)) for row in rows]
    minimum_weights: dict[tuple[int, ...], int] = {}
    for word in product((0, 1), repeat=len(matrix[0])):
        syndrome = tuple(sum(a * b for a, b in zip(row, word, strict=True)) % 2 for row in matrix)
        weight = sum(word)
        minimum_weights[syndrome] = min(weight, minimum_weights.get(syndrome, weight))

    table = build_syndrome_table(matrix)
    if table.keys() != minimum_weights.keys() or len(table) != 2 ** len(matrix):
        raise RuntimeError("arbitrary H: incorrect syndrome table size or keys")
    for syndrome, leader in table.items():
        actual = tuple(sum(a * b for a, b in zip(row, leader, strict=True)) % 2 for row in matrix)
        if actual != syndrome or sum(leader) != minimum_weights[syndrome]:
            raise RuntimeError(f"arbitrary H: incorrect leader for {syndrome}")
    return len(table)


def run_case(
    executable: Path,
    workdir: Path,
    case: dict,
    outputs: dict[str, str],
) -> list[str]:
    args = [
        (workdir / "inputs" / argument[1:]).read_text(encoding="utf-8").strip()
        if argument.startswith("@") else argument
        for argument in case["args"]
    ]
    result = subprocess.run(
        [str(executable), *args],
        cwd=workdir,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=case.get("max_seconds", 30) + 10,
    )
    expected_exit = case.get("exit", 0)
    if result.returncode != expected_exit:
        raise RuntimeError(
            f"{case['id']}: expected exit {expected_exit}, got {result.returncode}\n{result.stderr}"
        )
    if expected_exit != 0 and (result.stdout or "Traceback" in result.stderr):
        raise RuntimeError(f"{case['id']}: expected only a diagnostic in stderr")
    for stream in ("stdout", "stderr"):
        for expected in case.get(stream, []):
            if expected not in getattr(result, stream):
                raise RuntimeError(f"{case['id']}: missing {expected!r} in {stream}")
    if "candidate_range" in case:
        first, last = case["candidate_range"]
        actual = [
            int(line.split()[1].rstrip(","))
            for line in result.stdout.splitlines()
            if line.startswith("Candidate ")
        ]
        if actual != list(range(first, last - 1, -1)):
            raise RuntimeError(f"{case['id']}: incorrect sequence of k: {actual}")
    if "max_seconds" in case:
        timing = result.stderr.strip().removeprefix("Elapsed time: ").removesuffix(" s")
        if not result.stderr.startswith("Elapsed time: ") or float(timing) > case["max_seconds"]:
            raise RuntimeError(f"{case['id']}: time limit exceeded or missing timing")
    if "same_stdout_as" in case and result.stdout != outputs[case["same_stdout_as"]]:
        raise RuntimeError(f"{case['id']}: stdout differs from the original run")
    if "same_files" in case:
        left, right = (workdir / name for name in case["same_files"])
        if left.read_bytes() != right.read_bytes():
            raise RuntimeError(f"{case['id']}: {left.name} and {right.name} differ")
    outputs[case["id"]] = result.stdout

    lines = [
        f"### {case['title']}",
        "",
        "```bash",
        shlex.join(["hw2", *args]),
        "```",
        "",
        f"Код возврата `{result.returncode}`.",
        "",
    ]
    for stream in ("stdout", "stderr"):
        content = getattr(result, stream).rstrip()
        if content:
            lines.extend([f"`{stream}`", "", "```text", content, "```", ""])
    if "same_stdout_as" in case:
        lines.extend([f"`stdout` побайтно совпал с запуском `{case['same_stdout_as']}`.", ""])
    if "same_files" in case:
        left, right = case["same_files"]
        lines.extend([f"`{left}` и `{right}` побайтно совпали.", ""])
    return lines


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the task 2.1 CLI fixtures")
    parser.add_argument("--write-results", action="store_true", help="replace hw2/RESULTS.md")
    args = parser.parse_args()
    executable = Path(sys.executable).with_name("hw2")
    if not executable.is_file():
        parser.error("run from hw2 with uv run --locked python tests/task21/run.py")

    cases = json.loads((HERE / "cases.json").read_text(encoding="utf-8"))
    lines = [
        "# RESULTS",
        "",
        "## Задача 2.1. Линейный код и синдромное декодирование",
        "",
        "Ниже выводы тестов из `tests/task21`.",
        "Скрипт копирует входные файлы во временный каталог. Аргументы с `@` в `cases.json` берутся из файлов.",
        "Повторить запуск из каталога `hw2` можно командой `uv run --locked python tests/task21/run.py`.",
        "",
        f"Версия Python — {sys.version.split()[0]}.",
        "",
    ]
    outputs: dict[str, str] = {}
    with TemporaryDirectory(prefix="hw2-task21-") as directory:
        workdir = Path(directory)
        shutil.copytree(HERE / "inputs", workdir / "inputs")
        for case in cases:
            lines.extend(run_case(executable, workdir, case, outputs))

    checked_syndromes = check_arbitrary_matrix()
    lines.extend([
        "### Произвольная проверочная матрица",
        "",
        "Для `inputs/arbitrary.h.txt` лидеры сверены полным перебором 32 двоичных векторов.",
        f"Проверено {checked_syndromes} синдромов. Каждый лидер имеет правильный синдром и минимальный вес.",
    ])
    if args.write_results:
        (PROJECT / "RESULTS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(cases)} CLI cases and {checked_syndromes} syndromes of an arbitrary H passed")


if __name__ == "__main__":
    main()
