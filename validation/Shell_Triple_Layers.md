# Layer profiles of the 44 equilibrium shell triples

Kretov Matrix 3.0 · Valentin Alexandrovich Kretov

Take the 26 nonzero trit addresses. An equilibrium triple consists of three distinct addresses whose coordinatewise sum is exactly zero in balanced integer arithmetic. Triple order is immaterial.

Define the layer of an address as the number of its nonzero coordinates. This equals its distance from the origin on the Cartesian grid with one unit coordinate change per edge. The grid has 54 edges. The implemented dual-tetrahedral incidence graph has 50 edges and uses its own graph distances.

| Layers of the three addresses | Number of unordered triples |
|---|---:|
| 1, 1, 2 | 12 |
| 1, 2, 3 | 24 |
| 2, 2, 2 | 8 |
| **Total** | **44** |

**Consequence.** Requiring all three addresses to occupy the same coordinate layer retains exactly eight triples, all from layer two. The retained triples contain no address from layer one or layer three. This selection therefore discards part of the original incidence data. A timing interpretation requires a separate observation rule.

**Finite verification.** The accompanying script enumerates every unordered triple of distinct shell addresses once, applies the existing exact equilibrium predicate and counts its layer profile with balanced trits. Run from the repository root:

```sh
python -m validation.verify_shell_layers
```

[Verification script](verify_shell_layers.py)
