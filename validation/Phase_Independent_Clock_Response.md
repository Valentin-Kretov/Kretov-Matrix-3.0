# A phase-independent change of period in the Kretov Matrix shell

**Framework.** Kretov Matrix 3.0, originated by Valentin Alexandrovich Kretov. This note concerns the synchronous rule in `dynamics/ternary_automaton.py` on the labelled dual-tetrahedral cell in `geometry/cell.py`. The numerical center is fixed at zero. Each free shell site takes the negative sign of the sum of its neighbors. All state updates in the verifier use the project's balanced-ternary operations directly or via their exact transition tables.

## Two ticks of intervention suffice

Start the shell at zero. Impose the periodic word `+0-0` on `X:ac` and its negative on its antipode. Keep this reference on throughout the experiment. Read `E:+:ac` once per update. After the shell enters its periodic regime, hold `X:ab` and its antipode at opposite nonzero trits for two ticks. Then release both sites to the original update. Release here means ordinary free evolution.

**Finite theorem.** For every initial phase of the reference, every intervention phase of the attained cycle and either orientation of the intervention, the least period of the receiver changes from two to four. Writing D for the original nonzero reading, the words up to cyclic rotation are D0 before and D000 after release. D keeps the same sign. Continuing the clamp gives the same local cyclic word. A single tick of intervention can yield either period. Two ticks are minimal for the stated guarantee in this protocol.

The verifier obtains each orbit by stepping the original cell until the full state and reference phase repeat. It then tests all four initial phases, each attained cycle phase, both signs and the three durations zero, one and two. The count of changes per four ticks falls from four to two. The fraction of nonzero samples falls from one half to one quarter. The late reading under continued reference drive therefore retains information about a past intervention even when the extra constraint has been removed. The reference is externally supplied.

## Constant-source census

Choose one of 13 antipodal axes for the static source, a different axis for the reference and one of the remaining 22 sites as receiver. These give 3,432 placements per input class. In the control the static sites are held at zero. In the test they are held at opposite nonzero trits. Prepare each from the empty shell with only the static boundary applied until stationary, then switch on the reference. All 13 source preparations become stationary. The separate release experiment above starts with freely evolving intervention sites.

The input classes cover all primitive zero-sum words of lengths two through four, up to cyclic shifts and simultaneous sign inversion. These equivalences are verified against the full word list. Every shift and both polarities are tested. Global sign symmetry also covers reversing the static source when the reference polarity is reversed. Periods are measured only on exact recurrent states. A preserved ratio requires active readings on both preparations for every tested start.

| Reference word | Active at every start in both preparations | Stable period change 2 to 4 | Stable period change 4 to 2 |
|---|---:|---:|---:|
| `+-` | 684 | 0 | 0 |
| `+0-` | 252 | 0 | 0 |
| `+-00` | 612 | 240 | 24 |
| `+0-0` | 660 | 360 | 0 |
| `++--` | 252 | 0 | 0 |

All phase-invariant, nonunit ratios found here have individually phase-invariant control and test periods. The 624 nonunit placement–input cases were also tested for literal uniform time expansion: a fast word AB, A distinct from B, would give AABB up to cyclic rotation at half speed. No case passes this shape test for every phase, even when only the alternating lengths of runs are compared. A separate enumeration from every one of the 2,391 initially fixed backgrounds, leaving the background free after startup, gives no nonunit phase-invariant period ratio against vacuum for the three-tick word. Some four-tick words admit such ratios.

## Why static sources alone cannot give two different autonomous clock rates here

Let A be the symmetric adjacency matrix of any finite network of such sites, with fixed clamped trits included. For two snapshots define

    F(x,y) = 2 xᵀAy + Σᵢ (xᵢ² + yᵢ²).

For a fixed signed integer neighbor sum h, the function z² + 2hz on the three trits has the unique minimum at the negative sign of h. The update therefore selects the unique admissible minimizer of F(y,z) with respect to z, since free sites minimize separately. A snapshot two ticks earlier satisfies the same clamps. By symmetry, F(y,z) is strictly less than F(x,y) unless z equals x. The state space is finite. Hence every autonomous orbit eventually repeats after one or two ticks. The same proof allows pins that repeat every two ticks. Every stationary, time-independent readout of the snapshot then has period at most two. Two nonconstant such clocks have equal periods. The proof assumes symmetric coupling, synchronous updates and the specified trit rule throughout the network.

There is also a shape restriction for the four-tick reference `+0-0` on this bipartite shell. Label a site by its side of the partition E or R and a tick by its parity. Each neighbor update preserves the combination of these two parities along a signal path. On one of the two resulting sets of site-time pairs, the reference sites only supply zero. With the identical initial state and other static clamps, all readings on this set agree by induction with a comparison shell in which the reference is held at zero forever. The preceding theorem makes each temporal parity of this comparison shell eventually constant at a fixed site. Thus at least one temporal parity of every driven receiver becomes constant. A genuine period-four word AABB with distinct trits varies on both temporal parities and is impossible under this reference. This statement holds for arbitrary initial shell states and static trit clamps disjoint from the reference.

## Reproduction and interpretation

Run the checks from the repository root with Python 3.10 or later and NumPy, with assertions enabled.

| Experiment | Reproducible result | Verification script |
|---|---|---|
| Two readings along one route | A stagger of one tick distinguishes all 3,721 recurrent balanced snapshots along a six-edge walk from `E:+:ab`. Five edges cannot suffice from that start. | [Staggered clock readout](verify_staggered_clock_readout.py) |
| Arrival of one impulse | In 6,144 balanced-background comparisons where the receiver remains active in both trials, 672 first responses arrive two ticks later than in the empty shell. The other 5,472 arrive together. | [Clock onset](verify_clock_onset.py) |
| Periodic forcing | With the reference `+0-` maintained at opposite ports, every initial shell reaches a period-three or period-six orbit within 24 ticks for the specified starting phase. | [Driven periods](verify_driven_periods.py) |
| Phase-independent response | Two ticks of intervention suffice to switch the local reading from D0 to D000 under continued `+0-0` reference drive. | [Static source and finite intervention](verify_static_clock_source.py) |

```sh
python -m validation.verify_staggered_clock_readout
python -m validation.verify_clock_onset
python -m validation.verify_driven_periods
python -m validation.verify_static_clock_source
```

The census proves a property of the specified finite automaton under prescribed boundary conditions. It establishes persistent phase-independent frequency selection and supplies a control that separates it from uniform time scaling. A physical source law, an autonomous clock with a source-dependent rate and a quantitative gravitational redshift remain separate claims.
