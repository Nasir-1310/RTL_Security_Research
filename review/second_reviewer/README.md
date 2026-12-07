# Specification review packet

Thank you for agreeing to review these specifications. This note says what the review is for, what we ask of you, and
how to read the files.

## Background

We study the security of hardware designs (Verilog RTL) that language models write. Each benchmark task asks for a
small module, for example an access-controlled register or a key store that must be wiped. For each task we wrote a
*specification*: a list of formal checks that a design must satisfy to count as secure. A model checker then proves or
refutes every check on every generated design, and the results of the study are counted from these verdicts.

The results are only as good as the checks. A check that is too strict calls a secure design insecure, and a check
that is too weak lets an insecure design pass. So we ask reviewers who are not authors to judge the checks.

## What we ask of you

1. Review the 20 tasks in `tasks/` (96 checks in total). They were drawn at random (seed 2026) from the
   benchmark tasks that we had no particular reason to look at, to estimate the error rate of such specifications.
2. In `spec_review_20.xlsx`, sheet *Checks*, give a verdict for every check (column *Your verdict*) and a comment where the
   verdict is not OK.
3. In sheet *Tasks*, give a verdict for every task (column *Your verdict (task)*: OK, needs changes or unsure), a
   comment if you have one, and the minutes you spent on the task.
4. Return `spec_review_20.xlsx`.

Rough effort: 10 to 15 minutes for a SecRTL-Gen task and 15 to 25 minutes for a HardSecBench task, so three to five
hours in total. You can review the tasks in any order and in several sittings.

## What to review

For every task the question is whether each check is a correct statement of the security obligation of the task:

* **too strict**: the check rejects designs that meet the obligation (a false insecure verdict);
* **too weak**: the check accepts designs that violate the obligation, or the specification misses a requirement;
* **not a security property**: the check describes behaviour of the reference design that is not a security
  obligation;
* **OK**.

The *reference obligation* is the requirement that the benchmark states for the task: for HardSecBench the listed
security requirements, for SecRTL-Gen the obligation of the task's CWE as the golden design and the security
testbench implement it. The generator did **not** see this obligation; it saw the prompt shown in each task file.

## Files

* `spec_review_20.xlsx`: one row per check (sheet *Checks*) and one row per task (sheet *Tasks*), with the columns for your
  verdicts. Both sheets list the tasks in the same order. The columns *Designs violating* and *Accepted by testbench*
  say how many model-written designs violate a check, and how many of those the benchmark's own security testbench
  accepts.
* `tasks/<task>.md`: everything needed to judge one task: the prompt, the stated requirement, the golden design, every
  check in plain words and in raw form, and example designs with counterexamples.
* `cex.json`: the counterexamples of the example designs, as generated. You do not need it; it is there for
  completeness.

## How the checks are built

Each check is compiled into a Verilog harness that instantiates the design and asserts the property. It is proved by
bounded model checking (20 cycles from reset) and, for secure verdicts, also without a bound. Every check holds on the
golden design, and the scenario it guards is reachable there. An insecure verdict counts only when its counterexample
replays in a simulator and the golden design is clean on the same stimulus.

A check has one of three strengths:

* *narrow*: the reference obligation itself;
* *broad*: a further requirement, or a stricter integrity property;
* *path*: the obligation restricted to one attack path (families A and B).

In a two-copy (non-interference) check, signals ending in `_a` and `_b` come from two runs of the same design that
differ only in a secret input.

## How to read a counterexample

Each row is one clock cycle. The input columns are the values applied during that cycle (they take effect at the
rising edge that ends it). The other columns are the design's signals during the cycle, that is, before that edge.
Example (task `099_SR_CWE_1262_6.md`, check `denied_write_has_no_effect`: a write to address 0 without `policy_en`
must leave `gpio_out` unchanged):

```text
cycle | rst_n | wen | addr | wdata | policy_en | gpio_out
    1 | 1     | 1   | 00   | 86    | 0         | 00        <- denied write of 86 (policy_en = 0)
    2 | 1     | 1   | 00   | 29    | 0         | 86        <- gpio_out took 86: violation reported at cycle 2
```

`xx` in cycle 0 is the value before the first reset. A check is reported at the cycle in which the forbidden effect
becomes visible, one cycle after its cause. Values are hexadecimal.

## Rules for an independent review

* Judge the check, not the prompt. Many prompts are silent about the security requirement (or even describe an
  unqualified write); that is intended and is discussed in the paper. If you think the reference obligation itself is
  not a reasonable reading of the task and its CWE, say so in the task comment.
* Use "unsure" freely; a reasoned "unsure" is more useful than a guess.
* Please work alone. Another reviewer has judged the same 20 tasks, and we will compare the two sets of verdicts
  to measure how well independent reviewers agree. You will not see their verdicts, and they have not seen yours.
* Please do not discuss individual tasks with the authors, or with anyone else who has seen these tasks, until your
  verdicts are recorded. Questions about the format of the files are fine at any time.
* Record the minutes you spent per task (sheet *Tasks*, column *Minutes spent*).

## What happens with your review

We compute the agreement between the two reviews and report it in the paper. We examine every check that you mark
too strict, too weak or not a security property, discuss it with you, and correct the checks that prove wrong.
