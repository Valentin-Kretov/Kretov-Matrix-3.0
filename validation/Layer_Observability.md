# Reconstruction of a trit field from the middle layer

Kretov Matrix 3.0 · Framework by Valentin Alexandrovich Kretov

**Theorem.** Exactly seven scalar trit fields on the 26 shell addresses satisfy exact balance on all 44 equilibrium triples. Any such field can be identified by reading two specified middle-layer nodes in the same snapshot. Under the eight middle-layer equations alone, the middle layer admits 69 fields and requires five readings in the worst case.

## Assumptions

An address is a nonzero vector of three balanced trits. Its layer is its number of nonzero coordinates. An equilibrium triple consists of three distinct addresses whose coordinatewise integer sum is zero. At a single instant, assign one scalar trit to each address. Impose zero integer sum on the three assigned values for every triple under consideration. This last condition is an assumption on the observed field. The allowed value patterns are the all-zero triple and the six permutations of minus, zero and plus.

## Finite proof

The [verifier](verify_layer_observability.py) enumerates unordered equilibrium triples, then enumerates fields by assigning one value at a time. At each step it tries every trit still consistent with the patterns at that node. It discards a branch only when an incident constraint has no compatible assignment. Every complete solution is therefore reached exactly once.

The 12 middle-layer addresses form eight triples, with two incidences per address. The eight equations admit 69 fields. Among all five-address sets, 384 distinguish all 69 by their readings. One such set is `++0`, `+-0`, `+0+`, `+0-`, `-+0`. For every four-address set, at least three fields agree on four zero readings. Following the all-zero branch gives the same lower bound for adaptive strategies.

Of the remaining triples, 24 have layer profile (1,2,3) and 12 have profile (1,1,2). Applying all 44 equations yields:

| Extensions to the whole shell | Middle-layer fields |
|---:|---:|
| 0 | 62 |
| 1 | 7 |
| 2 or more | 0 |

For address (x,y,z), the seven global fields are zero, x, -x, y, -y, z and -z. Each satisfies every equation by coordinatewise balance. Exhaustive enumeration verifies that the list is complete.

| Field | Reading at `++0` | Reading at `+0+` |
|---|:---:|:---:|
| zero | 0 | 0 |
| x | + | + |
| -x | - | - |
| y | + | 0 |
| -y | - | 0 |
| z | 0 | + |
| -z | 0 | - |

All seven pairs are distinct. One trit has only three possible readings, so two simultaneous readings are optimal under the full equations.

## Different observation times

The theorem reconstructs the snapshot at the time of the middle-layer readings. If successive fields may vary freely among the seven solutions, a later reading of zero at the inner anchor `+00` permits five fields (zero, y, -y, z and -z). Either nonzero reading there permits one. At the corner `+++`, zero permits one field and either sign permits three. A temporal reconstruction requires a specified relation between snapshots. The finite object reconstructed here is the scalar shell field.

Run from the repository root with assertions enabled:

```sh
python -m validation.verify_layer_observability
```

[Preceding layer count](Shell_Triple_Layers.md)
