# Начало фрагмента ChatGPT: импорты для CLI.
import argparse
import sys
from time import perf_counter

from hw2.errors import InputError
from hw2.formats import parse_probability, read_generator_matrix, parse_binary_vector, read_code_description
from hw2.linear_code import generate_generator_matrix
# Конец фрагмента ChatGPT.

from fractions import Fraction
from pathlib import Path

from hw2.formats import write_code_description
from hw2.linear_code import Matrix, build_parity_check_matrix, build_syndrome_table, minimum_distance, \
    leader_weight_spectrum, decoding_error_probability, hamming_upper_bound, singleton_upper_bound, \
    gilbert_varshamov_lower_bound, decode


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

def run_decode(code_path: Path, received: str) -> None:
    generator, parity_check, syndrome_table = read_code_description(code_path)
    word = parse_binary_vector(received, length=len(generator[0]), label="received")
    decode_result = decode(word, parity_check, syndrome_table)

    print(f"Syndrome: {decode_result.syndrome}")
    print(f"Error: {decode_result.error}")
    print(f"Corrected word: {decode_result.corrected_word}")
    print(f"Message: {decode_result.message}")

# Начало фрагмента ChatGPT: аргументы и запуск режимов 1 и 3.
def main() -> None:
    parser = argparse.ArgumentParser(prog="hw2")
    parser.add_argument(
        "--variant", action="version", version="3", help="print the variant number and exit"
    )
    commands = parser.add_subparsers(dest="command", required=True)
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

    decode_parser = commands.add_parser("decode", help="decode a received word")
    decode_parser.add_argument(
        "--code", type=Path, required=True, help="path to the JSON code description"
    )
    decode_parser.add_argument(
        "--received", required=True, help="received word as a bit string"
    )

    args = parser.parse_args()
    command_parser = decode_parser if args.command == "decode" else build_parser

    start = perf_counter()
    try:
        if args.command == "decode":
            run_decode(args.code, args.received)
        else:
            if args.generator is not None:
                if args.k is not None or args.seed is not None:
                    build_parser.error("--k and --seed can only be used with --n")
            elif args.k is None or args.seed is None:
                build_parser.error("--n requires both --k and --seed")

            p = parse_probability(args.p)
            if args.generator is not None:
                generator = read_generator_matrix(args.generator)
            else:
                generator = generate_generator_matrix(args.n, args.k, args.seed)
            run_build(generator, p, args.output)
    except (InputError, OSError, ValueError) as exc:
        command_parser.error(str(exc))

    print(f"Elapsed time: {perf_counter() - start:.3f} s", file=sys.stderr)
# Конец фрагмента ChatGPT.
