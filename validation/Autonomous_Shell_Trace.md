# Reading a signed record after complete removal of the drive

Kretov Matrix 3.0, a research framework originated by Valentin Alexandrovich Kretov. This result uses the labelled dual-tetrahedral shell and the synchronous negative-sign update with the numerical center fixed at zero. Time below counts updates of that rule. A released site follows the ordinary update and retains its current trit at the instant of release.

## A phase-independent readout after an arbitrarily long pause

Start from the all-zero shell. Apply the repeating word `+0-0` to intersection site `X:ac` and its negative to the antipode. Begin at any reference phase and wait for recurrence of the full driven state and reference phase. Starting at any tick of that cycle, hold `X:ab` at a fixed sign g and its antipode at the opposite sign for L consecutive updates. Keep the reference on for any further number of updates, including zero, and then release it too. The no-write control applies only the reference.

At any tick t from shutdown onward, read the free edge site `E:+:ab`. Calling its trit r(t), the exact signed-integer readout is

    r(t) + r(t+1) = min(L, 2) g.

The possible records in two consecutive readings are `00` without intervention, `g0` or `0g` for one written tick, and `gg` for any duration of two ticks or longer. The sum uses multi-trit balanced addition. For example, `add("+", "+") == "+-"`, the balanced representation of the integer two. The result recovers the sign and distinguishes zero, one and at least two written ticks without a phase reference. Longer durations share the same record.

The same statement holds for all 24 ordered placements of oriented reference and source intersection sites on distinct antipodal axes. For source `X:ij` the reader is `E:+:ij`. The two driven pairs and the reader are distinct. Under a write of at least two ticks, exactly six individual shell sites each identify the three histories (no write, positive, negative) by one reading for every tested phase. For the example above, `X:ab`, `E:+:ab` and `E:-:cd` hold g. Their antipodes hold the negative. Four of these sites have never been clamped.

### Finite proof covering unbounded times

The verifier uses the original balanced-ternary update. It enumerates starting phases and recurrent reference snapshots. During writing it records the full state, reference phase and duration class (zero, one, at least two). After a key repeats, all future release possibilities have already occurred. From every candidate release it enumerates all subsequent reference-only snapshots through first repetition. From each possible shutdown state it follows the free rule to first repetition. Two consecutive readings are checked in every phase. This covers all integer write lengths, all post-write holding times of the reference and all waiting times following complete shutdown.

With the cutoff defined immediately after a completed update and before any further clamping, every shutdown state in this protocol was already recurrent under the free rule. The no-write class comprises two two-cycles (four distinct snapshots). For a write of at least two ticks, each sign gives one fixed configuration and two two-cycles (five distinct snapshots). The three classes are disjoint. A fresh reference `+0-0` can later be restarted at any phase. In the example the least period at the original receiver `E:+:ac` is one or two for the no-write class and four for either written sign. The intervening free orbit itself has period at most two.

## Control without a reference at any stage

Starting with an empty shell, write arbitrary trits a then b to one site on two successive updates, writing their negatives at its antipode. Release both sites. On the written site the sequence is a, b, a, b, starting with the first free snapshot after the two updates. This holds for all 26 oriented shell sites and all nine ordered words. Recovering the original order requires knowing which phase followed release. Equal trits give a fixed final field; distinct trits give a two-cycle. The whole shell is recurrent within three further free updates.

The shell's bipartition explains the formula. Each tick transfers influence from the edge sites to the complementary sites and conversely. Writes on successive ticks at a single axis occupy distinct site-time parity classes. The update commutes with sign inversion, and zero inputs from a class initially at zero remain zero there. Let F be the stationary shell produced by the word `++` on this axis from vacuum. At a sufficiently late even tick counted from release, the full snapshot equals aF on the side containing the input and bF on the other side. The two factors exchange on the next tick. The verifier checks the full profile, transient and port readings in all 234 trials.

In an antipodally balanced field let M count occupied opposite pairs. If m is this count in F, the time average over two recurrent ticks is

    mean(M) = m (|a| + |b|) / 2.

Here m equals seven for intersection inputs and ten for vertex or edge inputs. These are counts of active model sites. No conversion to particle mass is used.

## A separate test of transmission after shutdown

Prepare `X:ab` from vacuum without a reference, using any two nonzero trits. After recurrence, change one initially neutral site `E:-:ad` to a test trit and read the first deviation from an untouched copy at `E:-:bc`. Repeat in the reverse direction, for each test sign and each recurrent phase. For the empty control the first arrival occurs at tick four. For all four nonzero write words the first arrival occurs at tick eight. The existing stationary-background experiment in `validation/verify_prepared_geometry.py` already contains delayed arrivals; the comparison here includes both static and alternating records.

Repeat using the history of the reference-driven experiment above, after all external drives have been released. The same probe now yields ticks four or eight in the no-write control, and tick eight or no arrival in either written-sign class. Nonarrival is certified by repetition of the joint perturbed and unperturbed states before any deviation at the receiver. The passive record is phase independent; the transmission time also depends on the surrounding state. These outcomes give no universal gravitational delay or physical mass law.

The two outcomes on a written two-cycle belong to consecutive phases of the very same autonomous orbit. The table gives all possibilities for launches on the specified two-port path, in either direction and for either probe sign. The pair count is taken just before injection. Each launch starts in a separate copy of the background.

| History before release | Free background | Occupied pairs at launch | First remote deviation (ticks) |
|---|---|---:|---|
| Reference only | Two-cycle | 2 | 8 |
| Reference only | Same cycle, adjacent phase | 5 | 4 |
| Reference and a sustained write | Fixed state | 7 | 8 |
| Reference and a sustained write | Two-cycle | 6 | 8 |
| Reference and a sustained write | Same cycle, adjacent phase | 9 | Never |

In the last two rows the sign at the passive reader stays fixed. Waiting one tick to launch the same probe changes whether it ever reaches the receiver. Any law assigning a unique transit time from the written sign and the time-averaged occupied-pair count alone would give the same answer for those two phases. This explicit pair of launches rules out that law on this path.

## Arrival order at two receivers

After the drives stop, inject a pair of successive nonzero trits at `E:-:ad`. Compare each receiver with the corresponding site in an unperturbed copy at the same tick. The entries are the possible ordered pairs of first-arrival times, measured from the first launch.

| Prior preparation | Ticks at `E:-:bc` and `E:+:ad`, respectively | First receiver |
|---|---|---|
| Reference only | (4, 6) or (5, 6) | `E:-:bc` |
| Reference and a sustained write of either sign | (8, 6) or (9, 7) | `E:+:ad` |

These addresses use reference `X:ac` and source `X:ab`. The [arrival verifier](verify_relational_arrivals.py) checks all four two-trit probe words, every recurrent launch phase and the four corresponding receiver arrangements for each of the 24 ordered reference/source placements. A common order-preserving change of tick units preserves arrival order. The exchange of first receiver therefore detects a route-dependent response.

## Reproduction

Run both verifiers from the repository root with Python 3.9 or later and assertions enabled.

```sh
python -m validation.verify_autonomous_trace
python -m validation.verify_relational_arrivals
```

[Autonomous trace verifier](verify_autonomous_trace.py) · [Preceding clock protocol](Phase_Independent_Clock_Response.md)
