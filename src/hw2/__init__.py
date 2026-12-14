# Начало фрагмента ChatGPT: импорты для CLI.
import argparse
import sys
from random import Random
from time import perf_counter

from hw2.channel import sample_error_vector, bsc_capacity
from hw2.errors import InputError
from hw2.formats import parse_probability, read_generator_matrix, parse_binary_vector, read_code_description
from hw2.linear_code import generate_generator_matrix, encode, evaluate_rate_candidates, prange_bound
# Конец фрагмента ChatGPT.

from fractions import Fraction
from pathlib import Path

from hw2.formats import write_code_description
from hw2.linear_code import Matrix, build_parity_check_matrix, build_syndrome_table, minimum_distance, \
    leader_weight_spectrum, decoding_error_probability, hamming_upper_bound, singleton_upper_bound, \
    gilbert_varshamov_lower_bound, decode


# mode 1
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

# mode 2
def run_transmit(
    code_path: Path,
    message: str,
    *,
    error: str | None = None,
    p: Fraction | None = None,
    seed: int | None = None,
) -> None:
    generator, _, _ = read_code_description(code_path)
    k = len(generator)
    n = len(generator[0])
    word = parse_binary_vector(message, length=k, label="message")

    if error is not None:
        error_vec = parse_binary_vector(error, length=n, label="error")
    elif p is not None and seed is not None:
        rng = Random(seed)
        error_vec = sample_error_vector(n, p, rng)
    else:
        error_vec = [0] * n

    code = encode(word, generator)
    received = [code[i] ^ error_vec[i] for i in range(n)]

    print(f"Code: {code}")
    print(f"Error: {error_vec}")
    print(f"Received word: {received}")

# mode 3
def run_decode(code_path: Path, received: str) -> None:
    generator, parity_check, syndrome_table = read_code_description(code_path)
    word = parse_binary_vector(received, length=len(generator[0]), label="received")
    decode_result = decode(word, parity_check, syndrome_table)

    print(f"Syndrome: {decode_result.syndrome}")
    print(f"Error: {decode_result.error}")
    print(f"Corrected word: {decode_result.corrected_word}")
    print(f"Message: {decode_result.message}")

# mode 4
def run_rate_search(n: int, p: Fraction, eps: Fraction, seed: int) -> None:
    candidates = evaluate_rate_candidates(n, p, seed)
    best_k = 0
    best_prob = 0
    capacity = bsc_capacity(p)

    for k, error in candidates:
        if error <= eps and k > best_k:
            best_k = k
            best_prob = error

        decimal_probability = f"{float(error):.12g}"
        print(f"Candidate {k}, decode error probability: {error} (approx. {decimal_probability})")

    if best_k == 0:
        print(f"No generated code satisfies P_error <= {eps}")
        return

    rate = best_k / n
    relation = "<=" if rate <= capacity else ">"

    print(f"Selected k: {best_k}")
    print(f"Decoding error probability: {best_prob}")
    print(f"Rate: {best_k}/{n} = {rate:.6g}")
    print(f"Rate vs. channel capacity: {rate:.6g} {relation} {capacity:.6g}")

def run_simulation(code_path: Path, p: Fraction, seed: int, trials: int) -> None:
    if trials < 1:
        raise InputError("expected at least one trial")

    generator, parity_check, syndrome_table = read_code_description(code_path)
    k = len(generator)
    n = len(generator[0])
    rng = Random(seed)
    failures = 0

    for _ in range(trials):
        message = [rng.randrange(2) for _ in range(k)]
        code = encode(message, generator)
        error_vec = sample_error_vector(n, p, rng)
        received = [code[i] ^ error_vec[i] for i in range(n)]
        decode_result = decode(received, parity_check, syndrome_table)

        if decode_result.message != tuple(message):
            failures += 1

    observed = Fraction(failures, trials)
    spectrum = leader_weight_spectrum(syndrome_table, n)
    exact = decoding_error_probability(spectrum, p)
    deviation = abs(observed - exact)

    print(f"Trials: {trials}, seed: {seed}")
    print(f"Decoding errors: {failures}")
    print(f"Observed error rate: {observed} (approx. {float(observed):.12g})")
    print(f"Exact error probability: {exact} (approx. {float(exact):.12g})")
    print(f"Absolute deviation: {deviation} (approx. {float(deviation):.12g})")


# Начало фрагмента ChatGPT: параметры варианта, аргументы и запуск режимов.
STUDENT_NUMBER = 3


def print_variant(s: int) -> None:
    r = 10 + s % 7
    n = 2 * r + 1 + s % 5
    k = n - r
    m = 5 + s % 4
    length = (1 << m) - 1
    probabilities = (Fraction(1, 100), Fraction(1, 50), Fraction(1, 30), Fraction(1, 20))
    p = probabilities[3 - s % 4]
    t = 2 + s % 3
    eps = Fraction(1, 10 ** t)

    print(f"variant: s = {s}")
    print(f"n = {n}, k = {k}, r = {r}, p = {p}, eps = {eps}")
    print(f"m = {m}, N = {length}, t = {t}, delta = {2 * t + 1}")


def main() -> None:
    parser = argparse.ArgumentParser(prog="hw2")
    standalone = parser.add_mutually_exclusive_group()
    standalone.add_argument(
        "--variant", nargs="?", const=STUDENT_NUMBER, type=int, metavar="S",
        help=f"print variant parameters (default S = {STUDENT_NUMBER}) and exit",
    )
    standalone.add_argument(
        "--simulate", type=int, metavar="T", help="simulate T message transmissions"
    )
    standalone.add_argument(
        "--prange-bound", type=int, nargs=3, metavar=("N", "R", "W"),
        help="calculate the Prange iteration lower bound and table size",
    )

    simulation = parser.add_argument_group("simulation options")
    simulation.add_argument(
        "--code", dest="simulation_code", type=Path, help="JSON code description for --simulate"
    )
    simulation.add_argument(
        "--p", dest="simulation_p", help="channel error probability for --simulate"
    )
    simulation.add_argument(
        "--seed", dest="simulation_seed", type=int, help="random seed for --simulate"
    )

    commands = parser.add_subparsers(dest="command")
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

    transmit_parser = commands.add_parser("transmit", help="encode and transmit a message")
    transmit_parser.add_argument(
        "--code", type=Path, required=True, help="path to the JSON code description"
    )
    transmit_parser.add_argument(
        "--message", required=True, help="message as a bit string"
    )
    error_source = transmit_parser.add_mutually_exclusive_group(required=True)
    error_source.add_argument("--error", help="explicit error vector as a bit string")
    error_source.add_argument("--p", help="channel error probability as a fraction or decimal")
    error_source.add_argument("--no-error", action="store_true", help="transmit without errors")
    transmit_parser.add_argument("--seed", type=int, help="required with --p")

    decode_parser = commands.add_parser("decode", help="decode a received word")
    decode_parser.add_argument(
        "--code", type=Path, required=True, help="path to the JSON code description"
    )
    decode_parser.add_argument(
        "--received", required=True, help="received word as a bit string"
    )

    rate_parser = commands.add_parser("rate-search", help="find a code meeting an error threshold")
    rate_parser.add_argument("--n", type=int, required=True, help="codeword length")
    rate_parser.add_argument(
        "--p", required=True, help="channel error probability as a fraction or decimal"
    )
    rate_parser.add_argument(
        "--eps", required=True, help="maximum decoding error probability as a fraction or decimal"
    )
    rate_parser.add_argument("--seed", type=int, required=True, help="seed reused for each candidate")

    args = parser.parse_args()
    simulation_inputs = (args.simulation_code, args.simulation_p, args.simulation_seed)
    standalone_selected = any(
        value is not None for value in (args.variant, args.simulate, args.prange_bound)
    )
    if args.command is not None and standalone_selected:
        parser.error("--variant, --simulate and --prange-bound cannot be combined with a command")
    if args.simulate is None and any(value is not None for value in simulation_inputs):
        parser.error("--code, --p and --seed at top level require --simulate")
    if args.command is None and not standalone_selected:
        parser.error("choose a command, --variant [S], --simulate T or --prange-bound N R W")
    if args.variant is not None:
        print_variant(args.variant)
        return

    command_parser = {
        None: parser,
        "build": build_parser,
        "transmit": transmit_parser,
        "decode": decode_parser,
        "rate-search": rate_parser,
    }[args.command]

    start = perf_counter()
    try:
        if args.simulate is not None:
            if any(value is None for value in simulation_inputs):
                parser.error("--simulate requires --code, --p and --seed")
            p = parse_probability(args.simulation_p)
            run_simulation(args.simulation_code, p, args.simulation_seed, args.simulate)
        elif args.prange_bound is not None:
            row_count, bound, leader_bits, work_indicator = prange_bound(*args.prange_bound)
            print(f"Syndrome table rows: {row_count}")
            print(f"Prange iteration lower bound A: {bound.numerator}/{bound.denominator}")
            print(f"Leader storage: {leader_bits} bits")
            print(f"Conditional work indicator A * r^2 * n: {work_indicator}")
        elif args.command == "decode":
            run_decode(args.code, args.received)
        elif args.command == "transmit":
            if args.p is not None and args.seed is None:
                transmit_parser.error("--p requires --seed")
            if args.p is None and args.seed is not None:
                transmit_parser.error("--seed can only be used with --p")

            p = parse_probability(args.p) if args.p is not None else None
            run_transmit(args.code, args.message, error=args.error, p=p, seed=args.seed)
        elif args.command == "rate-search":
            if args.n < 2:
                raise InputError(f"expected n >= 2, got {args.n}")
            p = parse_probability(args.p)
            try:
                eps = Fraction(args.eps)
            except (ValueError, ZeroDivisionError) as exc:
                raise InputError(f"invalid --eps: {args.eps!r}") from exc
            if not (0 < eps < 1):
                raise InputError(f"expected 0 < eps < 1, got {eps}")
            run_rate_search(args.n, p, eps, args.seed)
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
