"""Exact one-sided upper binomial bound when the observed failure count is zero."""
import math


def upper_zero(n, alpha=0.05):
    if type(n) is not int or n <= 0:
        raise ValueError("n must be a positive integer")
    if type(alpha) not in (float, int) or not math.isfinite(alpha) or not 0 < alpha < 1:
        raise ValueError("alpha must be between zero and one")
    # Stable evaluation of 1-alpha**(1/n).
    return -math.expm1(math.log(alpha) / n)


cases = [(10, 0.2588655508930523), (30, 0.09503385285530419),
         (100, 0.029513049607039932), (1000, 0.0029912495450953314)]
checks = 0
for n, expected in cases:
    p = upper_zero(n)
    assert math.isclose(p, expected, abs_tol=1e-14)
    assert math.isclose(math.exp(n * math.log1p(-p)), 0.05, abs_tol=1e-14)
    print(f"n={n:4d} zero observed errors upper95={p:.6f} ({100*p:.3f}%)")
    checks += 2
assert upper_zero(1) == 0.95
checks += 1
assert all(upper_zero(a) > upper_zero(b) for a, b in zip(
    [10, 30, 100], [30, 100, 1000]))
checks += 1
for n, alpha in ((0, .05), (True, .05), (10, 0), (10, 1), (10, float("nan"))):
    try:
        upper_zero(n, alpha)
    except ValueError:
        checks += 1
    else:
        raise AssertionError(f"not rejected: {n}, {alpha}")
print(f"PASS {checks} deterministic arithmetic and input checks")
