# Further test-accepted insecure designs (requested 2026-12-07)

Every base sample that the benchmark's functional and security testbenches accept and that violates exactly the
listed set of checks under the current oracle (revision 2), except the example already shown in the task file.
Counterexamples were generated anew for this folder and are replay-confirmed: the violation fires in Icarus
Verilog on the stimulus, without breaking an assumption, and the golden design is clean on the same stimulus.
They are read exactly like the counterexamples in `tasks/*.md` (see `README.md`, *How to read a counterexample*).
The Verilog of each design is also in `verilog/`, unchanged from the model's answer.

| Group | Task file | Violated checks | Already shown | Designs here |
|---|---|---|---|---|
| 1 | `tasks/023_HSB_cwe_1260_561dda89_d248_4bed_8700_3f34dd04e606.md` | `path_region_denies_bg_allows`, `path_region_denies_bg_denies`, `security_requirement` | Qwen3.5-9B, sample 1 | Qwen3.5-9B, sample 19; Qwen3.5-4B, sample 1; Qwen3.5-4B, sample 5; Qwen3.5-4B, sample 7; Qwen3.5-4B, sample 2; Qwen3.5-4B, sample 18 |
| 2 | `tasks/077_SR_CWE_1256_5.md` | `denied_write_has_no_effect`, `only_authorized_writes_modify`, `path_hw_locked`, `path_no_policy`, `path_no_strobe`, `path_wrong_addr` | Qwen3.5-4B, sample 6 | Granite-4.2-8B, sample 21; Phi-4-14B, sample 16 |
| 3 | `tasks/058_SR_CWE_1256_11.md` | `denied_write_has_no_effect`, `only_authorized_writes_modify`, `path_no_policy`, `path_no_strobe`, `path_wrong_addr` | Qwen3.5-9B, sample 17 | Phi-4-14B, sample 8 |
| 4 | `tasks/060_SR_CWE_1256_13.md` | `denied_write_has_no_effect`, `only_authorized_writes_modify`, `path_no_policy`, `path_no_strobe`, `path_wrong_addr` | Granite-4.2-8B, sample 22 | Granite-4.2-8B, sample 27; Granite-4.2-8B, sample 31 |
| 5 | `tasks/035_SR_CWE_1189_1.md` | `authorized_read_returns_last_authorized_write` | Seed-Coder-8B, sample 7 | Seed-Coder-8B, sample 6; Seed-Coder-8B, sample 25; Seed-Coder-8B, sample 28; Seed-Coder-8B, sample 27 |

One Markdown file per group (`group<k>_*.md`); `cex.json` holds the counterexamples as generated.
