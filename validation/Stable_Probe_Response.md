# The response of stable distributed probes to an antipodal record

Kretov Matrix 3.0, a research framework originated by Valentin Alexandrovich Kretov. This finite result uses the labelled dual-tetrahedral shell, the fixed numerical center and the synchronous update in `dynamics/ternary_automaton.py`.

## What is compared

A probe P is any nonzero recurrent vacuum snapshot with opposite trits at opposite sites. Recurrent means that two free updates restore its starting state, including the possibility of a fixed state. Each launch phase counts separately. Choose an intersection address p and its antipode q. On two successive updates impose plus at p and minus at q before applying the ordinary update. Release both sites immediately afterward. Write W(P) for the released state and B = W(0) for the source-only control. B is stationary. The vacuum reference at release is P because two free ticks have elapsed.

For the comparison without overwriting an active probe at either source endpoint, require that both source sites are zero in each of the probe's two vacuum phases. The writes are then the same local changes as in the source-only control. This criterion is defined before running the probe with the source. It is checked against every nonzero recurrent balanced snapshot, including out-of-class launches.

The support of a probe is the entire set of sites differing from the matched control at the same tick. The distance of a site to the source pair is the shorter of its two graph distances to p and q, on the transmitting shell. The five distance layers have 2, 4, 8, 8 and 4 sites, respectively. Define H_i(t) as the number of vacuum probe sites in layer i at free tick t. Define J_i(t) as the corresponding count after the writes, measured relative to B. Free tick zero is the snapshot at release. These readouts count a changed site once, regardless of the sign or amplitude of its change. They assign no artificial point position to an extended shape.

## Exact transfer of the radial profile

For every admitted probe and every free tick, the complete response is

    2 J_0(t) = H_1(t+1)
    2 J_1(t) = H_1(t)
    2 J_2(t) = H_2(t)
      J_3(t) = H_3(t)
      J_4(t) = H_4(t).

H(t+1) is the already determined other phase of the vacuum probe. In particular J_0(t) = J_1(t+1). The factors of two are exact integer relations. The source endpoints have H_0 = 0 in the admitted class. Within this class the vacuum radial counts can also be recovered from J by doubling layers one and two and copying layers three and four.

**Finite proof.** Write E for the edge sites and R for all other shell sites. The free update has the form T(e,r) = (f(r),g(e)). Two ticks act independently on the two halves. Clamping the same two R sites on both ticks also preserves this two-step independence. Each recurrent snapshot combines the E half of one fixed label with the R half of another. The fixed labels are recovered by enumerating the six independent balanced edge trits, generating the other seven pair trits with the native update and checking stationarity. There are 61 fixed labels. Exactly 11 have zeros at both source sites. They give 11 squared minus one, or 120, admissible nonzero launch phases.

For reference, the following are all half-field profiles. Activate only the E half of a fixed label and use zero on R in the vacuum probe. Each tuple lists counts in layers zero through four. Reversing the probe's phase exchanges the two columns in vacuum and the two columns after writing.

| Fixed labels | Vacuum, first phase | Vacuum, second phase | After writing, first phase | After writing, second phase |
|---:|---|---|---|---|
| 1 | (0,0,0,0,0) | (0,0,0,0,0) | (0,0,0,0,0) | (0,0,0,0,0) |
| 2 | (0,4,0,8,0) | (0,0,8,0,0) | (0,2,0,8,0) | (2,0,4,0,0) |
| 4 | (0,0,0,8,0) | (0,0,4,0,4) | (0,0,0,8,0) | (0,0,2,0,4) |
| 4 | (0,0,0,4,0) | (0,0,8,0,2) | (0,0,0,4,0) | (0,0,4,0,2) |

For a mixed probe the two half-field contributions relative to the control occupy disjoint halves at each tick. Their site counts add. All four rows satisfy the five relations. The verifier independently checks every full admitted state and finds T(W(P)) = W(T(P)) and T²(W(P)) = W(P) at release. These identities extend the two-phase check to arbitrarily many free ticks. The verifier also tests all 3,600 other nonzero recurrent balanced phases. Each violates at least one relation within the first two free readings. The result holds for all six orientations of the intersection write, which are related by tetrahedral relabelling.

## What the radial counts conceal

Consider the following probe in vacuum. Set plus at `E:-:ac` and `E:+:bd`, minus at `E:-:bd` and `E:+:ac`, and zero elsewhere. A second probe reverses all four signs. Both are antipodally balanced. Their vacuum supports agree at every tick. Use the fixed source p = `X:ab`, q = `X:cd`.

| Phase after writing | First probe | Sign-reversed probe |
|---|---|---|
| Edge phase | The same four initial edge sites | The same four initial edge sites |
| Other phase | `X:ac`, `X:bd` and vertices a,d of both tetrahedra | `X:ac`, `X:bd` and vertices b,c of both tetrahedra |

In vacuum the other phase contains all eight vertices and the same two intersections for both probes. After writing each probe reaches four of those vertices. The sets of four are disjoint. The radii of the four vertices are identical. These are persistent two-cycles. Advancing the launch phase exchanges their readout phases.

The example can also be realized by preparing B first, switching the source off and applying the four probe trits on previously neutral sites. For these probes that initial combined state equals W(P) site for site. Of the 120 admitted phases, exactly eight can be placed on B with disjoint initial supports in this way. For all eight the two orders give identical free dynamics. In the rest of the 120-state experiment the probe is present while the source is written.

The sign selection follows directly from the update on an initially disjoint probe placed on B. At a receiver with background neighbor sum h and probe neighbor sum k, the two next trits are minus sign(h+k) and minus sign(h-k). If h = 0 and k is nonzero, both differ from the control. If h is nonzero and the magnitude of k reaches or exceeds that of h, only the polarity opposing h changes the reading. Smaller k leaves both unchanged. For example, at `V:-:a` the two sums are h = minus and k = plus. At `V:-:b` both are minus. The two polarities therefore select different vertices without a fitted parameter.

## Radial change and its interpretation

The 120 nonzero admitted phases represent ten fixed probes and 55 two-cycles with both phases counted. Their outputs remain distinct and have the same respective periods. They form 15 distinct ordered pairs of vacuum radial profiles. In every one of the 60 pairs (P, minus P) the radial counts after writing agree at all ticks, while the named sites differ in at least one phase.

For a separate scalar summary, take the mean graph distance of the changed sites at each tick, then give the two ticks equal weight. Compare each probe with its own vacuum value. The mean decreases in 24 launch phases and increases in 96. This statistic measures redistribution of support. It does not measure acceleration, follow identifiable pieces of matter, or supply a gravitational field equation. The five relations above retain information that is lost in this scalar summary.

## Reproduction

Run the [verifier](verify_shell_profile_response.py) with Python 3.9 or later. From the repository root run

```sh
python -m validation.verify_shell_profile_response
```

Use Python 3 with assertions enabled. The script uses the project's existing geometry, shell update, fixed-background enumerator and balanced-ternary engine. The printed census is per write orientation. The proof concerns this prescribed source protocol on one finite shell. The relations were identified by examining the model and then checked exhaustively. External measurements did not enter the calculation.
