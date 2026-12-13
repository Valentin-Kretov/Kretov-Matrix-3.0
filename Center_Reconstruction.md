# Reconstructing the Center of the Kretov Matrix

**Author:** Valentin Alexandrovich Kretov  
**Project:** Kretov Matrix 3.0  
**ORCID:** https://orcid.org/0009-0008-8133-6169

## Result

Delete the center of the 27-node Kretov Matrix cell and every equilibrium triple containing it. Erase the coordinates of the 26 surviving nodes. The 44 surviving triples uniquely determine all 13 opposite pairs. Adding one center to those pairs restores exactly the 13 deleted triples.

## Definitions

A node has three coordinates drawn from `−`, `0`, and `+`. The center is `(0,0,0)`. Reversing every sign gives the opposite node.

Addition is performed separately in each coordinate. Zero leaves a sign unchanged, equal nonzero signs retain their sign, and opposite signs sum to zero.

An **equilibrium triple** is a set of three distinct nodes in which the sum of any two equals the opposite of the third. In each coordinate, the three entries must therefore be either three zeros or one occurrence each of `−`, `0`, and `+`. These patterns also suffice for equilibrium.

## Proof

### 1. Identify the six elementary poles

An elementary pole has exactly one nonzero coordinate. The poles can be recognized after their coordinates have been erased by counting the surviving triples through each node.

| Nonzero coordinates | Nodes | Triples per node before deletion | Triples per node after deletion |
|---:|---:|---:|---:|
| 1 | 6 | 9 | 8 |
| 2 | 12 | 6 | 5 |
| 3 | 8 | 4 | 3 |

To obtain the counts, fix a noncentral node. At each zero coordinate, the two partners have three ordered choices: `(0,0)`, `(+,−)`, or `(−,+)`. At each nonzero coordinate, they have two choices: zero and the opposite sign, in either order. Multiply the numbers of choices and divide by two because exchanging the partners gives the same triple. Deleting the center removes exactly one triple through each node, the triple containing its opposite.

Thus the six nodes occurring eight times are precisely the elementary poles. The incidence counts also give the number of surviving triples: `(6 × 8 + 12 × 5 + 8 × 3) / 3 = 44`.

### 2. Recover the three opposite pole pairs

Fix an elementary pole. Each of the four poles on the other two axes shares a surviving triple with it. For example, `(+,0,0)` and `(0,+,0)` share a triple with `(−,−,0)`.

The opposite pole on the same axis shared just one triple with the chosen pole, and its third member was the center. Among the five other elementary poles, the unique one that never occurs with the chosen pole is therefore its opposite. This recovers the three axes from the surviving triples alone.

### 3. Recover the remaining nodes and their opposites

On each recovered axis, choose one pole to label `+` and the other to label `−`. For any of the 20 remaining nodes, inspect which of the two poles shares a surviving triple with it.

| Poles sharing a triple with the node | Recovered coordinate |
|---|:---:|
| Both poles | `0` |
| Only the negative pole | `+` |
| Only the positive pole | `−` |

The table follows from the coordinate patterns for equilibrium. A pole cannot share a triple with a node carrying the same nonzero sign on its axis. In each permitted case the third node is determined coordinate by coordinate. That triple survives deletion because a node with two or three nonzero coordinates cannot be the opposite of an elementary pole.

Applying the table on all three axes recovers every node address. Pair each address with its sign reversal. Reordering the axes or exchanging the pole labels on an axis preserves the resulting pairs of node identities.

Finally, insert one center and form a triple with each of the 13 recovered pairs. A triple through the center requires its other two members to be exact opposites, so these are precisely the deleted triples. This completes the reconstruction.

## Scope

The result establishes a structural property of the specified finite cell. The surviving equilibrium relations retain enough information to determine exactly how the center was connected, even after its incident triples and all coordinate labels have been removed.

## Full reconstruction from ternary readings

The shell retains enough information to recover all 27 states and all 57 equilibrium triples, including the 13 triples that passed through the deleted center.

A **reading** assigns one sign to each of the 26 shell nodes. It is admissible if, on every surviving triple, its three signs are either all zero or all different. The reconstruction receives only the 44 triples with anonymous node labels.

### Why there are exactly seven readings

The six elementary poles and their three opposite pairs can be identified from the shell as shown above. Two poles on different axes belong to a common shell triple. They therefore cannot receive the same nonzero sign.

At least one axis must have zero on both poles. Otherwise, choosing one nonzero pole from each of the three axes would give three signs drawn from `−` and `+`. Two poles on different axes would then share a nonzero sign, which is impossible.

Write `e` and `−e` for the poles of an axis on which the reading `f` vanishes. Take any elementary pole `p` on either remaining axis. Choose a pole `q` on the other remaining axis and let `r` complete their equilibrium triple. In the following construction, adding `e` or `−e` fills an unused coordinate. Define `q' = q + e` and `r' = r − e`.

- The triple `(q', −q, −e)` gives `f(q') = −f(−q)`, since `f(−e) = 0`.
- The triple `(r', −r, e)` likewise gives `f(r') = −f(−r)`.
- Both `(p, q', r')` and `(−p, −q, −r)` are surviving triples. Two admissible signs determine the third uniquely, and reversing all signs preserves equilibrium. The preceding two equalities therefore give `f(p) = −f(−p)`.

Every opposite pole pair thus receives opposite signs. If one axis carries nonzero signs, it carries both `−` and `+`. Neither sign can then occur on a pole of another axis. The values on the poles determine the rest of the reading: each two-coordinate node completes a triple with two poles, and each three-coordinate node completes a triple with a two-coordinate node and a pole.

The admissible readings are therefore exactly the constant zero reading and the three coordinate readings with their sign reversals. Each of these seven satisfies all 44 shell triples.

### Recovering the missing state

Denote the seven readings by `O, A, −A, B, −B, C, −C`, where `O` always returns zero. Three readings are jointly admissible when their outputs form an equilibrium triple at every shell node. Allowing repeated readings, the complete list, up to order, is:

- `(O, O, O)`
- `(O, A, −A)`
- `(O, B, −B)`
- `(O, C, −C)`

To see why the list is complete, take two readings from different axes. Some shell node gives `+` on both, which rules out any third reading. Repeating a nonzero reading fails for the same reason. An opposite pair requires a third reading that is zero wherever the pair takes opposite nonzero values; among the seven readings, only `O` meets that requirement.

A state consistent with these four relations must therefore have the form

`(0, a, −a, b, −b, c, −c)`,

with `a`, `b`, and `c` independently drawn from `−`, `0`, and `+`. This gives exactly 27 states. Evaluating the seven readings on the 26 shell nodes produces 26 distinct states. The unique missing state is `(0, 0, 0, 0, 0, 0, 0)`.

Finally, three distinct reconstructed states form an equilibrium triple exactly when their outputs satisfy equilibrium in every reading. Since the readings include all three coordinate projections, this recovers precisely the original 57 triples.

### Reproduce the check

Run the [full reconstruction verifier](./verify_cell_reconstruction.py) from the repository root with Python 3:

```sh
python3 verify_cell_reconstruction.py
```

Expected output:

```text
44 shell triples -> 7 readings -> 27 states.
All 57 triples match, including all 13 through the recovered center.
```

The verifier passes only the anonymous shell triples to the reconstruction. It uses the original coordinates separately to check the identity of every recovered triple. The result concerns the equilibrium structure of this finite cell. Identifying a unique ternary addition law requires further conditions.
