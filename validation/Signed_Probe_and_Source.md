# Separating a probe and its source from paired ternary readings

Kretov Matrix 3.0, originated by Valentin Alexandrovich Kretov. This result uses the labelled dual-tetrahedral shell, the fixed numerical center, and the negative-sign synchronous update in `dynamics/ternary_automaton.py`.

## Experiment and readouts

Let T be one free update. Choose one of the six intersection addresses p and its antipode q. Before each of two successive updates impose plus at p and minus at q. Release both sites immediately after the second update. Write W(P) for the released state starting from P, and B = W(0) for the stationary source-only control. At each address the primary observation in one trial is the ordered trit pair (B, W(P)). An independent second trial uses the same labelled source and the sign-reversed preparation −P. All comparisons use the same release phase.

The probe recovery theorem covers nonzero antipodally balanced recurrent probes P for which p and q are zero in both vacuum phases P and T(P). Recurrence here means T²(P) = P. There are 120 such starting snapshots per oriented source. Counts include both phases of a cycle. The final source-sign theorem below covers arbitrary initial trits and only needs the release snapshot.

## Signed prediction at every address

Put Q = T(P). At each shell site n, form the exact balanced sum U(n) of the neighboring Q trits with its sign reversed. Then sign(U(n)) = P(n). At every shell site other than p and q,

    W(P)(n) = sign(B(n) + U(n)).

At either writer the two adjacent shell edges have opposite Q trits or both are zero. If both are zero the released value equals that writer's imposed sign. Otherwise it is zero. The center stays zero. These rules predict the full trit and therefore distinguish, for example, a transition from plus to zero from a transition from plus to minus. For the other free phase exchange P and Q.

**Why the formula works.** With the center fixed, the shell splits into the edge sites E and the vertex/intersection sites R. Each free tick has the form T(e,r) = (f(r),g(e)). Its recurrent balanced snapshots are the E half of one fixed label and the R half of another. Only 11 of the 61 fixed labels have zeros at both writers, giving 11 squared admissible ordered combinations including vacuum. These finite labels certify two local margins:

- At an edge adjacent to a writer, its unforced neighbor sum is zero or has magnitude two. Inserting a single writer trit changes the edge output only in the zero-sum case. There it becomes the edge's source-only value.
- Each tetrahedral vertex meets exactly one such edge. If that edge was zero in Q, the extra input at the vertex produces the bias B(n) in the displayed formula. If the edge was nonzero it transmits no extra input, and the unforced vertex sum has magnitude three on these labels. A unit bias then leaves its sign unchanged.

At a writer, the two edges either keep their opposite nonzero trits or acquire two copies of the same source-only edge trit. The negative sign update yields the stated writer rule. Beyond two shell links there is no contribution from the writes at release. The verifier checks the local margins and compares every predicted signed trit against two explicit full-state updates. It also checks the next phase and exact recurrence.

## Inverse recovery

At one address let A = W(P) and C = W(−P) be the two measured trits. Compute

    D = sign(A − C)
    R = sign(A + C).

This uses balanced integer addition and subtraction before the sign operation. The result is **D = P at every address**. Away from the writers the two values are sign(B + U) and sign(B − U). For zero U these values coincide. For any positive integer U and single trit B, the first is strictly greater than the second. For negative U the order reverses. Thus D = sign(U). At the writers the two outputs coincide and the admitted probe is zero. The center also gives zero. The pair (R,D) preserves both observations, by A = sign(R+D) and C = sign(R−D). That last identity is the existing nine-case pair-readout identity from `Pairwise_Balance.md`. Its identification of D with the unforced probe in this protocol is the new conclusion.

R at a given address equals B there or zero. Hence the source can be read by checking which oriented source-only template agrees with every nonzero entry of R. The verifier enumerated all source and probe possibilities without giving the decoder the source orientation. An oriented source identifies both the antipodal pair and which endpoint received plus.

| Observations at release | Distinct observed fields or pairs | Number of generating cases per observation |
|---|---:|---|
| One field W(P) | 312 / 132 / 40 / 4 | 1 / 2 / 3 / 6, respectively |
| Both W(P), W(−P) | 696 / 4 | 1 / 6, respectively |

Across the 720 allowed cases, R is nonzero for 696 and matches exactly one template in each. The other 24 are four probe snapshots, each shared by all six orientations. D still recovers each probe exactly. For those four the paired released readings also agree with the source-free experiment. The comparison assumes the ability to prepare both polarities and read the complete labelled snapshot.

**Why four probes are silent.** Assign the same nonzero sign e to all six edges of the positive tetrahedron and −e to the corresponding negative edges. Independently assign sign v to its four vertices and −v to the opposite ones. All intersections are zero. This gives four snapshots. Each edge reads two equal vertex signs and exactly one intersection trit. The two equal signs determine the output for any single intersection trit. Each intersection reads two opposite edges and returns to zero. Consequently the free pattern evolves from (e,v) to (−v,−e), even if all six intersection sites are overwritten independently before the update. Induction covers any sequence of such writes. This invisibility refers to sampling after each completed update. The imposed values themselves can be seen during clamping. The verifier checks all 729 assignments at the six intersections on each of the four patterns and verifies that these are exactly the four collisions in the two-run census.

## A sign constraint without a recurrence assumption

For **every** shell assignment P, sign(W(P) + W(−P)) equals B or zero at each address at release. This is a per-address statement and permits different addresses to give different outcomes. It follows from global sign symmetry and the graph. By sign symmetry the sum compares positive and reversed source orientations on the same initial P. The two writer sites are six shell links apart, so their two-step neighborhoods are disjoint. At a nearest edge the final response is nonincreasing with the adjacent writer trit, since the local update reverses order. At the writer and at distance-two vertices the influence passes through two order reversals and is nondecreasing. All more distant sites agree between the source orientations. These orders give the sign of B wherever the two outputs differ.

The independent local check exhausts the trits at the leaves of each two-update neighborhood. The 12 edge sites have six such leaves apiece, the eight vertices seven, and the six intersections five. This gives 27,702 local assignments per orientation and covers every global assignment on the 26 shell sites. Exact recovery of the probe by D has narrower scope. At release it succeeds on 440 of the 3,720 nonzero recurrent balanced starting snapshots per orientation, including the 120 covered by the signed prediction theorem.

## Sample full-trit readings

Use p = `X:ab` and q = `X:cd`. Start the vacuum probe with plus at `E:-:ac` and `E:+:bd`, minus at `E:-:bd` and `E:+:ac`, and zero elsewhere. Use its vertex/intersection phase for the table.

| Site | Control B | A | C | Recovered D | Common R |
|---|---|---|---|---|---|
| `V:-:a` | + | 0 | + | − | + |
| `V:-:b` | + | + | 0 | + | + |
| `V:+:a` | − | 0 | − | + | − |
| `X:ac` | 0 | − | + | − | 0 |

All nine control/trial trit pairs actually occur. For the canonical orientation, all 120 probes and the 26 shell sites, the rows (control −, 0, +) and columns (trial −, 0, +) have counts (620,110,110), (484,472,484) and (110,110,620).

## Reproduction and physical scope

Run the [verifier](verify_signed_shell_response.py) with Python 3.9 or later. From the repository root run

```sh
python -m validation.verify_signed_shell_response
```

Use Python 3.9 or later with assertions enabled. The script uses the existing model, balanced-ternary engine and fixed-state enumerator. This is a source identification and response theorem for the specified automaton. Its sign constraint describes how a write appears in trit readings. Converting that observable into relative acceleration of freely moving probes would require a separate law.
