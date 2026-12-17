# Reconstruction, interactions and timing in the dual-tetrahedral shell

**Framework:** Kretov Matrix 3.0, originated by Valentin Alexandrovich Kretov. This finite mathematical study follows [Two-address preparation](Two_Address_Preparation.md).

Two controlled launch addresses identify a stationary balanced shell from first-arrival times alone, up to simultaneous sign reversal. Six addressed center connections suffice to reconstruct an arbitrary *current* balanced shell from five consecutive readings. These are different inverse problems. The first uses paired interventions on copies of the same background. The second uses passive readings from one trajectory.

## Model and reproduction

Use the repository's [labelled cell](../geometry/cell.py) and [synchronous update](../dynamics/ternary_automaton.py). The shell has 8 vertex addresses (V), 12 edge addresses (E) and 6 intersection addresses (X). An antipodally balanced state assigns opposite trits to opposite addresses. Its 13 independent trits specify 1,594,323 configurations. The numerical center is clamped at zero except in the explicitly identified active-center experiment. The author's ontological center and gravitational projection have a wider meaning.

Run the following from the repository root with standard Python. State updates use the existing balanced-ternary engine. Counts, times, indices and graph distances in the tables are ordinary integer readouts.

```sh
python -m validation.verify_tetrahedral_routes
python -m validation.verify_prepared_geometry
python -m validation.verify_pair_readouts
python -m validation.verify_pinned_pairs
python -m validation.verify_shell_reconstruction
python -m validation.verify_background_readout
```

## From prepared sources to delayed signals

In each of the 18 successful two-tick preparations, the two sources have complementary letter pairs, opposite signs and the same address type (E on one tetrahedron, or X). Distances here use the shell graph with the clamped center removed. An address equidistant from the two sources stays zero. At each other address the nearer source determines its sign, reversed once per edge. It first acquires that sign at its distance from the nearer source, then retains it. Direct verification through the fixed point gives 12 neutral addresses and seven of each sign. Preparation ends at tick 2 for X sources or tick 3 for E sources.

The neutral addresses form four paths. With complementary letter pairs p and q, one path is E:+:p, X:q, E:-:q. For endpoints on two paths with complementary labels, like-positioned ends have arrival time 8 (vacuum 4), an end and a middle have time 7 (vacuum 5), and two middles have time 8 (vacuum 6). No other pair has a positive delay equal in both directions for both signs. The verifier checks 1,188 preparation/port-pair combinations: 252 delayed and 936 others. Each distinct prepared background appears three times. [Verification](verify_prepared_geometry.py)

## What symmetry requires of a route

Consider a local route selecting one address at each step. An address selection equivariant under vertex relabeling must be fixed by all relabelings preserving both specified endpoints. Induction gives this condition at every step. Enumerating all 24 relabelings and restricting paths to those fixed addresses gives an invariant shortest path for each of the 325 unordered shell pairs. Removing the center from that restricted graph disconnects 115 pairs, including all 13 antipodes. This statement concerns individual routes. The stronger shortest-path statement below allows every route.

| Antipodal class | Pairs | Full-graph distance | Shortest paths per pair, all through center | Shell-only distance | Shortest bypasses per pair |
|---|---:|---:|---:|---:|---:|
| V | 4 | 2 | 1 | 6 | 12 |
| E | 6 | 4 | 9 | 6 | 12 |
| X | 3 | 2 | 1 | 6 | 8 |

A graph path through the center does not imply signal propagation through a clamped trit. For a balanced shell, any scalar readout invariant under exchanging antipodes and odd under global sign inversion must be zero: these two transformations give the same input but opposite output signs. The resonance table also gives a unique complement for a trit a: the unique b with zero resonance is the inversion of a, equal to the directed difference of zero and a. A signed marker at one tetrahedral vertex has a unique four-trit additive edit that transfers it to a specified different vertex: cancel the original sign at the source and restore it at the destination. This constructs a specified move; selecting a destination requires a transition rule. [Verification](verify_tetrahedral_routes.py)

## An isolated pair: early history, late assays and active-center readings

There are 27 inputs: vacuum and 26 oriented single-pair excitations. With tick zero hidden, three passive sensors suffice in one run. For example, use V:-:a, X:ab and X:ac at ticks 1, 2 and 3. Exactly 96 triples succeed by tick 3. Three sensors at ticks 1 and 2 distinguish at most 25 inputs. Even over the entire subsequent trajectory, one or two sensors distinguish at most 9 or 21. The numbers of distinct full snapshots at ticks 0 through 5 are 27, 27, 27, 21, 11 and 11. All inputs are periodic by tick 4 with period at most two.

Alternatively prepare identical copies and superpose a known balanced reference at tick zero using signed resonance addition at each address. Read two consecutive late phases, without their order. The best one and two fixed references distinguish 16 and 22 inputs even with full shell readings. Of the reference triples, 216 distinguish all 27. One working triple uses the positive endpoints E:+:ab, E:-:ab and X:ab. For this triple it suffices to read E:+:ab, E:+:ac and E:+:ad in the two late phases.

In a separate experiment the center follows the same update as the shell. Assign the 13 axes distinct three-trit codewords up to inversion. In each of three reset experiments erase the chosen endpoint for a positive code digit, its antipode for a negative digit, and neither for zero. Read the center at tick 1, or the inverse tick-2 reading if tick 1 is zero. The three readings distinguish all 27 inputs. Two reset experiments cannot suffice: even restricting to the 14 oriented V/X inputs, each reset leaves vacuum, a balanced pair or one nonzero trit. The first two cases give a silent center; a lone V/X trit gives one of two alternating traces starting at tick 1, since walks to the center have odd length and can backtrack. Thus two trials separate at most nine of these 14. [Verification](verify_pair_readouts.py)

## Simultaneous probes and equilibrium costs

For each of 624 ordered, oriented launches on different axes, compare the joint trajectory with the pointwise resonance sum of the two single trajectories. The first discrepancy occurs at tick 2 in 132 trials, at tick 3 in 60, and never in 432. The 336 launches on different sides of the E versus V/X partition never interact by this criterion: the two excitations occupy opposite sides at every tick. No nonzero-tick difference between the joint and source-only trajectories is supported on exactly the two source endpoints.

As a separate test, weight each node by the absolute signed-integer difference between joint and source-only trits. Compare the normalized cumulative weight within each shell-graph distance of the source axis with the probe-only control. A profile counts as inward if every cumulative fraction is at least the control value and at least one is larger. Zero total is recorded separately. An inward shift occurs only at tick 3 in 12 trials. The example E:+:ab and E:+:cd has near-axis weight 2 of 2 versus 6 of 10 in the control, with zero weight on the axis itself. At late times the profile always equals the control in 336 trials, is outward in 156, alternates between equal and outward in 48, and vanishes in 84. This test distinguishes relative concentration from material transfer. [Verification](verify_pair_readouts.py)

For a static cost comparison define H as half the sum of squared node values plus the sum of products across undirected edges. A local trit minimizes its contribution at the negative sign of its neighbor sum. Compute sector minima with oriented pair A pinned, with B pinned, with both, and with neither. The difference H(AB) + H(empty) - H(A) - H(B) is zero for 222 of 312 unordered oriented combinations and three for 90. The free minimum is -14. Single-axis minima are -14 for V/E and -13 for X. Enumeration tries all six independent E trits and minimizes each of the seven other trits separately. These are static constrained costs; synchronous trajectories may cycle. [Verification](verify_pinned_pairs.py)

## Exact reconstruction from differences

On one tetrahedron the six edge comparisons put the four vertex trits into ordered levels. They give 51 patterns for 81 words. The resonance sum of the minimum and maximum occupied levels resolves every ambiguity: for two levels it distinguishes the three possible level pairs, for one it returns that level, and three levels already determine the word. One extra trit is necessary in the worst case.

On the balanced shell the addressed differences from the numerical center reveal seven independent V/X trits R. Each remaining E trit compares against three known neighbors. Two values can be indistinguishable only if those neighbors all have the same nonzero sign. At most three independent E addresses can be ambiguous: unless all four vertices of one tetrahedron have the same nonzero sign, at most three of its edges have matching nonzero endpoints. In the remaining case only one intersection per opposite pair can supply the needed third sign.

| Number of possible initial shells | Histories at tick 0 only | Histories with the next center-connection readings |
|---:|---:|---:|
| 1 | 1,202,499 | 1,563,943 |
| 2 | 159,084 | 14,328 |
| 3 | 0 | 300 |
| 4 | 16,686 | 192 |
| 7 | 0 | 8 |
| 8 | 864 | 0 |

All link differences are read at tick 0. For the last column only the addressed center connections are needed at tick 1. In the factorization T(E,R) = (f(R),g(E)), two consecutive R readings give the full state at the second tick. Any initial ambiguity remaining at that point persists as ambiguity about history, since the current states have merged. The static maximum of eight requires two additional trits of arbitrary coding; this bound alone does not construct two physical sensors.

With passive readings restricted to the center connections, four independent V and any two of three independent X channels suffice to recover the current balanced shell from five snapshots. With one through five snapshots the maximum numbers of compatible current states are 2,187, 9, 9, 2 and 1. Five channels cannot work at any horizon: on the 61 fixed backgrounds their best score is 57 distinct readings. The three successful six-channel sets separate all fixed backgrounds. Two readings suffice in an established cycle, since its phases cross the halves of two fixed backgrounds. [Verification](verify_shell_reconstruction.py) · [Balanced-cycle decomposition](../Pairwise_Balance.md)

## Inverse timing on the 61 fixed backgrounds

For a launch site overwrite that site with plus in one copy and minus in a second copy of the same background. At every shell address record the first tick at which the two trajectories differ. Discard the sign of the difference. Simultaneous inversion of the entire background exchanges and inverts the two experiments, preserving every first-difference time. Thus the greatest possible count is 31 identifiable classes (vacuum and 30 inversion pairs).

| Readout horizon | Best one launch site | Best two launch sites | Two-site designs attaining 31 |
|---|---:|---:|---:|
| Tick 1 | 8 | 22 | 0 |
| Tick 2 | 27 | 31 | 48 |
| Entire orbit | 28 | 31 | 60 |

Launch sites E:+:ab and X:ac attain 31 at tick 2. Two sites require four trajectories. Receivers cover the entire shell. Restricting every receiver to the launch antipode gives only five full-history signatures; 54 backgrounds never show an antipodal difference in any of the 26 launches. The early distributed response determines the number of occupied opposite pairs while retaining the global sign ambiguity. [Verification](verify_background_readout.py)

## Geometric interpretation and limits

In a regular centrally inverted pair of solid tetrahedra, a centroidal section parallel to a face gives two oppositely oriented equilateral triangles. Their union is a six-pointed star and their intersection is a hexagon. Along the altitude, measure displacement u in units of centroid-to-vertex distance and let A0 be either central triangle area. By similarity the two areas are A0(1-u)^2 and A0(1+u)^2 for |u| at most 1/3. Their oriented difference is 4 A0 u. This identity reconstructs the position of a chosen section. Choosing a section in response to matter would require a further model rule.

The calculations establish state preparation, observability and specific responses in a finite automaton. They do not derive gravitational acceleration, an inverse-square force, or an identification of the numerical center with the author's Infinite Fullness. A cubic network of copies is a separate choice of geometry. None of the shell results above requires it.
