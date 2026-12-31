# Kretov Matrix 3.0 • Valentin Kretov’s Theory of Everything

**Research audit · 31.12.2026** · Valentin Alexandrovich Kretov · [Русский](https://valentin-kretov.github.io/Kretov-Matrix-3.0/audit-ru.html) · [Part II · Dynamics and predictions](https://valentin-kretov.github.io/Kretov-Self-Closing-Simplex-Lattice/audit-en.html)

## What survives at the center when the sum is zero?

Valentin Alexandrovich Kretov describes the universe as a whole that includes its observer. In his interpretation, Fullness 0∞, the all-encompassing field, self-awareness and the center express one principle. In the balanced ternary alphabet (−, 0, +), the two poles remain distinguishable relative to a shared center. This suggests a precise experiment. Can the center identify which pair was excited if its two signals add to zero from the outset?

**For a single oriented pair the answer is yes.** The first three time derivatives at the central site vanish. The fourth identifies the pair and its orientation. When multiple pairs are excited together, a complete count tells us how many different states a single reading can conceal.

## 01 · One theory at two scales

**Kretov Self-Closing Simplex Lattice (K-SCSL)** is the scientific name of this discrete model of the universe. Kretov Matrix 3.0 defines its local core. K-SCSL places that core in a simplex tower D = 3…26 and specifies interlevel coupling and φ⁶ field dynamics. In the author’s interpretation, quantum theory describes states and transitions, while general relativity describes the geometry of connections. The aperture of perception determines what an observer inside the system can read.

The calculations give the observer a specific data set. This can be the central site, its six nearest neighbors called ports, or the whole shell. Changing the observer while keeping the evolution fixed separates information lost in the reading from changes in the state.

## 02 · From four directions to three coordinates

The projector P = I₄ − 11ᵀ/4, with 1 the all-ones column, removes the common displacement. Since P²=P and tr P=3, its rank is three. The four projected basis vectors have squared length 3/4 and pairwise inner product −1/4. They form a regular tetrahedron with angle cosine −1/3. Choose corners (±1,±1,±1) with product +1. Inversion supplies the second tetrahedron. Midpoints of all pairs of the eight cube corners, allowing repetitions, give exactly 27 addresses.

A second route uses the axis of Fullness. The discrete map sends 30 initial elements to 15 sites. Closure to 72 quadruples covers all 27 sites. A separate four-dimensional register check gives 256 words and 175 images before the final ternary reading. [Axis construction](https://github.com/Valentin-Kretov/Kretov-Self-Closing-Simplex-Lattice/blob/main/research/AXIS.md) · [72 states](https://github.com/Valentin-Kretov/Kretov-Self-Closing-Simplex-Lattice/blob/main/research/axis.csv).

## 03 · Reconstruction from the shell alone

Each coordinate of a balanced triple admits seven patterns, three zeros or six permutations of (−, 0, +). Remove the all-zero triple, divide by the six row permutations and subtract the pairs through the center. The peripheral count is T(d) = (7ᵈ − 3·3ᵈ + 2)/6. Sums are taken over the integers.

| d | Sites | Triples | Rank | Readings | Extendible |
| --- | --- | --- | --- | --- | --- |
| 1 | 2 | 0 | 0 | 9 | 3 |
| 2 | 8 | 4 | 4 | 35 | 5 |
| 3 | 26 | 44 | 23 | 7 | 7 |
| 4 | 80 | 360 | 76 | 9 | 9 |

At d=3 the incidence matrix B has rank 23. The address matrix X satisfies BX=0 and XᵀX=18I₃. Every real reading satisfying all 44 balances is therefore Xa. On the axes the coefficients a must be trits, and at the corners the sum of their absolute values cannot exceed one. Zero and the six signed coordinates remain. All seven extend through the center. This is the first dimension in the sequence with this property.

[Proof and planar counterexample](https://github.com/Valentin-Kretov/Kretov-Matrix-3.0/blob/main/research/closure/RESULTS.md) · [Rank checks](https://github.com/Valentin-Kretov/Kretov-Matrix-3.0/blob/main/research/closure/verify_shell.py).

## 04 · Which oscillations reach the center?

The open graph Γ₂₇ is the Cartesian product of three paths with three vertices each. One path has spectrum {0,1,3}. The coefficients of (1+z+z³)³ give multiplicities. At the center the corresponding polynomial of spectral weights is (1/3+2z³/3)³.

| λ | Multiplicity | Center weight |
| --- | --- | --- |
| 0 | 1 | 1/27 |
| 1 | 3 | 0 |
| 2 | 3 | 0 |
| 3 | 4 | 2/9 |
| 4 | 6 | 0 |
| 5 | 3 | 0 |
| 6 | 3 | 4/9 |
| 7 | 3 | 0 |
| 9 | 1 | 8/27 |

The 13 odd contrasts occupy levels 1, 3, 4, 7 with multiplicities 3, 1, 6, 3. Within this sector the projector −(L−3I)(L−4I)(L−7I)/36 maps the difference between opposite corners ±a to a·x/9. The four tetrahedral projections sum to zero and have rank three. The spectrum recovers the geometry of Section 02 independently. [All 243 local weights](https://github.com/Valentin-Kretov/Kretov-Self-Closing-Simplex-Lattice/blob/main/research/verify_weights.py).

## 05 · How opposite poles retain their distinction

Let c select the center, F=X/√18, w=(1,3,9)ᵀ/√91 and U=gcwᵀ+bF. The projection T from four coordinates to three satisfies TTᵀ=I₃. Set G=UT. Start with an odd field, both velocities and q zero. Select the representative of each pair with j=x₁+3x₂+9x₃>0. Balanced ternary gives each integer from 1 to 13 exactly once.

> **ψ⁽⁴⁾_C(0) = (2gb/√1638) Σⱼ j tⱼ**

The Laplacian preserves odd parity, leaving the return through GGᵀ at the center. At the other pole both address and amplitude tⱼ change sign. Their product keeps its sign. For (1,−1,1) the result is proportional to seven. Enumerating all 3¹³ preparations gives the following census.

| Signal | States |
| --- | --- |
| Nonzero fourth derivative | 1 567 810 |
| Zero projection, nonzero vector Σ tⱼxⱼ | 20 630 |
| Zero vector, including the empty state | 5 883 |

In a separate discrete evolution the two graphs give 54 equilibrium rows in total and 351 two-step cycles per graph. In the compact excitation experiment, 21 admissible words give 210 unordered pairs. Of 420 starting phases, ports distinguish 240 at step three and the center distinguishes 160 at step four. For 7,020 four-step orbits in the periodic medium, 93,312 of 168,480 directed probes pass in two steps.

[Signal return](https://github.com/Valentin-Kretov/Kretov-Matrix-3.0/blob/main/research/closure/PAIR_SIGNAL.md) · [Cycles](https://github.com/Valentin-Kretov/Kretov-Matrix-3.0/blob/main/research/closure/verify_cycles.py) · [States](https://github.com/Valentin-Kretov/Kretov-Self-Closing-Simplex-Lattice/blob/main/research/states.csv).

## 06 · How energy selects directions

The 13 pairs fall into three classes. On unit directions, per-pole weights 40∶32∶27 for axes, face diagonals and corners reproduce spherical moments through degree six. The normalization is 6·40+12·32+8·27=840. For example, the fourth x moment is (80+64+24)/840=1/5 and the sixth is (80+32+8)/840=1/7. These weights integrate over directions. The energy uses the original addresses.

For real ψ=Xa at rest with q=0 set S=a·a, pᵢ=aᵢ²/S, u=p₁p₂+p₂p₃+p₃p₁ and v=p₁p₂p₃. Summing the φ⁶ potential over the sites gives the orientation-dependent energy

> **Eₐₙᵍ = S²[(126S−72)u + 234Sv]/2.**

The inequalities v≥0, u≥9v and 4u≤1+9v enclose the domain in a triangle. All three vertices are attainable and the energy is linear in u and v. Comparing vertices gives exact thresholds without assigning energies to classes by hand.

| S | Minimum | Pairs |
| --- | --- | --- |
| 0 < S < 36/115 | Corners | 4 |
| 36/115 < S < 4/7 | Face diagonals | 6 |
| S > 4/7 | Axes | 3 |

At the first threshold two classes of minima coexist. At the second, every direction in any coordinate plane minimizes the energy. For a=α(3,−1,0) the fourth derivative vanishes because w·a=0. The sixth is proportional to α³(70α²−4). At 10α²=4/7 the first nonzero reading moves to order eight. For the open cell it equals −(gbα/√1638)·56913408/300125. Energy and timing at the center locate the same threshold.

## Proofs, data and reproduction

Project audit dated 31 December 2026. Model author — Valentin Alexandrovich Kretov. Formulas, numerical experiments and predictions include their test conditions. Use Python 3.11+, NumPy 2, SciPy and SymPy. Run commands from the corresponding repository root.

```sh
python -B verify_all.py
python -B research/closure/verify_shell.py
python -B research/closure/verify_pair_signal.py
python -B research/closure/verify_cycles.py
python -B audit/verify.py
python -B audit/check.py
```

- [KSCSL_isotropy.zip](https://github.com/Valentin-Kretov/Kretov-Matrix-3.0/raw/main/audit/KSCSL_isotropy.zip) · Spherical moments and operator kernel
- [KSCSL_shell_energy.zip](https://github.com/Valentin-Kretov/Kretov-Matrix-3.0/raw/main/audit/KSCSL_shell_energy.zip) · Exact thresholds and center derivatives

[SHA-256](https://github.com/Valentin-Kretov/Kretov-Matrix-3.0/blob/main/audit/SHA256SUMS) · [GitHub](https://github.com/Valentin-Kretov/Kretov-Matrix-3.0/tree/main/audit) · [ORCID](https://orcid.org/0009-0008-8133-6169)

Original research archives · [Matrix 3.0](https://doi.org/10.5281/zenodo.24959836) · [K-SCSL](https://doi.org/10.5281/zenodo.25661656)

[Part II · Dynamics and predictions](https://valentin-kretov.github.io/Kretov-Self-Closing-Simplex-Lattice/audit-en.html)
