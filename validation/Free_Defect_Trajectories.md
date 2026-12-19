# Where a free defect goes in the Kretov Matrix shell

Kretov Matrix 3.0 is a research framework originated by Valentin Alexandrovich Kretov. This note uses the labelled dual-tetrahedral cell in `geometry/cell.py` and the synchronous update in `dynamics/ternary_automaton.py`. The numerical center is fixed at zero. All field updates use balanced trits and exact signed addition.

## Position and distance

Prepare two identical copies of the shell. In one copy, change a trit once and release it. At each subsequent tick compare the entire state with the untouched, freely evolving copy at the same tick. The defect has a point position precisely when one shell site differs. Zero differences mean the disturbance has disappeared. With several differences its support is a set. No point, center of mass or trajectory is assigned to that set. Distances count shortest shell paths. Paths through the clamped center cannot transmit a change.

## Two free defects approach and cancel

From vacuum, write the repeating word `+0-0` at `X:ac` and the opposite word at its antipode. Each write precedes a synchronous update. Apply five such updates, then two more with the same reference plus a positive write at `X:ab` and a negative write at its antipode. Release all inputs. Call this first free snapshot tick zero. It belongs to a two-cycle. At this phase the trits at P = `E:-:ab` and Q = `E:-:cd` are minus and plus.

Compare three runs, erasing P, Q, or both to zero at tick zero. Everything after erasure follows the ordinary unforced update.

| Free tick | Erase P only | Erase Q only | Erase both in one copy |
|---:|---|---|---|
| 0 | P | Q | Two point differences, distance 4 |
| 1 | `V:-:b` | `V:-:c` | The same two point differences, distance 2 |
| 2 | `E:-:bc`, positive | `E:-:bc`, negative | All 27 trits equal their control values |
| 3 | Three differing sites | Three differing sites | Equal to the control at this and every later tick |

At tick 2 the solo trajectories reach the same site with opposite signs. The joint run returns to its evolving background. It has no remaining positions to which a separation could be assigned. The equality persists by determinism. The routes before contact agree with the solo routes, so this experiment resolves guidance by the prepared background and cancellation upon contact. Approach of the two marks in this run does not demonstrate a mutual attractive force.

The check covers all 24 permutations of the tetrahedral vertex labels and both choices of overall sign. These are symmetry-related cases at the specified phase. In vacuum the same signed unit changes at P and Q produce six changed sites at tick 1 in the joint run, then four at tick 2. On the prepared background, reversing the original sign at either launch site instead of erasing it produces three changed sites at tick 1 even in a solo run. The point criterion and observation times are identical in all runs.

## How long can a defect stay point-like?

For a fixed field B and a one-site edit at p to trit u, only neighbors q of p can change on the next step. If h(q) is the original neighbor sum, their next values are

    -sign(h(q) + u - B(p)).

This gives a finite transition table indexed by the initial site and its replacement trit. Follow the unique changed site until the field rejoins its background, the support spreads, or a previously seen point edit recurs. Repetition certifies indefinite survival.

All 2,391 fixed backgrounds give 124,332 one-site launches. A total of 7,776 remain point-like forever, all eventually alternating between two adjacent sites. No such launch exists on the subset of 61 antipodally balanced fixed backgrounds. Among all fixed backgrounds a point can visit at most four distinct sites before loss of localization or repetition. On balanced fixed backgrounds the sharp bound is three distinct sites and at most four successive point-like snapshots, including the launch. The two maxima need not occur in the same trial.

This census also decides the case of a recurrent balanced background at either phase. Split the shell into the 12 edge sites E and the remaining 14 sites R. Each free update has the form T(e,r) = (f(r),g(e)). A recurrent snapshot takes the E half of one fixed field A and the R half of another fixed field B. One tick exchanges the roles of the two fields. A point edit launched on E evolves on the A field wherever it can differ, alternating E and R on successive ticks. The other half agrees with the unedited background at every tick. Induction gives exactly the point-support sequence from the stationary A experiment. An edit on R uses B instead. This argument also allows the edit to break antipodal balance. Both fixed fields are balanced if the recurrent background is balanced. Thus none of the 193,492 one-site launches on the 3,721 recurrent balanced snapshots remains point-like indefinitely. The 61 fixed fields were explicitly enumerated. The extension to the 3,721 snapshots is an exact reduction.

There is a separate bound for extended patterns. Once both free copies have reached recurrence, the ordered pair of their snapshots repeats after at most two ticks. Any position defined uniquely from those simultaneous snapshots, by the same rule at each tick, can then take at most two values. An extended pattern may survive or oscillate. A path through three or more distinct positions must involve a transient if it is read this way in a single closed cell.

## The smallest persistent support

Fix a stationary B. For each distinct recurrent trajectory of the perturbed shell, take the largest number of sites that differ from B in any recurrent phase. Minimize this peak over the trajectories. This counts changed sites, without imposing connectedness or assuming a particle shape.

Each perturbed recurrent snapshot has the E half of some fixed field F and the R half of some fixed field H. One tick exchanges them, by the same bipartition identity. Write e(F) and r(F) for the respective numbers of differences between F and B on E and R. The peak is exactly

    max(e(F) + r(H), e(H) + r(F)).

At least one fixed label differs from B. Each nontrivial label F supplies a lower bound max(e(F), r(F)) on the peak. Choosing H = B attains that bound for F. Hence one finite minimum over fixed fields is necessary and sufficient. If the perturbed shell must be antipodally balanced, the same proof uses just the balanced fixed labels since each antipodal pair lies entirely on one side.

| Stationary baseline | Smallest peak over all perturbations | Smallest peak for balanced perturbations |
|---|---:|---:|
| Vacuum | 6 | 8 |
| Stationary record made by two positive writes at `X:ab` and opposite writes at its antipode, with no reference drive | 3 | 6 |

The second baseline is a separate, simpler preparation from the collision experiment. Its input sites are released after two updates. In the unrestricted case, the optimal one-label profile has widths (6,6) in vacuum, attained by 120 labels, and (3,3) on the stationary record, attained by 16 labels. For balanced perturbations the optimal widths are (8,8) and (4,6), respectively. The verifier constructs and evolves representatives that attain the bounds.

## Reproduction and scope

The [verifier](verify_free_defects.py) requires Python 3 and NumPy. From the repository root run

```sh
python -m validation.verify_free_defects
```

The counting argument uses the full-shell fixed-state and two-cycle classification in `validation/Full_Shell_Dynamics.md`. The verifier rebuilds the two half-step transition tables using the native ternary operations, enumerates every fixed label, and runs the collision directly with the full-state update. Integer array addresses, graph path lengths and reported counts are ordinary exact indices and counts.

These results describe a finite automaton. They supply a trajectory criterion, a direct collision and sharp support bounds. A gravitational interpretation would require a source-dependent law for comparable free probes that retains predictive power beyond this particular preparation and choice of perturbation.
