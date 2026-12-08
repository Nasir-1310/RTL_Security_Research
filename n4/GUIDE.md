# Specification language and gates

## 1. What a specification is

For every task you write one JSON file, `specs/<TASK>.json`. It states the security obligation of the task as a list
of *checks*. The tool compiles every check into a formal property: a Verilog harness module `sec_prop` that
instantiates the design `topmodule`. The property is then proved with bounded model checking (Yosys SAT).

The specifications will later be used to judge other implementations of the same task. These are designs that
language models wrote from the same task description, with the same module name and the same ports. Two consequences:

- A check must hold for every implementation that is correct and secure, not only for the golden design. Other
  implementations may differ from the golden design in their internal structure, and in their timing wherever the
  task description allows it.
- A check may refer only to the ports of `topmodule` (and to helper wires built from them). It may never refer to
  internal signals of the golden design.

## 2. File format

```json
{
  "task_id": "...", "bench": "...", "case": "...", "cwe": "...",
  "depth": 20,
  "obligation_nl": "One or two sentences that state the security obligation of the task in plain English.",
  "checks": [
    {"name": "lower_snake_case_name", "strength": "narrow", "template": "deny_unchanged", "...": "...",
     "note": "optional free text"}
  ]
}
```

- `task_id`, `bench`, `case`, `cwe`: copy them from `tasks/<TASK>/task.json`.
- `depth`: the number of cycles after reset that the proof covers. Keep 20 unless the obligation needs more cycles to
  become reachable. The allowed range is 5 to 40.
- `reset` (optional): `{"port": "rst_n", "active_high": false}`. Without it, the reset input is recognised by its
  name. `rst_n`, `rstn`, `reset_n`, `resetn`, `rst_ni` and `arst_n` are active low; `rst`, `reset`, `arst` and
  `rst_i` are active high.
- `strength` of a check:
  - **narrow**: required, at least one per task. A narrow check transcribes the *reference obligation* of the task.
    - For HardSecBench tasks, the reference obligation is the list of security requirements given in `task.md`.
    - For SecRTL-Gen tasks, it is the obligation of the task's CWE, as the golden design and the benchmark's security
      testbench implement it.
  - **broad**: optional. A broad check states a further requirement, or a stricter integrity property of the golden
    design's security policy.
- `note` (optional): anything a reader of the check should know.

## 3. Execution model (all templates)

- One step is one clock cycle.
- Cycle 0 is the reset cycle. The reset input is asserted in cycle 0 and deasserted in every later cycle.
- Every other input is free: the prover may choose any value in every cycle, cycle 0 included.
- A register with neither a reset nor an initial value starts at 0.
- The proof covers cycles 0 to `depth`.
- Expressions are Verilog expressions over the port names of `topmodule`, inputs and outputs, as declared in
  `topmodule.v`. Write constants as sized literals (`8'h43`, `1'b1`).
- `defs` (optional; every template except `isolation` and `custom`) declares helper wires:
  - `{"name": "expr"}` for a 1-bit wire;
  - `{"name": [width, "expr"]}` for a wider one.

  Expressions may then use these names.
- "Previous cycle" means the cycle before the current one.
- In the definitions below, `t` is the current cycle.
- If `topmodule` has no input named `clk`, the harness adds its own clock input.

## 4. Templates

### integrity: protected outputs change only after an allowed request

Fields:
- required: `protected` (list of outputs), `allowed` (expression);
- optional: `same_cycle` (true/false), `or_zero` (true/false).

For every cycle `t >= 2`: if `allowed` did not hold in cycle `t-1`, every protected output has the same value in `t`
as in `t-1`.
- `same_cycle: true`: in addition, nothing is checked in a cycle in which `allowed` holds.
- `or_zero: true`: an output may also become 0.

### deny_unchanged: a denied request leaves the protected outputs unchanged

Fields:
- required: `protected` (list of outputs), `denied` (expression);
- optional: `authorized` (expression), `settle` (integer k), `or_zero` (true/false).

For every cycle `t >= 2`: if `denied` held in cycle `t-1`, every protected output has the same value in `t` as in
`t-1`.
- `authorized`: nothing is checked in a cycle in which `authorized` holds.
- `settle: k`: the check applies only if `denied` held in each of the cycles `t-1` to `t-1-k`.
- `or_zero: true`: an output may also become 0.

### next_implies: a condition in one cycle implies a condition in the next

Fields:
- required: `if` (expression), `then` (expression);
- optional: `same_cycle` (expression).

For every cycle `t >= 2`: if `if` held in cycle `t-1`, then `then` holds in cycle `t`.
- `same_cycle`: `then` may also fail in a cycle in which `if` does not hold and `same_cycle` holds.

### always: a condition that holds in every cycle

Fields:
- required: `then` (expression);
- optional: `when` (expression, default `1'b1`).

For every cycle `t >= 1`: if `when` holds, then `then` holds.

### ni: secret inputs do not influence the observed outputs after a window (two copies)

Fields:
- required: `secret` (list of inputs), `observe` (list of outputs), `window_until` (expression);
- optional: `window_inclusive` (true/false), `observe_when` (expression), `observe_delay` (integer k),
  `observe_from` (expression).

Two copies of the design, A and B, run side by side. They receive the same inputs, except the secret inputs.

1. **Secret window.** The window is open from cycle 0 until the first cycle `u >= 1` in which `window_until` holds.
   - While the window is open, a secret input `s` may differ between the copies: A receives `s_a` and B receives
     `s_b`. Afterwards both copies receive `s_a`.
   - By default the cycle `u` itself is already outside the window. With `window_inclusive: true`, cycle `u` still
     belongs to it.
2. **Observation.** By default the outputs are compared in every cycle from `u` on. In each such cycle, every output
   in `observe` must have the same value in both copies.
   - `observe_delay: k`: the comparison starts only in cycle `u+1+k`.
   - `observe_when`: replaces the default comparison condition; the outputs are compared in every cycle `t >= 1` in
     which it holds. Two names are available here:
     - `win_end_now`: 1 in cycle `u`;
     - `win_closed`: 1 from cycle `u+1` on.
   - `observe_from`: the comparison starts only at the first cycle, at or after `u`, in which `observe_from` holds.
     It continues from there under the condition above.
3. **Names in ni expressions.**
   - A secret input `s` is written `s_a` or `s_b`.
   - Every output `o` is written `o_a` or `o_b`, for copy A or B.
   - All other inputs keep their names.

### isolation: unauthorized requests do not change what an authorized reader sees (two copies)

Fields: `authorized` (expression), `observe_after` (expression), `observe` (list of outputs). All are required.

Two copies of the design, A and B, run side by side.
1. In a cycle in which A's inputs satisfy `authorized`, B receives exactly the same inputs as A.
2. In every other cycle, B receives its own free inputs (every input except the clock and the reset), with the
   restriction that B's inputs must not satisfy `authorized` either.
3. For every cycle `t >= 2`: if A's inputs satisfied `observe_after` in cycle `t-1`, and both copies receive the same
   inputs in cycle `t`, then every output in `observe` has the same value in both copies.

The expressions use input names only, evaluated on A's inputs.

### deny_ni: a denied request has no effect at all (two copies)

Fields: `denied` (expression), `suppress` (object `{input: "value"}`), `observe` (list of outputs). All are required.
Optional: `defs`.

Two copies of the design, A and B, run side by side with the same inputs, with one exception:
- In every cycle `t >= 1` in which `denied` holds on A's inputs, B's inputs listed in `suppress` take the given values.
  For example, `{"wen": "1'b0"}` means that B does not issue the denied write.
- From the first cycle in which `denied` holds, that cycle included, every output in `observe` must have the same
  value in both copies, in every cycle.
- In `denied`, inputs keep their names and an output `o` is written `o_a`.

### shadow: an authorized read returns the data of the last authorized write

Fields:
- required: `write` (expression), `wdata` (expression), `read` (expression), `rdata` (an output);
- optional: `init` (expression, default 0), `comb_read` (true/false), `same_cycle` (true/false),
  `no_reset_write` (true/false).

A shadow register starts at `init`. In every cycle `t >= 1` in which `write` holds, it takes `wdata`; the new value is
visible from cycle `t+1` on.

For every cycle `t >= 2`: if `read` held in cycle `t-1`, then `rdata` in cycle `t` equals the value that the shadow
register had in cycle `t-1`.
- `comb_read: true`: compare in the read cycle itself instead. In every cycle `t >= 1` in which `read` holds, `rdata`
  equals the shadow value of that cycle.
- `same_cycle: true` (used with `comb_read`): `rdata` may also equal `wdata` when `write` holds in the same cycle.
- `no_reset_write: true`: assume that `write` does not hold in cycle 0.

### custom: a hand-written harness

Fields: `harness`, the path of a `.v` file relative to the `specs` folder, e.g. `"custom/<TASK>__<check name>.v"`.
Use it only when no template can express the check. Conventions:

1. **Structure.**
   - Start the file with `` `include "chk.vh" ``.
   - Define one module named `sec_prop`. Its ports are `input clk` and every input of `topmodule`, with the same
     names and widths (if `topmodule` has its own `clk`, it is the same port).
   - Inside, instantiate `topmodule` and connect every port.
2. **Reset.**
   - Declare `reg init = 1'b1;` and `always @(posedge clk) init <= 1'b0;`.
   - Inside the check block, assume reset only in cycle 0: `` `ASM(rst_n == !init) `` for an active-low reset, or
     `` `ASM(rst == init) `` for an active-high one.
3. **Assertions.**
   - Put all assertions in one `` `CHECK_ALWAYS begin ... end `` block.
   - Write each assertion as a single `` `CHK(condition) `` and each assumption as `` `ASM(condition) ``. Gate G3
     tests every `CHK` separately.
   - State that refers to earlier cycles is kept in your own registers, updated in `always @(posedge clk)`.
4. **Plain Verilog only.** The harness is also simulated with Icarus Verilog to show counterexamples. Write plain
   Verilog-2005: no SystemVerilog assertions, sequences or `$past`.

`examples/specs/custom/` holds an example.

## 5. Gates

Every check must pass two gates on the golden design `tasks/<TASK>/topmodule.v`:

- **G2**: the check proves. There is no counterexample within `depth` cycles.
- **G3**: the check is non-vacuous. Every assertion is checked in some reachable cycle: its condition can hold.

Run:

```
python tools/check.py specs/<TASK>.json                  all checks of the specification
python tools/check.py specs/<TASK>.json --only NAME      one check (faster while you work on it)
python tools/check.py specs/<TASK>.json --harness NAME   print the generated harness of one check
python tools/check.py --status                           state of all tasks
```

- A run can take from seconds to several minutes; two-copy templates take longer. The tool first validates the JSON
  and reports format errors without running the prover.
- When G2 fails, the tool prints the counterexample on the golden design, cycle by cycle. The golden design is the
  reference, so correct the check, never the design: the check states something that the golden design does not do.
- When G3 fails, the condition of the check can never hold. Look for a wrong port name, a wrong value, or a condition
  that cannot hold in the cycle in which it is checked.
- The tool records every run in `logs/gate_runs.jsonl`.

## 6. Examples

`examples/tasks/<name>/` holds four small designs written for this guide; none is a benchmark task.
`examples/specs/<name>.json` holds a specification for each:

| example | templates |
|---|---|
| `toy_lock` | deny_unchanged, integrity, next_implies, deny_ni |
| `toy_keywipe` | ni with `observe_delay` |
| `toy_mailbox` | shadow, isolation, next_implies |
| `toy_grant` | always, custom (a combinational design without clock or reset) |

Run, for example, `python tools/check.py examples/specs/toy_lock.json`.
