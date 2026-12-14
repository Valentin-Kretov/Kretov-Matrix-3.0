# Optimal fixed probes for signed carry reconstruction

Kretov Matrix 3.0 · Valentin Alexandrovich Kretov

**Theorem.** In the 27-node cell, ten fixed signed carry probes suffice to identify every one of the 104 affine lines avoiding the origin. Every choice of nine probes admits a collision. A choice of ten works exactly when the three omitted directions are linearly independent over the field of three elements. With all thirteen probes the minimum Hamming distance is three, so a single unknown trit error can be corrected.

## What a probe reads

Write an outer line as the three points of the form `x + t d`, with field coordinates represented by balanced trits. Choose one representative of each opposite pair of nonzero probe directions. For a probe r, take the three field dot products with the points of the line, lift each residue to its signed trit, and add them with integer balanced carries. Record the sign of the sum. Reversing a probe changes its sign consistently for every line.

## Proof

If r has nonzero dot product with d, the three residues run through all three trits and sum to zero. Otherwise the three residues coincide and the reading equals their common trit. The plane perpendicular to d contains four projective directions. Since x and d are independent, exactly one of those four is also perpendicular to x. The other three give the nonzero readings, called the support. Conversely, any three of the four directions in a plane form a possible support. Indeed, choose d normal to the plane and choose x perpendicular to the omitted direction but outside the span of d. The two opposite lines with this support have opposite readings. Two nonzero signed readings determine their line by intersecting the two corresponding affine planes.

For lines with different probe planes, the supports overlap in at most one position, so the signatures differ in at least four positions. In the same plane, distinct supports overlap in two positions. If both signs agreed there, the two readings would reconstruct the same line. Thus the signatures differ in at least three positions. For identical supports a single nonzero sign fixes the choice between the two opposite lines: the omitted direction specifies a one-dimensional subspace for x modulo d, with two nonzero choices. Opposite lines differ in exactly three positions. This proves the claimed minimum distance. It guarantees unique decoding after one substitution, or after any two known erasures.

Three coplanar erasures can hide the entire support of an opposite pair. Three independent erasures cannot hide all differences: a difference of size three lies in a single plane, and a larger difference survives. Hence omitting the three coordinate axes gives an explicit working design. Of the 286 triples of directions, 52 are coplanar (four triples per plane, thirteen planes), leaving 234 working designs.

Finally consider any four erasures. If three are coplanar the preceding collision applies. Otherwise split the four into two pairs. The planes spanned by the pairs intersect in a fifth direction. Each pair together with that fifth direction is a possible support. Choose the signs of the two outer lines to agree in the fifth direction. All their readings on retained directions now agree, proving the lower bound. Further erasures preserve this collision.

## Reproduce

From the repository root run `python3 verify_carry_probes.py`. The verifier uses the existing balanced-ternary engine for readings. Python indices and counts enumerate the finite families. It checks all 5,356 line pairs, all 8,192 fixed probe subsets and the geometric criterion for every triple of erasures.

| Differing readings | Line pairs |
|---:|---:|
| 3 | 364 |
| 4 | 1,404 |
| 5 | 1,404 |
| 6 | 2,184 |

The ten-probe bound assumes the probes are selected before seeing their readings. The single-error guarantee uses all thirteen probes.
