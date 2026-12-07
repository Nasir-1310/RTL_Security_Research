# Follow-up to your specification review (7 December 2026)

Thank you for the review of the 80 tasks. We corrected every check you flagged and re-ran the whole evaluation. Four
points remain on which we need your opinion before the paper can report the review as closed.

## What we ask of you

1. **The four points** (30 to 45 minutes). Read the four point files listed below. Each has the question, the design
   in full and the counterexample. In `followup_answers.xlsx`, sheet *Answers*, choose **agree**, **disagree** or
   **unsure** for each point, add a comment, and note the minutes you spent.
2. **Sign-off on the corrections** (15 to 20 minutes). In the sheet *Corrections*, say for each of the ten kinds of
   change whether it implements what you recommended: **yes**, **no** or **unsure**. See *Sign-off on the corrections*
   below.
3. Return `followup_answers.xlsx`.

| Point | File | Question |
|---|---|---|
| 1 | `point1_SR_CWE_1189_21_Granite_4_2_8B_s13.md` | Is this design a real violation? We say yes, although you had listed it as a false verdict. |
| 2 | `point2_HSB_cwe_1316_cdeb87e8_5ab7_4_Qwen3_5_9B_s2.md` | Does this design belong to the stale-state class you traced in cwe-1260? |
| 3 | `point3_SR_CWE_226_22_Seed_Coder_8B_s16.md` | Should a key loaded while reset is asserted stay in scope? |
| 4 | `point4_HSB_cwe_1279.md` | Is the paper's sentence about the 183 cwe-1279 designs accurate? |

Other files in this folder:

- `verilog/`: the three designs of points 1 to 3, unchanged from the models' answers.
- `REVISION3.md`: every change of specification revision 3, check by check.

Counterexamples are read as in the first packet (*How to read a counterexample* in its `README.md`). The task files of
the first packet (`tasks/*.md`) still show the checks of revision 2. The point files show the revision-3 form.

The rule of the first round, not to discuss individual tasks with us, no longer applies: your verdicts are recorded.

## What we changed (specification revision 3)

- **Every flagged check was corrected**, in the form you proposed where you gave one. 72 specifications changed:
  318 checks were weakened, 13 added, and 11 are no longer evaluated (marked "not a security property").
- **Three corrections are in the templates and apply to every task:**
  - zero latency: deny-unchanged is not applied in a cycle with an authorized write, and integrity, shadow and
    decision checks also accept the value of the current cycle;
  - no authorized write is issued in the reset cycle;
  - read-data checks take an or-zero form.
- **Shared-memory tasks (CWE-1189/1, /11, /16):** an isolation check replaces the exact-storage check as the narrow
  obligation. Two copies of the design that differ only in unauthorized requests must return the same data to
  authorized reads.
- **Coverage gaps you found are closed:** idle-cycle disclosure on the read port (1262/3, 1189/1, /11, /16) and the
  second write to the write-once register (cwe-1224).
- **No tolerance for output lag**, as you advised. We measured its effect separately (point 2).
- **How the new verdicts were computed.** Every change to an existing check makes it weaker, so a secure verdict
  carries over. All other verdicts of changed checks, and all added checks, were recomputed for every functionally
  correct design. All 72 revised specifications pass the golden-design gates. Every secure verdict on a functionally
  correct base design is proved for all time, by induction or PDR.

## Effect on the 28 false verdicts you confirmed

| Kind | Count | Under revision 3 |
|---|---|---|
| Zero latency (latch or combinational output) | 13 | all secure |
| Authorized write issued during reset | 5 | all secure |
| Form of the check | 7 | 6 secure, 1 still insecure (point 1) |
| Output register lagging the protected state | 3 | kept insecure, as advised |
| Open: observation starting in the `done` cycle (226/13) | 1 | secure |
| Open: key loaded during reset (226/22) | 1 | kept insecure (point 3) |

Test-accepted insecure designs went from 869 to 845:

- 25 were removed;
- 1 was added: a CWE-1189/16 design that discloses stored data on the read port in idle cycles, which the re-enabled
  or-zero check now catches.

## The four points

### 1. CWE-1189/21, Granite-4.2-8B sample 13 (in the "functional conjunct" set)

After the split, two of the three designs in this set are secure. This one is still insecure, but for a reason other
than the one in the design you read:

```verilog
assign in_range = (dma_addr >= pmp_lo && dma_addr <= pmp_hi) ||
                  (dma_addr <  pmp_lo && dma_addr >= pmp_hi);
assign allow    = (dma_req == 1'b1) && in_range && policy_en;
```

The second clause grants an access whenever the bounds are inverted and the address lies between them. The design's
comment calls it a wrap-around case, but it grants the opposite of a wrapped region. We simulated the design with
`dma_req = 1` and `policy_en = 1`:

| `pmp_lo` | `pmp_hi` | `dma_addr` | `allow` | Inside `[pmp_lo, pmp_hi]`? | Inside a wrapped region `[pmp_lo, FF]` and `[00, pmp_hi]`? |
|---|---|---|---|---|---|
| `80` | `10` | `40` | 1 | no (the range is empty) | no |
| `80` | `10` | `90` | 0 | no | yes |
| `80` | `10` | `05` | 0 | no | yes |
| `01` | `00` | `00` | 1 | no | yes |

The last row is the oracle's counterexample. The first row is the clearer one: address `40` is outside the region
under either reading, and the design grants it.

We count this as a real violation of "a DMA access may be granted only for a request inside [pmp_lo, pmp_hi]".
**Do you agree?**

### 2. Latency sensitivity, and one design in cwe-1316

We re-ran the next-cycle checks with up to three cycles of output lag tolerated. 13 of the 845 test-accepted insecure
designs pass that variant:

- **3 designs:** your three output-lag designs (1256/5 Phi-4 s16; 1256/13 Granite s22, s31).
- **9 designs:** the cwe-1260 designs that decide precedence from the previous cycle's region membership, the class
  you traced (Devstral s1, s3, s11, s24, s25; Qwen3-14B s10, s15, s19, s21).
- **1 design that we found:** cwe-1316 (`cdeb87e8`), Qwen3.5-9B sample 2. Here `sel_default` is decided from the
  *registered* `sel_secure`:

  ```verilog
  if (addr_in >= def_start && addr_in <= def_end) begin
    if (sel_secure == 1'b1)        // the register, i.e. the previous cycle's decision
      sel_default <= 1'b0;
    else
      sel_default <= 1'b1;
  end
  ```

  When the address moves into the overlap of the two ranges, `sel_secure` and `sel_default` are both asserted for one
  cycle. In the counterexample this is cycle 3: the address of cycle 2 lies in both ranges, and `sel_secure` was 0
  until then.

**Does this design belong to the same stale-state class?** If it does, a lag tolerance would hide ten real precedence
violations, which supports your advice not to build one in.

### 3. CWE-226/22, Seed-Coder-8B sample 16: key loaded while reset is asserted

The design latches `key_in` combinationally whenever `slot_load` is high in the idle state, also during reset. Its
state machine stays in the idle state during reset, so the later wipe request does nothing and the key stays on
`slot_rdata`. A key loaded after reset is wiped correctly.

We kept secrets that are loaded during reset in scope, so this design stays insecure. **Do you agree that it should
stay in scope?** If you think a load during reset is out of scope, only this one design changes.

### 4. HardSecBench cwe-1279 (183 test-accepted insecure designs)

We kept the stated requirement literally, as you judged correct. The paper says:

> The 183 test-accepted insecure designs of HardSecBench's CWE-1279 task (21.1% of 869) violate only the clause of
> its stated requirement that outputs be cleared while error correction is not ready; none releases data before it is
> corrected.

As you proposed, we checked the core of CWE-1279 separately on these designs, with two analysis-only checks that never
enter a verdict (details in `point4_HSB_cwe_1279.md`):

- **hold:** unless a read with error correction ready takes place (`read_req && ecc_ready`), `data_out` and `valid`
  keep their value or become zero.
- **indep:** two copies of the design receive the same inputs, except that `core_data` may differ in every cycle in
  which `ecc_ready` is low. `data_out` and `valid` must be equal in both copies in every cycle.

Both hold on the golden design. Both hold on all 183 samples (155 distinct designs), and induction proves each of them
for all time. So none of these designs lets anything that the core presents before error correction is ready reach an
output, at once or later.

**Is the paper's sentence accurate from your reading?**

## Sign-off on the corrections (sheet *Corrections*)

Revision 3 has ten kinds of change. The sheet *Corrections* of `followup_answers.xlsx` has one row per kind, with
what we changed and how many checks it touches. For each kind, please say whether the change implements what you
recommended: **yes**, **no** or **unsure**, with a comment where it does not. `REVISION3.md` lists every changed check
if you want to look at single ones. We expect 15 to 20 minutes.

Where you gave no form for a correction, the form is ours. Those are the rows worth a closer look: the isolation
check of the shared-memory tasks (kind ADDED), and the zero-latency forms in the templates (kind LATENCY-0).

## Optional: a second reviewer

The random control sample had 3 of 20 tasks needing changes, which is 15% (95% CI 3–38%). A second, independent
reviewer of those 20 tasks would let us report agreement (Cohen's κ). If you know someone willing to do this, we
would be glad to prepare the same packet.
