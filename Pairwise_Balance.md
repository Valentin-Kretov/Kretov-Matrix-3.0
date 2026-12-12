# Pairwise balance and dynamics of the 13-pair shell

**Framework:** Kretov Matrix 3.0, originated by Valentin Alexandrovich Kretov ([ORCID](https://orcid.org/0009-0008-8133-6169)).  
**Research note:** 12 December 2026.

In the repository's synchronous 27-node cell, a balanced shell can change at every step while all 13 opposite pairs keep zero resonance. This note gives a lossless description of that motion and classifies its long-term behavior. The result concerns the [labelled cell](geometry/cell.py) and the [fixed-center update](dynamics/ternary_automaton.py). The center trit is clamped at zero throughout the calculation. The historical phase-dependent automaton and the author's interpretation of the Absolute are outside the scope of these counts.

## What survives cancellation?

For trits $a,b$ with signed values $-1,0,+1$, read the original resonance and directed difference together:

`r = sign(a + b)` and `d = sign(a - b)`, where `sign` returns `-`, `0`, or `+`.

The sign is taken after exact signed addition. Applying the same pair of operations to $(r,d)$ recovers $(a,b)$ in all nine cases. In particular, the three ordered pairs $(-,+),(0,0),(+,-)$ all have zero resonance, with directed differences $-,0,+$ respectively. For any balanced pair the inverse is $(a,b)=(d,-d)$.

Choose one endpoint in each opposite pair and keep that orientation throughout. A balanced shell has four vertex, six edge and three intersection differences. These 13 trits specify all 26 shell trits. Reversing the orientation of a pair changes its coordinate sign and leaves the represented shell unchanged.

## Why the reduction works through time

The baseline update at a shell node takes the negative sign of the exact sum of its neighbors. The opposite-node map pairs each neighborhood with the opposite neighborhood. On a balanced shell the two sums are negatives of each other, hence the updates are also opposite. The 13-trit description therefore remains exact on every step.

Write $e$ for the six edge coordinates and $v$ for the other seven coordinates. With the center fixed, every shell connection joins an edge node to a vertex or intersection. The synchronous update has the form

$$
T(e,v)=(f(v),g(e)).
$$

This factorization follows from adjacency. The verification script tabulates both functions using the repository update on every input to each side. The unused side can be initialized to zero because it contributes no neighbors to the side being read.

## Why fixed configurations count two-cycles

Take two distinct fixed configurations $(e_A,v_A)$ and $(e_B,v_B)$. The mixed state $(e_A,v_B)$ maps to $(e_B,v_A)$ and then back. Conversely, for a two-cycle $(e,v)\leftrightarrow(e',v')$, the crossed states $(e,v')$ and $(e',v)$ are fixed. These constructions invert one another up to exchanging the labels. Thus each unordered pair of distinct fixed configurations gives exactly one two-cycle.

## Exhaustive results

| Quantity | Count |
|---|---:|
| Balanced initial configurations | 1,594,323 |
| Fixed configurations | 61 |
| Distinct two-cycles | 1,830 |
| Configurations already fixed or on a two-cycle | 3,721 |
| Initial configurations reaching the cell's polarity cycle | 114,076 |
| Maximum steps to first entry into a fixed point or cycle | 5 |

The count of two-cycles agrees with $61\times60/2=1{,}830$. The polarity cycle exchanges the signs of both tetrahedra while the intersection trits stay at zero. Entry into either phase counts once per initial configuration. Counts use decimal notation for readability.

| First entry at step | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|---:|
| Initial configurations | 3,721 | 224,346 | 362,828 | 494,280 | 439,164 | 69,984 |

## Reproduce

Place [verify_pairwise_balance.py](verify_pairwise_balance.py) in the repository root alongside this note. With Python 3, run:

```sh
python3 verify_pairwise_balance.py
```

The script uses the repository's ternary engine and standard Python libraries. It checks all nine pair inputs, opposite neighborhoods, shell bipartition, and all $3^{13}$ balanced initial configurations. A state enters a cycle of length one or two when applying two successive steps returns that state. The search raises an error if any initial state fails the reported bound or the aggregate counts differ.
