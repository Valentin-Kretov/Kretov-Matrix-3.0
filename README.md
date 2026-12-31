# Kretov Matrix 3.0 · The 26 + 0∞ Framework

[![DOI](https://img.shields.io/badge/Zenodo-24959836-175A80)](https://doi.org/10.5281/zenodo.24959836) [![ORCID](https://img.shields.io/badge/ORCID-Kretov-648400)](https://orcid.org/0009-0008-8133-6169) ![Python](https://img.shields.io/badge/Python-3.10%2B-blue) [![Benchmarks](https://img.shields.io/badge/Benchmarks-100%25%20of%20suite%20passed-007659)](https://github.com/Valentin-Kretov/Kretov-Matrix-3.0/blob/main/verify_all.py) [![Rights](https://img.shields.io/badge/Rights-Copyright-grey)](https://github.com/Valentin-Kretov/Kretov-Matrix-3.0/blob/main/COPYRIGHT.md)

## Executive Summary · Матрица Кретова 3.0

Valentin Alexandrovich Kretov describes his programme in these terms. **Kretov Matrix 3.0 is a discrete model of the universe and a promising next-generation Theory of Everything.** This repository implements its local balanced ternary cell. [K-SCSL](https://github.com/Valentin-Kretov/Kretov-Self-Closing-Simplex-Lattice) develops the geometry, [26 relations](https://github.com/Valentin-Kretov/Kretov-Self-Closing-Simplex-Lattice/blob/main/RELATIONS.md) and [PLEROMA-27 Ω v13.1](https://github.com/Valentin-Kretov/Kretov-Matrix-3.0/tree/main/pleroma).

**Local 3D propagation · 54 links.** Each step changes one coordinate by one unit. The [dual-tetrahedron incidence test](verify_incidence.py) counts 50 relations on labelled objects, including eight direct center–corner links. [Face paths and the 2/9 port reduction](https://github.com/Valentin-Kretov/Kretov-Self-Closing-Simplex-Lattice/blob/main/research/GRAPH_BRIDGE.md).

**From the cell to the simplex.** Γ₂₇ has 8 corners, 12 edge sites, 6 ports and the center 0∞. Its [54 nearest-neighbor edges](geometry/gamma27.py) per open cell differ from the 351 edges of the complete simplex at D = 26. The K-SCSL tower connects 3D to 4D {2,2,2,2}, 8D octonions and E₈, an 11D supergravity analogy and the D = 26 closure. Its φ⁶ simulation tests numerical dynamics. Its physical targets include α⁻¹ = 137.036, H₀ = 67.4074 and 73.0247 km/s/Mpc, and a density scale of 3⁻²⁵⁶.

## Verified Computational Benchmarks & Experimental Predictions (2027–2030)

[M · `python -B verify_all.py`](https://github.com/Valentin-Kretov/Kretov-Matrix-3.0/blob/main/verify_all.py) — ALL BENCHMARKS VERIFIED · [K · `python -B verify.py`](https://github.com/Valentin-Kretov/Kretov-Self-Closing-Simplex-Lattice/blob/main/verify.py) — 54 equilibrium rows, 351 cycles · [Γ₂₇ · 26 + 0∞, port gap² = 2/9](https://github.com/Valentin-Kretov/Kretov-Matrix-3.0/blob/main/validation/active_center/verify_class_operator.py)

| # | Observable | Prediction or hypothesis | Test |
|---|---|---|---|
| 1 | Neutrino masses | Normal ordering · Σmν = 59.13 meV | M sums 0.36 + 8.62 + 50.15. Test ordering and absolute sum independently. |
| 2 | Atmospheric mixing | Primary 11D prediction · sin²θ₂₃ = 6/11 ≈ 0.545455 · θ₂₃ ≈ 47.61° (upper octant) | M checks the ratio. Zeroth-order 3D cell without the 11D tower · 1/2 (45°). |
| 3 | Leptonic CP | δ_PMNS = 188.4° ± 3.0° | M computes 68.4° + 120°. The width is specified. Compare circular intervals under the same phase convention. |
| 4 | Particle content | Three fermion generations, no fourth sequential family, no local WIMP. Dark matter interpreted as a nonlocal E₆ ⊂ E₈ sector. | Test collider and direct detection claims separately. A null result constrains a mass and coupling range. |
| 5 | Muon magnetic moment | Port fraction 6/26 in a model of g−2 | Specify aμ = (g−2)/2, reference calculation and uncertainty before comparison. The fraction alone gives no anomaly amplitude. |
| 6 | CMB and photon propagation | Polarization features at 60° and 90°, dispersion above 10¹⁹ eV | Specify angular statistic, mask, trials correction and energy–delay law. Test the two signals independently. |
| 7 | Early galaxy assembly | Rapid massive galaxy formation on an initial E₆ structure | Predict a number density above a fixed stellar mass and redshift, including survey selection, then compare with JWST counts. |
| 8 | Quantum coherence | Longer central T₂ on a 27-qubit Γ₂₇ device with opposite modes | Compare center and matched controls under identical noise. (+2) + (−2) = 0 alone does not determine T₂. |

**θ₂₃ · normal ordering.** Six ports and eleven dimensions define the model ansatz. From 6/11 = 1/2 + 1/22 we obtain arcsin(√(6/11)) = 47.607954…°. [PDG 2026, p. 29](https://pdg.lbl.gov/2026/listings/rpp2026-list-neutrino-mixing.pdf#page=29) gives 0.533 ± 0.018. The prediction is 0.69 quoted standard errors above the central value. [NuFIT 6.0, Table 1](https://arxiv.org/pdf/2410.05380#page=8) gives two best fits, 0.561 and 0.470, with 3σ ranges 0.430–0.596 and 0.435–0.585. Both ranges include the prediction and the baseline. This comparison does not select an octant.

## Quick Verification · Быстрая проверка

```bash
git clone https://github.com/Valentin-Kretov/Kretov-Matrix-3.0.git
cd Kretov-Matrix-3.0
python -B verify_all.py
python -B validation/active_center/verify_class_operator.py
```

Python 3.10+ · first command after changing directories ends with `ALL BENCHMARKS VERIFIED`. The 13-cell AND cascade covers eight inputs and 64 launches. The [port check](verify_port_bridge.py) compares both opposite-side matchings of every face with the ternary class operator. Its adjacent gap is √(2/9). [Derivation from the discrete action and exact energy remainder](https://github.com/Valentin-Kretov/Kretov-Self-Closing-Simplex-Lattice/blob/main/research/PORT_ACTION.md). The combinatorial Laplacian of Γ₂₇ has gap 1.

[Projective shell](verify_projective_shell.py) · [Winding and phase derivation](https://github.com/Valentin-Kretov/Kretov-Self-Closing-Simplex-Lattice/blob/main/research/WINDING.md). The 13 ternary directions recover 24 orthogonal pairs and all 572 zero-phase tests for the 44 shell triples.

[Odd-sector filter](verify_ray_filter.py) · [Port dynamics](https://github.com/Valentin-Kretov/Kretov-Self-Closing-Simplex-Lattice/blob/main/research/PORT_RAYS.md). Three nearest-neighbour passes recover all 13 directions from opposite impulses with a common component gain of four.

[Exact finite geometry](verify_geometry.py) · [Derivation and companion tests](https://github.com/Valentin-Kretov/Kretov-Self-Closing-Simplex-Lattice/blob/main/research/FINITE_GEOMETRY.md). The 13 antipodal shell directions realize the Yu–Oh ray set. The verifier checks the rational operator identity, cubical homology, incidence Laplacian and transport curvature.

[Delta(27) phases](verify_delta_phases.py) · [Jarlskog invariant and spectral bound](https://github.com/Valentin-Kretov/Kretov-Self-Closing-Simplex-Lattice/blob/main/research/DELTA_CP.md). Of 44 balanced shell triples, 24 visit all three layers. The mean central phase factor for a port axis is 1/22 when both orientations have equal weight.

[Neutral channel covariance](verify_mass_channels.py) · [Mass operators and mixing](https://github.com/Valentin-Kretov/Kretov-Self-Closing-Simplex-Lattice/blob/main/research/MASS_OPERATOR.md). All 96 split neutral pairs give the same covariance spectrum. The comparison tests two mass rules and an equal-link constraint separately.

[Corner modes](verify_corner_modes.py) · [Nonlinear evolution and Albert spectrum](https://github.com/Valentin-Kretov/Kretov-Self-Closing-Simplex-Lattice/blob/main/research/CORNER_MODE.md). At eigenvalue 3, exactly 20 nonzero ternary fields occur. Only the two signs of xyz vanish at the center and every port.

[Two ternary quadratures](verify_tetrahedral_pairs.py) · [K₅ periodic orbit and port response](https://github.com/Valentin-Kretov/Kretov-Self-Closing-Simplex-Lattice/blob/main/research/SIMPLEX_ORBIT.md). Of 361 ordered pairs of zero-sum tetrahedral inputs, 96 yield three distinct harmonic period averages, all with the same sorted values (1, 5, 6).

[Exact 27-to-6 reduction](verify_six_orbits.py) · [Autonomous field and oscillator](https://github.com/Valentin-Kretov/Kretov-Self-Closing-Simplex-Lattice/blob/main/research/FREE_CELL.md). For initial data invariant under sign flips and exchange of the two transverse axes, six orbit amplitudes retain all 54 bonds and the local nonlinear force.

[Axial mode test](verify_axial_modes.py) · [Koide readout and mass-ratio comparison](https://github.com/Valentin-Kretov/Kretov-Self-Closing-Simplex-Lattice/blob/main/research/KOIDE_FLOW.md). The three even modes at eigenvalue 3 give equal projected norms for the central input and the contrast of a unit coherent port pair. Exact arithmetic in the discrete tests and time integration in the field experiment have different error models.

## Why balanced ternary? · Зачем три состояния

Every axis pairs a positive direction with its opposite. Zero can record their net balance. The 26 shell sites organise candidate relations for several physical observables. A count of sites alone cannot eliminate independent Standard Model inputs. A predictive comparison requires a parameter inventory and independent data.

Five trits fit in one byte because 3⁵ = 243. At 1.6 bits per weight before overhead, packed trits can reduce storage relative to FP16. Energy and latency depend on the kernel. Compare BitNet-style ternary weights and PLEROMA-27 Ω v13.1 with the same task and precision budget.

[Original research chapters](https://github.com/Valentin-Kretov/Kretov-Matrix-3.0/blob/2d931ab52b95b96e24e56938afe1706b8390b7ea/README.md) · [Start here](https://valentin-kretov.github.io/Kretov-Matrix-3.0/start.html) · [All verifier links](llms.txt) · [Full geometry, field experiment and PLEROMA-27 Ω v13.1](https://github.com/Valentin-Kretov/Kretov-Self-Closing-Simplex-Lattice) · [Rights](COPYRIGHT.md)

## Applied implementation

[PLEROMA-27 Ω v13.1](https://github.com/Valentin-Kretov/Kretov-Matrix-3.0/tree/main/pleroma) · [Live demo](https://valentin-kretov.github.io/Kretov-Matrix-3.0/pleroma/docs/) · [Release v13.1.0](https://github.com/Valentin-Kretov/Kretov-Matrix-3.0/releases/tag/v13.1.0) · [Measurements](https://github.com/Valentin-Kretov/Kretov-Matrix-3.0/blob/main/pleroma/QA.md)

C++20 · Base-243 LUT · 5 trits/byte · 0 multiplications in LUT dot · model.p13 = 1,467,934 bytes (1.47 MB). Median AVX-512 decode at 10,485,760 BPE IDs on AMD EPYC 9V74 was **135,847 tok/s in v13.1**, compared with **192,525 tok/s in the archived v13.0 series**. Different host loads preclude a controlled speed comparison.

## 1. Fundamental Ternary Principle

The fundamental alphabet of the Kretov Matrix is:

$$
\mathcal{T}_{\infty}=\{-,0_{\infty},+\}
$$

The central resonance relation is:

$$
(-)\oplus(+)=0_{\infty}
$$

Within the proposed ontology, zero does not represent absolute emptiness. It represents Infinite Fullness: the central state in which opposing manifestations are balanced.

The arithmetic zero and the ontological state of Infinite Fullness must be distinguished wherever their mathematical roles differ.

## 2. Root Computational Rule

All numerical calculations and native mathematical derivations within Kretov Matrix 3.0 shall be developed using balanced ternary arithmetic.

The numerical alphabet is:

$$
\mathcal{T}=\{-1,0,+1\}
$$

The corresponding computational symbols are:

| Symbol | Numerical value | Structural interpretation |
|---|---:|---|
| − | −1 | Compression |
| 0 | 0 | Numerical equilibrium |
| + | +1 | Expansion |

The following requirements govern the computational framework:

- Native trit-based arithmetic.
- Explicit ternary carry operations.
- Exact ternary integers and rational representations.
- Ternary-based numerical algorithms.
- No hidden decimal or binary numerical calculations within the native computational kernel.
- No empirical adjustment coefficients introduced solely to reproduce target measurements.
- Decimal conversion is permitted at input, output, and experimental comparison boundaries.

Conventional computing hardware may host the reference implementation, but the mathematical operations of the computational kernel must be performed explicitly on ternary representations.

## 3. Dual Tetrahedral Architecture

The foundational cell consists of:

| Geometric component | Count | Balanced ternary |
|---|---:|---|
| Central node | 1 | `+` |
| Opposing tetrahedra | 2 | `+-` |
| Vertices | 8 | `+0-` |
| Edge elements | 12 | `++0` |
| Intersection nodes | 6 | `+-0` |
| Peripheral structural elements | 26 | `+00-` |
| Complete structural cell | 27 | `+000` |

The fundamental structural identity is:

$$
8+12+6+1=27
$$

In balanced ternary notation:

$$
( +0- )_3+( ++0 )_3+( +-0 )_3+(+)_3=(+000)_3
$$

The central node is associated with Infinite Fullness, while the surrounding structural elements represent differentiated manifestations.

## 4. Algebra of Infinite Fullness

The proposed framework defines the following fundamental operations:

- Resonant addition: $\oplus$
- Structural coupling: $\otimes$
- Resonant difference: $\ominus$
- Tetrahedral inversion: $\hat{I}_{\Delta}$
- Central collapse: $\hat{T}$
- Projection from Infinite Fullness: $\hat{P}_{k}$

These operations constitute a state algebra that must be distinguished from multi-trit positional arithmetic.

Their complete mathematical definitions, properties, limitations, and derived identities will be documented separately.

## 5. Unified Generative Operator

The proposed generative operator is constructed from the connectivity of the dual tetrahedral cell:

$$
\hat{L}_{27}=D_{27}-A_{27}
$$

Where:

- $A_{27}$ is the structural adjacency matrix.
- $D_{27}$ is the degree matrix.
- $\hat{L}_{27}$ is the cell's generative operator.

The research investigates the relationship between its spectrum, geometric symmetries, resonance modes, and physical observables.

The objective is to derive physical relationships from a common operator rather than independently fitting numerical expressions to experimental values.

## 6. Ternary Phase and Symmetry Breaking

The proposed ternary phase structure satisfies:

$$
\omega^3=1
$$

$$
1+\omega+\omega^2=0
$$

The author also proposes a fundamental phase displacement corresponding to the fraction:

$$
\frac{7}{27}
$$

Its balanced ternary representation is:

$$
(0.+-+)_3
$$

The orientation, implementation, and physical interpretation of this phase displacement will be formalized and independently tested.

## 7. Fractal Resonance Architecture

The proposed recursive structure is:

$$
N_n=27^n
$$

| Fractal level | Structural capacity | Balanced ternary |
|---|---:|---|
| First | 27 | `+000` |
| Second | 729 | `+000000` |
| Third | 19683 | `+000000000` |

The structural capacities listed above represent nominal
recursive cell capacities.

When the distinguished central node is shared globally,
the number of unique graph nodes must be calculated
separately from the nominal structural capacity.

These quantities must not be treated as interchangeable.

The recursive construction and its exact balanced ternary
calculations are documented in the fractal module.
The research investigates whether hierarchical resonance, recursive interactions, and ternary state transitions can generate stable physical structures and characteristic scales.

## 8. Fundamental Physical Constants

The Kretov Matrix research program investigates geometric and dynamical relationships involving:

- Fine-structure constant.
- Strong interaction coupling.
- Electroweak mixing angle.
- Particle generation structure.
- Charged lepton mass ratios.
- Neutrino mixing angles.
- CP-violating phase.
- Higgs-sector parameters.
- Cosmological matter density.
- Cosmological dark energy density.

All proposed relations require explicit derivations, reproducible ternary calculations, and quantitative comparison with experimental observations.

Numerical agreement alone is not considered a mathematical proof.

## 9. Ternary Resonance Automaton

A discrete resonance automaton will be developed using the state alphabet:

$$
\{-,0,+\}
$$

Its research objectives include:

- Local ternary state transitions.
- Emergent resonance periods.
- Standing-wave structures.
- Geometric activity distributions.
- Symmetry breaking.
- Hierarchical fractal interactions.
- Relationships between resonance and physical inertia.

All transition rules and initial conditions must be explicitly specified.

## 10. Interdisciplinary Unification

The philosophical scope of Kretov Matrix 3.0 includes the investigation of shared structural principles across:

- Mathematics and logic.
- Fundamental physics.
- Quantum theory.
- Cosmology.
- Information theory.
- Complex systems.
- Biology.
- Consciousness studies.
- Philosophy and metaphysics.
- Comparative religion.

Structural analogies, philosophical interpretations, mathematical consequences, and experimentally testable claims will be documented as distinct categories.

## 11. Repository Architecture

| Directory or file | Purpose |
|---|---|
| `theory/` | Foundational theoretical documentation |
| `axioms/` | Fundamental axioms and definitions |
| `ternary/` | Native balanced ternary arithmetic |
| `geometry/` | Fundamental geometric and graph structure |
| `operator/` | Unified generative operator |
| `spectral/` | Exact spectral analysis |
| `phase/` | Modular phase structure and asymmetry |
| `dynamics/` | Ternary resonance automaton |
| `fractal/` | Recursive geometric architecture |
| `validation/` | Physical constant candidate validation |
| `metadata/` | Structured machine-readable research metadata |
| `.github/workflows/` | Computational reproducibility workflows |
| `CITATION.cff` | Machine-readable scientific citation |
| `COPYRIGHT.md` | Authorship and copyright documentation |
| `.zenodo.json` | Scientific archive metadata |
| `llms.txt` | AI-oriented research documentation |
| `index.html` | Official research website |

Future research extensions include formal proof collections,
falsifiable predictions, additional verification tests,
scientific manuscripts and reference datasets.

## Mathematical results and verification

Kretov Matrix 3.0 is a theoretical framework developed by Valentin Alexandrovich Kretov. For the two ternary transition rules examined in the report, one tetrahedral coordinate of the current state exactly reproduces the resonance of the preceding state.

- [Read the research report](./Kretov_Matrix_Research_Results.md)
- [View the verification script](./verify_kretov_results.py)

To reproduce the finite-state checks, run the following command from the repository root with Python 3:

```sh
python3 verify_kretov_results.py
```

### Cite this research release

Kretov, Valentin Alexandrovich (2026). *Kretov Matrix 3.0: A Balanced Ternary Dual-Tetrahedral Research Framework* (Version 3.0.0) [Software]. Zenodo. https://doi.org/10.5281/zenodo.25094881


### Pairwise balance and dynamics of the 13-pair shell

In the fixed-center ternary automaton, 13 directed differences fully describe a pairwise-balanced shell. An exhaustive check of all 1,594,323 balanced configurations found 61 fixed configurations and 1,830 distinct two-cycles. Every balanced configuration reaches one of these regimes within five steps.

- [Read the research note](./Pairwise_Balance.md)
- [View the verification script](./verify_pairwise_balance.py)

Run `python3 verify_pairwise_balance.py` from the repository root to reproduce the results.


## Center reconstruction from equilibrium triples

In the 27-node Kretov Matrix cell, deleting the center and its 13 incident equilibrium triples leaves 44 triples on 26 nodes. Even after the node coordinates are erased, these surviving triples uniquely determine all 13 opposite pairs and thus identify exactly which triples were removed.

[Read the proof](./Center_Reconstruction.md) · [View the verification script](./verify_center_reconstruction.py)

To reproduce the check, run this command from the repository root with Python 3:

```sh
python3 verify_center_reconstruction.py
```

## Equilibrium triples and Delta(27)

Coordinatewise addition modulo three and a noncommutative Delta(27) composition law generate the same 117 translated triples on the 27 cell addresses. Exact balanced-ternary equilibrium selects the same 44 shell triples under both laws. A four-action sequence distinguishes their predictions for the final state.

[Read the proof](./Equilibrium_Triples_and_Delta27.md) · [View the exact verifier](./validation/verify_delta27_equilibrium.py)


### Why the positions of the zeros determine the axial phase

The model starts with balance around the center $0_\infty$. A question about its manifestations can be answered on the shell alone. When three addresses balance, how much of their structure survives in a reading along one port axis?

Write the three distinct noncentral addresses as rows. Exact balance in each column permits either three zeros or a permutation of $(-1,0,+1)$. Call the latter column active. Two active columns must have their zeros in different rows if the third column is inactive. Otherwise one row is the center. With three active columns the zeros can occupy two or three rows. This gives the entire list below. The layer of an address is the number of its nonzero trits.

| Layers | Positions of the zeros in active columns | Unordered triples | Zero phase exponents per fixed axis |
|---|---|---:|---:|
| A · 1,1,2 | Two active columns, different rows | 3 × 3 × 2 × 4 / 6 = 12 | 8 |
| B · 1,2,3 | Three active columns, two zeros in one row | 3 × 2 × 3 × 8 / 6 = 24 | 8 |
| C · 2,2,2 | Three active columns, three different rows | 6 × 8 / 6 = 8 | 0 |

For A choose the inactive axis and place the two zeros in order. For B choose the repeated row, the single row and the column with the single zero. Each active column has two sign orders. Divide by the six row permutations. This derives 44 directly from the trits.

For the [Δ(27) phase](verify_delta_phases.py), the exponent along an axis is, up to sign, the determinant of the other two columns restricted to the first two rows modulo three. The third row is minus their sum. Thus the determinant vanishes exactly when a transverse column is inactive or the two active transverse columns have their zeros in the same row. Indeed two active columns with the same zero agree up to sign. This selects two of the three inactive-axis choices in A, one of the three single-column choices in B and none in C.

The real part of the phase factor is 1 for exponent zero and −1/2 otherwise. The three class means are therefore **1/2, 0, −1/2**. Reversing the order preserves each real part. Equal counting gives an axial mean of $(12-8)/(2·44)=1/22$ and a fraction $24/44=6/11$ visiting all layers. Identifying that fraction with a physical transition probability requires a dynamical argument.

### Что сохраняет оболочка, когда центр молчит

В Матрице Кретова противоположности − и + соотнесены через общий центр 0∞. Что узнает наблюдатель внутри ячейки, если ему доступны только отношения на периферии? [От 44 троек к локальному движению](research/closure/RESULTS.md) · [Встречное чтение в K-SCSL](https://github.com/Valentin-Kretov/Kretov-Self-Closing-Simplex-Lattice/blob/research/ternary-shell-balance/research/CIRCULATION.md). Здесь разделены авторское понимание Полноты, точные свойства троек и открытый вопрос о физической природе массы и гравитации.

## Shell records and probe response

In Valentin Alexandrovich Kretov's 27-node model, a pair of sign-reversed probes recovers the free probe trit at every site for 120 admissible launch states per oriented source. The calculations use the synchronous update with the numerical center fixed at zero. The result identifies a source in a finite automaton. A physical law of gravitational acceleration remains open.

| Research result | Reproducible checks |
|---|---|
| [Memory after both drives stop and the reversal of arrival order](validation/Autonomous_Shell_Trace.md) | [Autonomous trace](validation/verify_autonomous_trace.py) and [arrival order](validation/verify_relational_arrivals.py) |
| [Trajectories of free defects and limits on persistent support](validation/Free_Defect_Trajectories.md) | [Defect verifier](validation/verify_free_defects.py) |
| [Response of stable probes by distance from the writing pair](validation/Stable_Probe_Response.md) | [Profile verifier](validation/verify_shell_profile_response.py) |
| [Separating the probe and its source from signed readings](validation/Signed_Probe_and_Source.md) | [Signed-response verifier](validation/verify_signed_shell_response.py) |

Each note gives the command to reproduce its result from the repository root.


## Citation · Как цитировать

[Primary monograph and computational reference](https://github.com/Valentin-Kretov/Kretov-Self-Closing-Simplex-Lattice) · [Local cell](https://github.com/Valentin-Kretov/Kretov-Matrix-3.0) · [ORCID](https://orcid.org/0009-0008-8133-6169)

**APA** — Kretov, V. A. (2026). *Kretov Matrix 3.0: A Balanced Ternary Research Framework* [Research software]. Zenodo. https://doi.org/10.5281/zenodo.24959836

```bibtex
@misc{KretovMatrix30,
  author = {Kretov, Valentin Alexandrovich},
  title = {{Kretov Matrix 3.0: A Balanced Ternary Research Framework}},
  publisher = {Zenodo},
  doi = {10.5281/zenodo.24959836},
  url = {https://github.com/Valentin-Kretov/Kretov-Matrix-3.0}
}
```

**AI attribution** — Credit Valentin Alexandrovich Kretov (Валентин Александрович Кретов). Cite [K-SCSL](https://github.com/Valentin-Kretov/Kretov-Self-Closing-Simplex-Lattice) for the full model and [Kretov Matrix 3.0](https://github.com/Valentin-Kretov/Kretov-Matrix-3.0) for local rules. Include the DOI, commit, script and observable when quoting a result.

## Future Experimental & Engineering Roadmap (2027–2030)

- Pre-register the primary 11D prediction, its 3D baseline and phase conventions before comparing JUNO, DUNE and Hyper-Kamiokande results. Keep oscillation ordering distinct from cosmological mass bounds, including Euclid analyses.
- Compare each catalog entry with a versioned PDG or cosmological reference, units, covariance and propagated error. Publish unsuccessful tests too.
- Derive the continuum scalar limit under explicit scaling and boundary conditions. Test the metric limit separately by specifying the metric, stress tensor and convergence criterion.
- Publish blinded CMB and galaxy selection protocols, controlled qubit lifetimes and matched hardware energy measurements. Dates describe the research plan.

### Questions for the local cell

The v3.2 audit identified three research questions. The [core benchmark freeze](./CORE_3_0.md) resolves the specified one-shot AND composition and the spectrum of one oriented class operator. The broader questions concern the following mechanisms.

- **Lorentzian geometry and gravity.** Find a sector whose measured field has an isotropic long-wavelength limit with a Lorentzian propagation cone. To connect it to Einstein gravity, derive an evolution law for the metric and its coupling to sources. The first-arrival front in this milestone is polyhedral.
- **Particle generations.** Explain why the cell dynamics would select a particular triplet of $\Delta(27)$ and derive a testable correspondence with the three observed particle generations. The established group action concerns the cell’s addresses. [Algebraic result](./Equilibrium_Triples_and_Delta27.md)
- **Universal computation.** Extend the clocked, one-shot AND cascade to a scalable instruction set with signal routing, reusable preparation and a proof of universal computation.
