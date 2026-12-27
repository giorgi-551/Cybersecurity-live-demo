#!/usr/bin/env python3
"""Compare a toy key space with 256-bit search and P-256 security scale."""

from decimal import Decimal, getcontext

getcontext().prec = 60
GUESSES_PER_SECOND = Decimal(10_000_000_000)
SECONDS_PER_YEAR = Decimal(365.25 * 24 * 60 * 60)
UNIVERSE_AGE_YEARS = Decimal("1.4e10")
P256_GENERIC_OPERATIONS = 1 << 128


def years_for_guesses(guesses: int) -> Decimal:
    return Decimal(guesses) / GUESSES_PER_SECOND / SECONDS_PER_YEAR


def main() -> None:
    toy_n = 33
    toy_keyspace = toy_n  # naive search over candidate residues 0..n-1
    bits = 256
    real_keyspace = 1 << bits
    real_years = years_for_guesses(real_keyspace)
    p256_years = years_for_guesses(P256_GENERIC_OPERATIONS)
    toy_years = years_for_guesses(toy_keyspace)

    print("Idealized scale comparison at 10,000,000,000 guesses or operations/second")
    print(f"Toy RSA modulus n={toy_n}: {toy_keyspace} candidate residues")
    print(f"Toy search time (full space): {toy_years:.6E} years")
    print(f"256-bit key space: 2^{bits} = {real_keyspace:,} candidates")
    print(f"256-bit direct key-guess sweep (full space): {real_years:.6E} years")
    print(f"P-256 generic classical attack scale: 2^128 = {P256_GENERIC_OPERATIONS:,} group operations")
    print(f"P-256 scale at the same hypothetical rate: {p256_years:.6E} years")
    print(f"Universe age benchmark: {UNIVERSE_AGE_YEARS:.1E} years")
    print(f"P-256 scale / universe age: {p256_years / UNIVERSE_AGE_YEARS:.6E} times")
    print("Assumptions: hypothetical rate, 365.25 days/year, classical generic attack scale.")
    print("The 2^256 sweep is a raw key-space count; P-256 has about 128-bit security, not 256-bit security.")


if __name__ == "__main__":
    main()
