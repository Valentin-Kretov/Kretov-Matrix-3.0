"""Kretov Matrix 3.0, analytical audit v3.2 (Valentin Alexandrovich Kretov).

Run from the repository root with Python 3.9+ and assertions enabled.
This verifies exact consequences of specified averages, a clock model, and
an equal-weight phase functional. The clock calibration, phase functional,
particle assignment and a composable gate are separate model assumptions.
No graph trajectories, phase fits or searches are run.
"""
from geometry.cell import Cell, count
from ternary.engine import Rational


def trits(n):
    """Input boundary: convert a nonnegative printed integer to balanced trits."""
    if n < 0:
        raise ValueError("Expected a nonnegative input")
    digits = []
    while n:
        n, remainder = divmod(n, 3)
        digits.append(("0", "+", "-")[remainder])
        if remainder == 2:
            n += 1
    return "".join(reversed(digits)) or "0"


def q(n, d=1):
    return Rational(trits(n), trits(d))


ZERO, ONE, TWO = q(0), q(1), q(2)


def directional_average():
    # Multiplicity, squared translation length, asymptotic travel time.
    directions = ((6, 1, 6), (12, 2, 8), (8, 3, 12))
    inverse_speed_sq = speed_sq = ZERO
    for multiplicity, length_sq, time in directions:
        weight = q(multiplicity, 26)
        time_sq = q(time) * q(time)
        inverse_speed_sq += weight * time_sq / q(length_sq)
        speed_sq += weight * q(length_sq) / time_sq
    assert ONE / inverse_speed_sq == q(13, 492)
    assert speed_sq == q(17, 624) and speed_sq != ONE / inverse_speed_sq


def clock_ratio(delay0, slope, density):
    """Conditional on T=2*tau+4, tau=tau0+slope*density and ideal clock calibration."""
    base_period = TWO * delay0 + q(4)
    period = TWO * (delay0 + slope * density) + q(4)
    kappa = TWO * slope / base_period
    return base_period / period, kappa * density


def clock_checks():
    # Values already documented for one witness; no automaton is executed.
    for delay, recorded in ((5, 14), (7, 18), (9, 22)):
        assert TWO * q(delay) + q(4) == q(recorded)
    for delay, recorded in ((6, 2), (8, 2)):
        assert TWO * q(delay) + q(4) != q(recorded)
    # After clearing 1+x, the exact identity for the first-order remainder
    # is 1 = (1-x)(1+x) + x^2. The note gives the all-density derivation.
    for density in (ZERO, q(1, 27), q(2, 9), ONE):
        rate, x = clock_ratio(q(5), q(3, 2), density)
        assert rate == ONE / (ONE + x)
        assert rate - (ONE - x) == x * x / (ONE + x)
        g00 = -(rate * rate)
        assert g00 * (ONE + x) * (ONE + x) == -ONE


def phase_checks():
    cell = Cell()
    ports = Rational(count(cell.layers["intersections"]))
    private = Rational(count(cell.layers["edges"] + cell.layers["vertices"]))
    centers = Rational(count(cell.layers["center"]))
    sites = Rational(count(cell.nodes))
    assert (ports, private, centers) == (q(6), q(20), ONE)
    assert sites == private + centers + ports
    mean = ports / sites
    assert mean == q(2, 9)
    # Coefficients in ascending powers of theta. Compare the entire squares
    # J = ports*(theta-1)^2 + (sites-ports)*theta^2
    #   = sites*(theta-mean)^2 + minimum, not a grid of sample angles.
    minimum = ports * (sites - ports) / sites
    assert minimum == q(14, 3)
    original = (ports, -(TWO * ports), sites)
    completed = (sites * mean * mean + minimum, -(TWO * sites * mean), sites)
    assert original == completed and sites == q(27)
    assert ports / (sites - centers) == q(3, 13)  # omit the center
    assert TWO * ports / (TWO * ports + private + centers) == q(4, 11)  # double port weights


def particle_formulas():
    assert q(9) + TWO * q(3) * q(3) == q(27)  # dimension sum over complex irreps
    # Write r_j = A*(1+u_j) with nonnegative r_j, A>0. The normalized
    # Koide parametrization supplies sum u_j=0 and sum u_j^2=3.
    sum_u, sum_sq_u = ZERO, q(3)
    sum_r_over_a = q(3) + sum_u
    sum_sq_r_over_a_sq = q(3) + TWO * sum_u + sum_sq_u
    assert sum_sq_r_over_a_sq / (sum_r_over_a * sum_r_over_a) == q(2, 3)
    shell, cell = q(26), q(27)
    candidate = q(137) + shell / (cell * cell) + q(6) / (cell * cell * cell)
    assert candidate == q(899093, 6561)
    # CODATA 2022 central value and quoted standard uncertainty, exact as printed.
    codata = q(137035999177, 1000000000)
    uncertainty = q(21, 1000000000)
    assert (codata - candidate - uncertainty).n.startswith("+")


def delay_obstruction():
    # On a fixed time slot, shifting a stream just selects an earlier slot.
    # Such routing/copying plus affine bit operations has zero mixed second
    # difference modulo two. For the Toffoli target with target input zero,
    # check the same mixed difference as an exact integer first.
    def target_with_zero_target(a, b):
        return a * b
    mixed = (target_with_zero_target(ONE, ONE) - target_with_zero_target(ONE, ZERO)
             - target_with_zero_target(ZERO, ONE) + target_with_zero_target(ZERO, ZERO))
    assert mixed == ONE  # odd, so it remains one modulo two


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions for this verifier")
    directional_average()
    clock_checks()
    phase_checks()
    particle_formulas()
    delay_obstruction()
    print("v3.2 analytical checks passed: directional averages, conditional clock rate,")
    print("phase functional, particle formulas and the delay-only obstruction.")
