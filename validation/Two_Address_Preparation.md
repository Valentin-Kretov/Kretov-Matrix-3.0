# Two addresses suffice to prepare a persistent propagation delay

**Kretov Matrix 3.0** · Research framework by Valentin Alexandrovich Kretov.

Starting from the all-zero shell, two controlled addresses suffice to prepare each of six stationary backgrounds that delay an independent signal. One fixed address cannot prepare any of the six, even with an arbitrarily long finite drive. For one explicit preparation the time between two other addresses increases from four ticks to eight. The increase persists for either probe sign and either transmission direction.

## Model and measurement

Use the [labelled cell](../geometry/cell.py) and the [synchronous update](../dynamics/ternary_automaton.py). The center stays at zero. Each shell trit becomes the negative sign of the sum of its neighbors. The targets are all antipodally balanced fixed shells with seven nonzero opposite pairs. The fixed-background enumeration gives six targets.

An address is one named shell node. For the two-address protocol, write one sign at each selected address at tick 0 and retain those signs immediately after the update at tick 1. Beginning with the transition to tick 2, every node evolves freely. A probe is a separate trial on a copy of the prepared background. Write one sign once at a neutral port and record the first tick at which another neutral port differs from its background trit.

## Preparation and readout

Hold a minus at E:+:ab and a plus at E:+:cd at ticks 0 and 1. The shell reaches a target at tick 3. From this point the probe can start after any waiting time.

| Probe between E:+:ac and E:+:bd | Vacuum | Prepared shell |
|---|---:|---:|
| Forward, positive | 4 | 8 |
| Forward, negative | 4 | 8 |
| Reverse, positive | 4 | 8 |
| Reverse, negative | 4 | 8 |

## Exhaustive proof of the minimum

For each of the 26 possible single addresses, begin with the vacuum and close the reachable set under one update followed by each of the three possible writes at that address. Free evolution is included because a write can retain the trit just computed. Every finite drive and its subsequent free trajectory lie in this closure by induction on the number of ticks. All 26 closures are disjoint from the six targets.

For the upper bound, choose an unordered pair of addresses and either sign independently at each. This gives 1,300 two-tick preparations. Follow each released trajectory to a target or to a repeated state. Exactly 18 preparations succeed, three per target. Twelve successful edge-node pairs reach a target at tick 3. Six successful intersection-node pairs reach a target at tick 2. Together with the one-address exclusion, this establishes a minimum of two controlled addresses for each target.

For each target the verifier also checks every unordered pair of its 12 neutral ports against the same pair in vacuum. It counts a delay when all four first-arrival times are finite, equal and greater than the vacuum time. Each target has ten such pairs with two extra ticks and four with four extra ticks. Across the six targets this gives 60 and 24 background/port-pair combinations respectively.

## Reproduction and scope

From the repository root, using standard Python with assertions enabled, run

```sh
python -m validation.verify_two_address_preparation
```

The [verifier](verify_two_address_preparation.py) imports the existing [fixed-background enumeration](verify_event_distances.py) and uses the project's balanced-ternary update for every state transition. Integer counters report steps and cardinalities. The result establishes preparation, persistence, minimal control and readout of a delay in this finite fixed-center automaton. Its possible interpretation as physical mass or gravity remains open.
