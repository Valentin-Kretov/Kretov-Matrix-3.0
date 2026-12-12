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
