# Active centers, triplet spectra and delayed wave logic

**31.12.2026 · [Последний научный аудит](https://valentin-kretov.github.io/Kretov-Matrix-3.0/audit-ru.html) · [Latest research audit](https://valentin-kretov.github.io/Kretov-Matrix-3.0/audit-en.html)**

A reproducible audit of three proposals for **Kretov Matrix 3.0**, the research framework of Valentin Alexandrovich Kretov. The companion scripts use the labelled dual-tetrahedral cell and balanced-ternary engine. The baseline v3.2 reference is [c868476](https://github.com/Valentin-Kretov/Kretov-Matrix-3.0/commit/c868476). The three tests below specify distinct protocols. The signal passing through the logic circuit does not assume the spatial extension used for the wave experiment.

## Reproduce

From the repository root, run the following command using Python 3.10 or later.

```bash
python -B validation/active_center/verify_audit.py
```

A successful run ends with `All checks passed.` The [reference output](./results.txt) records the intermediate counts and spectra. The scripts use the repository's existing geometry, ternary engine and wave verifiers. Leave assertions enabled. Readouts, counts, indices and exact harmonic coefficients use host integers. Local fields use the balanced-ternary rule with explicit carries. Sample masks index disjoint ensembles with the same trit value. No floating-point field or statistical fit is used.

## 1. The released center and the period-four medium

The 837 fixed balanced configurations belong to the symmetric junction. The 7,020 exact four-cycles belong to the rule with both incoming contributions reversed relative to the symmetric rule. The ensemble here gives equal weight to all four phases of every latter orbit. For a state (E,R) with update (f(R),g(E)), put H=g composed with f. The periodic R labels satisfy H²R=R. Write E=f(u) for one of these labels. Keeping the pairs (u,R) with H(u) different from u or H(R) different from R removes the fixed points and two-cycles. This gives 28,080 distinct phase snapshots. Closure and the expanded four-phase updates are checked in code.

Give the center the same negative-sign response as private vertices. Each neighbor of a center has an antipodal neighbor. With opposite values within each pair, the sum is zero at each phase. Releasing a center originally set to zero preserves its zero value on all the balanced controls. A perturbation to a center can break that balance.

### One specified spatial extension

Put cells at z in the infinite integer lattice, keeping a private active center in each. Alternate types A and B on the two parity classes. The three X representatives label the positive axes on A and the negative axes on B. Complementary labels denote the opposite directions. Neighboring unlike cells share one trit with the same X label in each; all six ports are used. Private sites respond by minus the sign of their neighbor sum. Junctions respond by plus the sign of their combined neighbor sum, including both incident centers. The two sublattices start from their corresponding halves of one orbit, repeated coherently throughout space. Independent random choices of cycles in neighboring cells would generally prescribe incompatible shared-port trits. This extension also differs from the original quiet-front network in its junction sign and center connectivity.

For each control replace only the origin's central trit by plus at t=0. Evolve without constraints on antipodes. A sparse calculation on the infinite graph updates all addresses within causal reach. It reproduces the unperturbed published orbit at every phase. An independent scalar calculation on a fully expanded periodic array checks one launch through tick four, including every peripheral trit.

### Exact short-time polarization density

Read the central trit c(z,t) and its occupation c(z,t)²; the control has zero on every center. At t=2 only seven centers can respond. The origin has signed sum 8,784 and occupation sum 17,424 across the ensemble. At each of the six nearest neighbors the signed sum is −15,552 and the occupation sum is 15,552. Each neighbor therefore activates with frequency 36/65. Dividing by 28,080 and Fourier-transforming the occupation gives the exact finite-time response

$$
D_2(k)=121/195+(72/65)(\cos k_x+\cos k_y+\cos k_z).
$$

Its quadratic term is proportional to the squared Euclidean norm of k. At fourth order the nonzero term is proportional to the sum of the three fourth powers. Equal lengths with different directions can be distinguished. This is a result about an equal-time response. It neither identifies the leading continuum dispersion nor rules out an isotropic long-wavelength wave branch.

### Finite-window spectroscopy

Use the full impulse response at t=0,...,23. This is a localized broad-band probe; its response also gives the first-order response of a dilute random ensemble of such excitations on source sublattice A, in which multi-kick terms are higher order. There is no assumption of exact superposition of simultaneous finite kicks. The observables vanish on odd ticks of this probe, so ω and ω+π are aliases. Inversion symmetry makes the spatial transforms real and is checked. For k=2πh/12, report the frequency bin j of maximum rectangular-window periodogram power, with ω=2πj/24 and 0≤j≤6. `spectrum_probe.py` compares powers exactly as pairs of integers representing elements of Q(√3). The square root labels a readout basis only.

| h | peak bin, signed center | peak bin, center occupation |
|---|---:|---:|
| (2,0,0) | 6 | 0 |
| (3,0,0) | 6 | 0 |
| (4,0,0) | 6 | 0 |
| (1,2,1) | 5 | 1 |
| (2,2,0) | 4 | 1 |
| (2,2,1) | 4 | 1 |
| (2,2,2) | 4 | 2 |
| (3,2,1) | 3 | 1 |

The equal-length pair (3,0,0) and (2,2,1) has |k|=π/2. For the signed readout the peak ratios ω/|k| are 1 and 2/3 in cell spacings per tick. The density readout has its largest peak at zero frequency on the axis and at π/12 in the oblique direction. The centered finite difference of the signed peak frequency in the x direction is 0 on the axis and −1/2 at (2,2,1), using the adjacent rows and spacing π/6. These compare rectangular-window peaks; a derivative of a resolved dispersion branch cannot be inferred. Even a spherically symmetric quadratic spatial term need not describe a wave. A propagating mode would require tracking phase and packet envelope as wavelength and observation time increase. A Lorentzian cone and source-driven metric dynamics are further statements.

## 2. A cyclic symmetry permits several mass spectra

Let P shift three components cyclically and let ω be a primitive cube root of unity. Every Hermitian operator commuting with this shift is a circulant M=aI+bP+conjugate(b)P². Its eigenvalues are a+2 Re(bωʲ), j=0,1,2. A real symmetric circulant always has two identical eigenvalues. The included check uses balanced-ternary arithmetic for both integer coefficients of the ring Z[ω]. Three positive spectra of mass-squared operators illustrate the freedom.

| Operator | Spectrum |
|---|---|
| I | (1,1,1) |
| 3I+P+P² | (5,2,2) |
| a=4, b=1+2ω | (4,1,7) |

The last row supplies an allowed splitting. Its coefficients are illustrative, with no derivation from center dynamics. An unlabelled scalar trit does not specify a triplet order parameter, its stabilizer, or an operator on the triplet. A prescribed preferred axis is an explicit choice. In the Koide parametrization the fixed quadratic ratio holds for a family of phases under the usual positivity condition; selecting 2/9 radians needs an independent law. The empirical value 2/9 was discussed earlier by [Żenczykowski (2013)](https://arxiv.org/abs/1301.4143).

## 3. A delayed AND and a direct test of its interface

Each independent autonomous 13-cell donor has four preparations. Neither and both original launches encode a sustained four-tick wave (bit 1), left-only and right-only encode a clipped wave (bit 0). The four-cell receiver starts on the same idle background in all trials. Use the published negative and positive orientation conventions on the left and right donor ports respectively. A one-way link reads the donor outputs. An added deterministic two-trit FIFO on the right feeds R(t−2) to that receiver. Its two prehistory trits are both set to R(0)=plus for the witness. No external clock sequence is entered after launch. This buffer models a delay explicitly; its implementation by a straight path through a cell is a separate question.

Read the signed output at X:ab or classify its entire recurrent word as zero or a cyclic rotation of 0−0+. Recurrence uses the complete autonomous state including memory. Across all sixteen original launch pairs, the decoded table in 00,01,10,11 order is 0001. At t=14 and 16 the raw signed tables are 000+ and 000−. With zero delay and otherwise identical settings the recurrent table is 0011. With delay two and zero-filled prehistory it is 0000. The complete 512-trial table covers both histories, four delays and four orientations. The four-cell updates encountered are checked independently against all labelled physical addresses. Two ticks are half a four-tick oscillation. The threshold is determined by the signed sum at the actual receiving node.

Feed this AND directly into another four-cell receiver with a third independent donor. The full network then has 47 cells plus the indicated link memories. Test both choices of receiving input, delays 0–3 and all four orientation pairs on the second receiver, with held prehistory. For each of these 32 wirings test all 64 choices of original donor preparation. An identical second delayed receiver reads a AND c and loses b. Among the 32 recurrent output tables none depends on all three input bits. The target c XOR (a AND b) would be 01010110, with preserved control outputs also required for a reversible Toffoli. A threshold coincidence or one correctly decoded AND suffices to establish joint logic for this protocol. Arbitrary-depth regeneration and universality remain open. No search over other possible computing constructions is implied.
