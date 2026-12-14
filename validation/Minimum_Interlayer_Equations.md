# The exact minimum is 22 interlayer equations

Kretov Matrix 3.0 · Framework by Valentin Alexandrovich Kretov

**Theorem.** A subset of the 36 interlayer balances has exactly the seven full-shell scalar trit fields if and only if its equality graph connects all 23 vertices. Consequently the minimum is 22 equations. Exactly 222,264,000 labelled subsets attain it. The field assumptions and the seven solutions are given in [Interlayer reduction](Interlayer_Reduction.md). All balances below are exact integer balances lifted from signed trits.

## Build the graph directly from a triple

Use one vertex for each of the 12 middle addresses, one for each of the eight corner addresses, and one hub for each of the three coordinate axes. Every triple has exactly one middle address m. A (1,2,3) triple connects m to its corner. A (1,1,2) triple connects m to the axis of its zero coordinate. Retain the edges for the selected equations, including all 23 vertices even if isolated. These vertices index derived quantities.

## Each original residual is one difference

Write u(i,s) for the value at the inner address with sign s on axis i. Define H(i)=u(i,+)+u(i,-) and hub potential B(i)=-H(i). For a corner k define

    C(k) = field(k) - sum_i u(i,k_i).

For a middle address m whose zero coordinate is i define

    E(m) = B(i) - field(m) - sum_{j != i} u(j,-m_j).

The residual of the (1,1,2) triple at m equals B(i)-E(m). In a (1,2,3) triple the corner k has k_j=-m_j for j different from i, and the inner node has sign -k_i on axis i. Substitution gives residual C(k)-E(m). Thus every retained equation requires its two potentials to agree. A connected selection forces all 36 equations, hence exactly the seven known fields.

## Why disconnected selections fail even for one-trit fields

In a disconnected graph choose a nonempty connected component containing at most one axis hub. Such a component exists because there are only three hubs. Give every vertex of that component potential + and every other vertex potential zero. At each axis choose u(i,+)=-B(i) and u(i,-)=0. Recover the middle and corner values by solving the two definitions above for field(m) and field(k).

These are valid trits. At a corner, the value is its indicator C plus at most one contribution of -1. At a middle address the value is -E plus B(i) plus the negated contributions from the other axes. At most one of those positive contributions occurs because at most one hub was marked. Thus each recovered value lies in {-1,0,+1}. All selected residuals vanish. The full graph is connected, so an original edge crossing the cut has nonzero residual. The recovered field is a counterexample for this selection. This construction establishes necessity without assuming that arbitrary integer potentials always lift to trits.

## Minimum, counting and reproduction

A connected graph on 23 vertices needs at least 22 edges. Every spanning tree attains the bound. More generally, an edge on a cycle can be removed while preserving connectivity; removing a bridge from a connected selection admits an extra trit field by the cut construction. Every inclusion-minimal sufficient selection therefore has exactly 22 equations.

For the labelled graph, the determinant of a reduced Laplacian is 222,264,000. To see why it counts the required sets, take an oriented incidence matrix with one vertex row deleted. Its product with its transpose is the reduced Laplacian. Cauchy–Binet expresses the determinant as the sum of squared 22-column minors. A cycle makes the corresponding columns dependent; a spanning tree gives determinant of absolute value one by successively expanding at a leaf. Each optimal selection therefore contributes exactly one.

Run from the root with assertions enabled:

    python -m validation.verify_interlayer_minimum

The [verifier](verify_interlayer_minimum.py) builds the graph from the original triples, constructs a spanning tree, checks its trit fields against the full equations and checks the cut witness for each of its 22 single-edge deletions. The tree count uses balanced-ternary fraction-free elimination. Decimal conversion is confined to the output check. The count distinguishes address-labelled selections; no quotient by spatial symmetry is taken.
