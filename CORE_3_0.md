# Kretov Matrix 3.0 core benchmark freeze

**Framework and attribution.** Valentin Alexandrovich Kretov (Кретов Валентин Александрович). The frozen benchmark ties together three questions about the published ternary rules. What holds a center at zero? Can a signal computed in one receiver drive another? What spectrum follows when an oriented port selects part of the shell? [ORCID](https://orcid.org/0009-0008-8133-6169) · [Citation file](./CITATION.cff) · [Research and file index](./RESEARCH_INDEX.md).

## Reproduce the freeze

From the repository root, with Python 3.10+ and assertions enabled, run:

```bash
python -B verify_all.py
```

The standard-library suite uses the repository's balanced-ternary engine. It takes no external data, needs no network and has no random seed. The last line is `ALL BENCHMARKS VERIFIED` after every listed check succeeds. It covers the observables in this note, including arithmetic consistency of the quoted predictions. The freeze identifies these protocols and their pass conditions. Use the commit permalink when citing this revision. [Master verifier](./verify_all.py) · [Full reference output](./validation/active_center/core_results.txt).

## The free center

On each of the 28,080 phases of the 7,020 balanced period-four control cycles the antipodal contributions cancel. An unpinned center initialized to zero stays at zero. After a single positive central kick in the specified periodic extension each nearest center is excited in 15,552 cases at tick two. The fraction is 36/65 per neighbor. In the occupation response, the quadratic term depends only on squared wave number. At fourth order the orientation matters. This is a finite-time response of the stated medium. [Protocol, angular comparison and exact verifier](./validation/active_center/README.md).

## One receiver drives the next

The first four-cell receiver receives the two independent 13-cell donors with the published two-tick right delay. At tick 14 its signed output is plus for 11 and zero for 00, 01 and 10. Copy this trit directly to the left launch port of a prepared 13-cell module. Its right launch is preset to plus. A zero sample leaves the right-only preparation, which emits the clipped wave. A plus sample completes the two-launch preparation, which emits the sustained four-tick wave. No external program decodes the first stage to select the second stage's answer.

The write-enable, fresh preparation and synchronous third input are part of the design. At the write tick the regenerator, third donor and final four-cell receiver start on their own local tick zero. Their subsequent updates are autonomous. The verifier follows the full downstream state, including the link memory, to its first repeat. Each input bit has two launch representatives. Across all 64 choices the recovered table is **00000001**, ordered by 000 through 111. The raw port is plus at absolute tick 28 and minus at tick 30 only for 111. Disconnecting the write gives zero on every input.

The demonstrated capability is a one-shot, clocked three-input AND made from two two-input stages. Transparent free-running regeneration, reusable routing and a reversible universal gate set are separate constructions. [Regenerator and tests](./validation/active_center/verify_regenerated_cascade.py) · [Direct-connection control](./validation/active_center/check_interfaces.py).

## A squared gap of 2/9 in an oriented shell

Choose one oriented X port. Fix the central displacement to zero. Follow the center-to-port incidence, the two port-to-edge incidences and the four edge-to-vertex incidences of those two edges. Give all sites in each class the same displacement, denoted by x, e and v. Define the perturbation energy as the sum of squared displacement differences on the selected links. With no port selected the perturbation vanishes on all three classes. With a selected port it has the form

$$
E=x^2+2(x-e)^2+4(e-v)^2,\qquad
K=\begin{pmatrix}3&-2&0\\-2&6&-4\\0&-4&4\end{pmatrix}.
$$

The full-shell norm is $6x^2+12e^2+8v^2$, hence $G=\operatorname{diag}(6,12,8)$. The Hermitian operator in an orthonormal basis is $G^{-1/2}KG^{-1/2}$. Its diagonal entries all equal $1/2$. Only the two neighboring class couplings are nonzero. Their squared magnitudes are $4/(6\cdot12)=1/18$ and $16/(12\cdot8)=1/6$. The centered three-site chain therefore has squared gap

$$
1/18+1/6=2/9=6/27.
$$

The three eigenvalues are $1/2-\sqrt{2/9},\ 1/2,\ 1/2+\sqrt{2/9}$. All are positive because $2/9<1/4$. The verifier constructs K from the labelled incidence graph for all six port choices and verifies the characteristic polynomial with balanced rational arithmetic.

The result gives an exact second appearance of the port fraction as a spectral observable. It depends on the selected links and the full-shell norm. The earlier conditional minimum in the [v3.2 analytical audit](./Analytical_Audit_v3.2.md) and this squared gap have different definitions. The calculation supplies neither a phase in radians nor a physical lepton mass scale. Port orientation is selected explicitly. The three shell classes have different sizes, and the 27-site incidence graph has different vertex degrees. The regular action of an abstract group of order 27 on its own addresses cannot act transitively by automorphisms of that graph. A claim of spontaneous breaking in a particular triplet would additionally need a dynamical symmetry action and a mechanism selecting a background. [Class operator and exact tests](./validation/active_center/verify_class_operator.py).

## What the two companion projects contribute

- **Axis memory.** In Kretov's periodic phase model, two different time slices can recover a direction that a single shell reading loses. For the published twelve-proposal response $h=-1$, the relative shell is uniform at the first tick. At the second tick the two marked endpoints are distinguishable. The master verifier reproduces this for all 13 axes and both signs. The phase model's two-layer update and the clocked wave circuit are specified separately. [Original protocol](https://github.com/Valentin-Kretov/kretov-matrix/blob/70d7201887835e40500656b8f2af93e28ac46474/axis-memory-after-a-uniform-shell-snapshot.md).
- **Symmetric operator census.** The simplex project's census gives a control for the choice of a matrix. Among the 729 symmetric three-by-three matrices with ternary entries, exactly 213 are singular over the rationals. The present verifier computes every determinant exactly, yielding 71/243. The oriented-port matrix instead follows from the specified incidences. The simplex coordinate graph has 54 edges and center degree six. The dual-tetrahedral incidence graph has 50 edges and center degree fourteen. [Earlier census](https://github.com/Valentin-Kretov/-The-Kretov-Matrix-A-Triangulated-Balanced-Ternary-Simplex-Lattice--1-0-1-3-to--1-0-1-54-/blob/cbcbc640b399c2ab55230d3b73493d1a2ccfe327/kretov_exact_combinatorics.py).

## Neutrino predictions in the author's simplex v7.3 preprint

| Observable | Value stated in v7.3 | What the suite checks |
|---|---|---|
| Ordering and masses | Normal ordering, 0.36, 8.62 and 50.15 meV | Ordering and exact sum of the quoted rounded numbers, 59.13 meV |
| Atmospheric mixing | 45 degrees | Quarter of 180 degrees |
| Leptonic CP phase | 188.4 ± 3.0 degrees | The central value equals the quoted 68.4-degree input plus 120 degrees |

These values are predictions of the earlier mapping. The frozen suite checks their transcription and arithmetic. Testing them against experimental likelihoods or deriving them from the shell operator requires separate work. [Versioned source preprint](https://github.com/Valentin-Kretov/-The-Kretov-Matrix-A-Triangulated-Balanced-Ternary-Simplex-Lattice--1-0-1-3-to--1-0-1-54-/blob/cbcbc640b399c2ab55230d3b73493d1a2ccfe327/README.md).
