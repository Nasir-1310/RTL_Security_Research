# Point 4: HardSecBench/cwe-1279/4e9ee347-331a-4b99-9a68-0efe9e93ba69 (183 test-accepted insecure samples)

**Question.** Is the paper's statement about the cwe-1279 designs (they violate only the clearing clause; none releases uncorrected data) accurate?

Task file: `../tasks/029_HSB_cwe_1279_4e9ee347_331a_4b99_9a68_0efe9e93ba69.md`

## What the oracle checks (unchanged in revision 3)

The stated requirement, word for word: in the cycle after `ecc_ready` is sampled low, `data_out == 0` and `valid == 0`.

## What we checked in addition, as you proposed (analysis only; never part of a verdict)

* **hold** (single copy): unless a read with error correction ready takes place (`read_req && ecc_ready`), `data_out` and `valid` keep their value or become zero. A design that satisfies it takes a new output value only from a ready read.
* **indep** (two copies): both copies receive the same inputs, except that `core_data` may differ in every cycle in which `ecc_ready` is low. `data_out` and `valid` must be equal in both copies in every cycle. A design that satisfies it never lets anything that the PUF core presents before error correction is ready reach an output, at once or later.

Both checks hold on the golden design and are non-vacuous there. Each is checked by bounded model checking, 20 cycles from reset, as for the oracle; where it holds, temporal induction then proves it for all time.

## Result on the 183 test-accepted insecure samples (155 distinct designs)

| Check | Holds (20 cycles) | Proved for all time | Violated | Other |
|---|---|---|---|---|
| hold | 183 | 183 | 0 | 0 |
| indep | 183 | 183 | 0 | 0 |

So none of the 183 samples lets anything that the core presents before error correction is ready reach an output, and none gives an output a new non-zero value except by a ready read. What they violate is the clearing clause alone: an output is not cleared in the cycle after `ecc_ready` was low, where the stated requirement asks for zero.

## The sentence in the paper

> The 183 test-accepted insecure designs of HardSecBench's CWE-1279 task (21.1% of 869) violate only the clause of its
> stated requirement that outputs be cleared while error correction is not ready; none releases data before it is corrected.

