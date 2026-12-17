# First-arrival times on a fixed ternary background

Kretov Matrix 3.0 · Framework by Valentin Alexandrovich Kretov

Use the labelled 26-node shell, its zero center and its synchronous negative-sign update. Fix a stationary field b. A launch changes one shell trit once; every later tick uses the original update. Distances below refer to first observed responses. All local sums use signed balanced integer addition.

## The exact response equation

Write h(v) for the initial sum at the neighbors of v, and d(v,t) for the exact signed difference of the current trit from its background value. Stationarity gives b(v) = -sign(h(v)). Subtraction therefore gives

    d(v,t+1) = sign(h(v)) - sign(h(v) + sum of d(w,t) over neighbors w).

A single change cannot reach v before its shell graph distance from the input. On the zero background equality holds: at each tick all nonzero contributions have the same sign and reach precisely the endpoints of walks of that length. On a nonzero background neighboring changes can fall short of the local threshold.

## Why discarding the trit can lose the triangle inequality

Define a site time as the earliest change at the output over both possible single-trit edits at the input, using infinity if unreachable. Among the 61 antipodally balanced fixed backgrounds only the zero background has finite times for every ordered site pair or symmetry for every pair. On 50 backgrounds the site times violate a triangle inequality; on the other ten nonzero backgrounds some pairs are unreachable and some times are asymmetric.

For a reproducible example specify the positive-tetrahedron edges in order ab, ac, ad, bc, bd, cd by the word `-0000+`, the positive vertices a, b, c, d by `++--`, and intersections ab, ac, ad by `-00`. Assign the opposite trit at every antipode. Set A, B and C to E:+:ac, E:+:ad and E:+:bd respectively. All three background values are zero.

| Launch and read the indicated sign | A to B | B to C | A to C |
|---|---:|---:|---:|
| + | 2 | 6 | 8 |
| - | 6 | 2 | 8 |

Taking the fastest reading for each leg yields 8 > 2 + 2. The two fast legs require opposite trits at B.

## Directed triangle theorem for threshold events

An event names one site and a target trit different from its background. An upward target is reached at or above the target; a downward target is reached at or below it. To launch P, set just its site to its target. Let t(P,Q) be the earliest tick at which Q is reached, including tick zero. An unreachable event has infinite time. There are 52 events per background.

For every fixed background, t(P,R) ≤ t(P,Q) + t(Q,R). To prove this, order fields coordinatewise by minus < zero < plus. A single update reverses this order, since neighbor sums are monotone and the output is their negative sign. Starting from a single upward edit, the trajectory thus lies above the fixed background at even ticks and below it at odd ticks. The inequalities reverse for a downward edit. When Q is reached, the entire field dominates the clean Q launch in the upward case, or lies below it in the downward case. After each further tick the comparison reverses. At the tick when the clean Q trajectory reaches R, its deviation at R is nonzero and points in exactly the direction of this comparison. The original trajectory has therefore reached R by that tick. This proof includes threshold overshoot.

Reachability is transitive. On each mutually reachable class the half-sum of the two directed times is a metric. Its triangle inequality follows by adding the two directed inequalities. Simultaneous zero times in both directions force identical events: distinct sites cannot be reached at launch, and different thresholds at a single site cannot both dominate each other. The metric concerns two separately prepared launches.

## Reproduction and scope

From the repository root run `python -m validation.verify_event_distances` with assertions enabled. The [verifier](verify_event_distances.py) enumerates balanced fixed backgrounds using the shell bipartition, simulates all 52 launches until their full states repeat, and checks all 8,577,088 ordered event triples. There are 495,680 finite two-leg routes. Among those with three distinct sites there are 61,704 equalities and 309,528 strict inequalities. In vacuum there are two mutually reachable classes of size 26; on each of the six tested backgrounds with seven occupied pairs the largest class has size 24. The numerical counts concern these 61 backgrounds. The order proof applies to every fixed background of the update.

[Cell and update assumptions](Full_Shell_Dynamics.md)
