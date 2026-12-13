# Начало фрагмента ChatGPT: импорты для CLI.
import argparse
import sys
from time import perf_counter

from hw2.errors import InputError
from hw2.formats import parse_probability, read_generator_matrix
from hw2.linear_code import generate_generator_matrix
# Конец фрагмента ChatGPT.

from fractions import Fraction
from pathlib import Path

from hw2.formats import write_code_description
from hw2.linear_code import Matrix, build_parity_check_matrix, build_syndrome_table, minimum_distance, \
    leader_weight_spectrum, decoding_error_probability, hamming_upper_bound, singleton_upper_bound, \
    gilbert_varshamov_lower_bound


def run_build(generator: Matrix, p: Fraction, output: Path) -> None:
    k = len(generator)
    n = len(generator[0])
    r = n - k

    if r > 16:
        raise ValueError(f"r must be less than or equal to 16, got {r}")

    parity_check = build_parity_check_matrix(generator)
    syndrome_table = build_syndrome_table(parity_check)

    d = minimum_distance(parity_check)
    spectrum = leader_weight_spectrum(syndrome_table, n)
    leader_count = sum(spectrum)
    expected_count = 1 << r
    spectrum_ok = leader_count == expected_count

    error_probability = decoding_error_probability(spectrum, p)
    decimal_probability = f"{float(error_probability):.12g}"

    hamming = hamming_upper_bound(n, r)
    singleton = singleton_upper_bound(r)
    gilbert_varshamov = gilbert_varshamov_lower_bound(n, r)

    write_code_description(output, generator, parity_check, syndrome_table)

    print(f"Minimum distance: {d}")
    print(f"Guaranteed errors fix: {(d - 1) // 2}")
    print(f"Spectrum: {spectrum}")
    print(f"Spectrum sum validation: {leader_count} (spectrum) {'==' if spectrum_ok else '!='} {expected_count} (expected)")
    print(f"Decode error probability: {error_probability} (approx. {decimal_probability})")
    print(f"Hamming upper bound: {hamming}")
    print(f"Singleton upper bound: {singleton}")
    print(f"Gilbert-Varshamov lower bound: {gilbert_varshamov}")

# Начало фрагмента ChatGPT: аргументы и запуск режима 1.
def main() -> None:
    parser = argparse.ArgumentParser(prog="hw2")
    parser.add_argument(
        "--variant", action="version", version="3", help="print the variant number and exit"
    )
    commands = parser.add_subparsers(required=True)
    build_parser = commands.add_parser("build", help="build a binary linear code")

    source = build_parser.add_mutually_exclusive_group(required=True)
    source.add_argument(
        "--generator", type=Path, help="read a systematic generator matrix from a text file"
    )
    source.add_argument("--n", type=int, help="length of the randomly generated code")
    build_parser.add_argument("--k", type=int, help="dimension of the randomly generated code")
    build_parser.add_argument("--seed", type=int, help="seed for generating the matrix")
    build_parser.add_argument(
        "--p", required=True, help="channel error probability as a fraction or decimal"
    )
    build_parser.add_argument(
        "--output", type=Path, required=True, help="path for the JSON code description"
    )
    args = parser.parse_args()

    if args.generator is not None:
        if args.k is not None or args.seed is not None:
            build_parser.error("--k and --seed can only be used with --n")
    elif args.k is None or args.seed is None:
        build_parser.error("--n requires both --k and --seed")

    start = perf_counter()
    try:
        p = parse_probability(args.p)
        if args.generator is not None:
            generator = read_generator_matrix(args.generator)
        else:
            generator = generate_generator_matrix(args.n, args.k, args.seed)
        run_build(generator, p, args.output)
    except (InputError, OSError, ValueError) as exc:
        build_parser.error(str(exc))

    print(f"Elapsed time: {perf_counter() - start:.3f} s", file=sys.stderr)
# Конец фрагмента ChatGPT.
