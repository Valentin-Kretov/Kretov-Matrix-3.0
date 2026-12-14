# Equilibrium triples and Delta(27) in the Kretov Matrix

**Framework and attribution:** Kretov Matrix 3.0, Valentin Alexandrovich Kretov ([ORCID](https://orcid.org/0009-0008-8133-6169)).

The 44 shell triples used in [center reconstruction](Center_Reconstruction.md) are compatible with two distinct composition laws on the same addresses. The laws give identical translated triples, but a four-action sequence distinguishes them.

## Two laws on the same addresses

Use the balanced representatives minus, zero and plus for the field of three elements. Let the first law be coordinatewise field addition. Define the second law by

$$
(a,b,c) \star (u,v,w) = (a+u,\ b+v,\ c+w-av+bu) \pmod 3.
$$

This is a coordinate realization of the finite Heisenberg group Delta(27). To verify the identification, send an address to the upper unitriangular three-by-three matrix over the same field with entries a and b immediately above the diagonal and entry c-ab in the top right. This is a bijection. Matrix multiplication adds the top-right entries and the cross term av, giving exactly the displayed law after converting back. The identity address is 000 and the inverse of x is its sign reversal. Each nonzero x has square equal to its inverse, so it generates the subgroup consisting of zero, x and its opposite. There are 13 such subgroups.

## The same 44 triples

Translate each subgroup by every possible starting address. For a fixed starting address (a,b,c), the translated triple has the form x, x+d, x-d under coordinatewise field addition, with

$$
d=(u,v,w-av+bu).
$$

As (u,v,w) varies, this displacement runs bijectively through all addresses. The two laws therefore produce the **same sets of three labeled addresses**. There are nine parallel translates per direction and 13 directions, hence 117 triples.

Now switch from field addition to the cell's exact equilibrium test. Three distinct addresses form an equilibrium triple when their three trits in each coordinate sum to zero **with carries retained**. A coordinate then consists of three zeros or a permutation of the three different trits. Every such triple is a translated field line, since its three addresses sum to zero modulo three as well. Conversely, a field line fails exact equilibrium precisely when at least one coordinate is uniformly positive or uniformly negative.

The seven permitted coordinate patterns give 7 cubed ordered arrays. Only the all-zero array repeats a row. Removing it and dividing by the six row orders gives 57 distinct equilibrium triples. Exactly 13 contain the identity. Removing those leaves the 44 shell triples.

## A test of action order

Compose x, y, the inverse of x, and the inverse of y in this order, starting at the identity. For coordinatewise addition the endpoint is always 000. For the displayed group law direct substitution gives

$$
x \star y \star (-x) \star (-y)=(0,0,av-bu) \pmod 3.
$$

Taking x = (+,0,0) and y = (0,+,0) gives (0,0,+). Exchanging x and y gives (0,0,-). Of the 729 ordered input pairs, 297 yield zero and 216 yield each of the other two endpoints. Indeed, a zero first planar vector allows all nine second planar vectors; each of the eight nonzero first vectors allows three parallel second vectors. Each planar choice allows nine choices of the last coordinates.

Thus the incidence data reconstruct the equilibrium cell but do not select either composition law. The test distinguishes the laws if x and y can be realized as independently specified actions. Interpreting an endpoint as a physical measurement requires a separate correspondence.

## Reproduction

Run the [exact verifier](validation/verify_delta27_equilibrium.py) from the repository root:

```sh
python -m validation.verify_delta27_equilibrium
```

It checks associativity on all ordered triples of inputs, compares the full sets of labeled triples, independently enumerates equilibrium by exact trit sums, and checks the four-action formula on every ordered input pair. Printed counts use balanced ternary.
