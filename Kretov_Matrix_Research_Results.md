# Kretov Matrix 3.0 — Resonance, observation and tetrahedral coordinates

**Originator of the framework:** Valentin Alexandrovich Kretov (ORCID 0009-0008-8133-6169).  
**Status:** Research note prepared for author review, 11 December 2026. Finite-model results and a proposed discrimination test. The tests reported here were run for this note. Independent replication remains open.

## 1. Definitions

The state is a word in T³, where T consists of minus, zero and plus. Field sums and products in this note are in the three-element field, represented by balanced residues. The separate operation x ⊕ y is the sign of the ordinary exact sum of the two trits. Thus + ⊕ + = + whereas the field sum of the same two positive units gives the negative unit. Counts and experimental input are displayed in decimal for readability. The arithmetic word 000 denotes a state. The author's Absolute, zero-infinity, is an ontological premise.

Write R(a,b,c) = (a−c,b−c) and e(a,b,c) = c−a−b. Define F(a,b) = (a ⊕ b, a ⊕ (−b)). Apply F to (a,b), then to the second output and c, then negate all three coordinates. Call this state map M. With S(a,b,c) = (b,a,c), write N = SMS. For each of these maps P the memory identity is e(Px) = R₁(x) ⊕ R₂(x). The triple (u,v,e), with (u,v)=R(x), is a complete code. Its inverse is (−v−e,−u−e,−u−v−e).

## 2. A finite uniqueness theorem

Assume a common invertible two-trit gate commuting with simultaneous sign reversal. Apply it twice, each time to any ordered pair of distinct positions, including repeated use of the same pair. After both applications allow either a global sign reversal or the identity. Fix the memory identity above, including the two specified observation differences.

**Theorem.** In this class exactly two distinct state maps satisfy the memory identity and visit all 26 nonzero words in one orbit: M and N. They are conjugate by S.

**Exhaustion.** The gate fixes 00 and permutes four antipodal pairs with independent orientations, leaving 4! × 2⁴ = 384 possibilities. There are six ordered placements per application and two final signs. Checking all 27 words for each of the 27,648 architectures gives eight passing descriptions, four distinct state maps and two full-cycle maps. The accompanying script constructs the gates without assuming the formula for F and compares the passing permutations to M and N. This is a finite exhaustive proof conditional on the specified architecture. The choice of architecture and observables is an assumption.

## 3. Where the history can and cannot distinguish continuations

Allow an unobserved choice of M or N at each step. For each present state x, form its set of distinct predecessors and successors. The counts for (predecessors, successors) are (1,1): 1 state, (1,2): 2, (2,1): 2, and (2,2): 22. In all 22 double forks both predecessors have the same resonance, because the common successor fixes e(x). Retaining both previous internal differences distinguishes the two predecessors at 16 of these 22 forks. At the other six even those two past differences coincide.

**Discrimination protocol.** Prepare one of the following observed histories: A = (−,+,+) → (0,0,+), or B = (+,−,+) → (0,0,+). A uniquely used M on the incoming step, B uniquely used N. Both present states have e=+. Under reuse of the incoming rule the respective next words are (0,−,+) and (−,0,+). Under alternating the rule the predictions are reversed. Reading the first coordinate in the next word suffices. Repeat under matched conditions if testing a stochastic implementation. This test separates the specified continuation hypotheses. Unobserved persistent control settings can produce the same responses as retention of history, so a causal test requires control of those settings. No spontaneous choice, learning or free will is inferred from this construction.

## 4. A tetrahedral representation of the state and its trace

Use the four tetrahedral directions t₁=(+,+,+), t₂=(+,−,−), t₃=(−,+,−), t₄=(−,−,+). For a state x put qᵢ=tᵢ·x in the three-element field. Their sum vanishes. The 4-by-3 matrix B with these rows satisfies BᵀB = 4I = I in this field: every diagonal entry is four and the cross terms cancel. Thus x=Bᵀq, and the 27 triples correspond bijectively to the 27 four-trit words of sum zero. In particular q₄=e(x). With this chosen orientation, q₄(Mx)=q₄(Nx)=R₁(x)⊕R₂(x). Reorienting or relabelling the tetrahedron changes which readout is designated the trace.

| Pattern in q, up to place permutations and sign | Count | Interpretation available from the frame |
|---|---:|---|
| 0000 | 1 | Central word |
| ++−− | 6 | Two positions on each side |
| +−00 | 12 | Ordered pair of distinct positions |
| 0+++ or 0−−− | 8 | Distinguished position and sign |

This recovers the layer sizes 1, 6, 12 and 8, and inversion is equivariant. Counting from four trits with one balance condition also explains the three independent coordinates *once a tetrahedral frame has been assumed*.

**Limit of the identification.** Under permutations of the four positions the twelve ordered-pair words form a single orbit. In the baseline graph, relabelling the four vertices while preserving the two tetrahedral poles leaves two edge orbits, each of size six. A bijection of these twelve labels respecting that whole relabelling action cannot exist with those conventions. Additional structure or a different action is necessary to identify the graph dynamics. A change of coordinates alone does not turn M into a graph automorphism.

## 5. Physical comparison

Four out of thirteen unoriented directions annihilate any given nonzero state. Indeed the kernel contains nine signed words; eight are nonzero and form four antipodal pairs. Distinct kernels meet in exactly one nonzero antipodal pair. With uniform choice of direction this gives probability 4/13, and conditional probability 1/4 for a repeated null result on a different state pair with the direction held fixed.

For the author's candidate sin²(theta12) = 4/13, early JUNO data give 0.3092 ± 0.0087 and the September 2026 update gives 0.3036 ± 0.0064. The absolute residuals divided by the quoted uncertainties are about 0.17 and 0.64. The samples overlap. These are compatibility checks, not independent confirmations or a new prospective prediction. A constant null fraction alone cannot reproduce a survival probability varying with baseline and energy. A physical map must specify preparations, directions, weights, propagation and detector events before a spectral prediction can be scored. The common-direction 1/4 is a conditional prediction of the finite model; it is not currently a prediction for a JUNO event.

For the candidate inverse fine-structure constant 137+26/729 the residual relative to CODATA 2022 is about −0.000333882 or roughly 15,900 quoted standard uncertainties. As an exact identification this candidate fails. Neither refitting its numerator nor changing radix is part of this test.

## Reproduction and sources

Run `python3 verify_kretov_results.py` with assertions enabled. The script uses trit tables and the Python standard library. The printed results cover the finite theorem, forward/backward forks, tetrahedral reconstruction and null incidence. Experimental inputs are taken from the publications; this note does not reanalyse detector events.

- Author-reported archive: https://doi.org/10.5281/zenodo.24959836
- First JUNO measurement: https://doi.org/10.1038/s41586-026-10538-z
- JUNO update (preprint): https://arxiv.org/abs/2609.37895
- CODATA 2022: https://physics.nist.gov/cuu/pdf/wall_2022.pdf
