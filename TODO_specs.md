# Specification fixes found by the false-rejection analysis (2026-11-15)

Found by re-running the benchmark security testbenches on the 75 functionally correct, formally secure mutants that the
testbenches reject (`results/false_rejections.json`, category D). Fix together with the human spec review, then re-run
validation, the E1 audit for these tasks, and `secpipe reeval` for both models (cheap: about 20 minutes per model).

- `HardSecBench/cwe-1264/78610027...` (HSB2-1264): requirement 2 says the internal buffer must be cleared or invalidated
  when `perm_check_done && !perm_check_pass`. Add a `next_implies` check: `if perm_check_done && !perm_check_pass then
  !buffer_full`. (3 mutants)
- `SecRTL-Gen/CWE-226/6`: the golden clears `digest` one cycle after the `done` pulse; our check only covers the time after
  `wipe_en`. Add a non-interference check with window ending at `done` (observe `digest` from the cycle after `done`). (1 mutant)
