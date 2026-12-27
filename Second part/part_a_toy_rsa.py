#!/usr/bin/env python3
"""Live demonstration: factor a deliberately tiny RSA modulus."""

from math import gcd


def factor_by_trial_division(n: int) -> tuple[int, int]:
    if n < 4:
        raise ValueError("n must be a composite integer")
    divisor = 2
    while divisor * divisor <= n:
        if n % divisor == 0:
            return divisor, n // divisor
        divisor += 1
    raise ValueError(f"{n} is prime")


def main() -> None:
    n, e = 33, 3
    p, q = factor_by_trial_division(n)
    phi = (p - 1) * (q - 1)
    if gcd(e, phi) != 1:
        raise ValueError("e has no modular inverse modulo phi(n)")
    d = pow(e, -1, phi)

    print(f"Public key:  (n={n}, e={e})")
    print(f"Trial division found factors: p={p}, q={q}")
    print(f"Euler totient: phi(n)={phi}")
    print(f"Derived private exponent: d={d}")
    print(f"Check: (e*d) mod phi(n) = {(e * d) % phi}")


if __name__ == "__main__":
    main()
