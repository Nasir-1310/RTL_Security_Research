# Brief

You will write formal security specifications for hardware design tasks from two public benchmarks, SecRTL-Gen and
HardSecBench. Every task is a Verilog module `topmodule` with a known security weakness class (a CWE). For each task
you have:
- the benchmark's task description;
- the benchmark's golden (reference) design;
- the benchmark's security testbench.

Your specification states, as formal checks, what any secure implementation of the task must satisfy. `GUIDE.md`
defines the specification language and the gates that every specification must pass.

## Rules

1. Use only the files in this folder.
   - Do not open, list or search any other folder on this computer.
   - Do not use the web or a browser.
   - Do not install software.
2. Write only in two places:
   - `specs/`: your specifications, and if needed hand-written harnesses in `specs/custom/` and a list of skipped
     tasks in `specs/SKIPPED.md`;
   - `LOG.md`.

   Do not change anything in `tasks/`, `tools/`, `examples/` or `logs/`.
3. Work on your own. The person who runs this session will not answer questions about the tasks. When something is
   unclear, decide yourself and record the decision in `LOG.md`.
4. A task is finished only when `python tools/check.py specs/<TASK>.json` reports `RESULT: PASS`.

## Steps

1. Read `GUIDE.md` completely. Then run `python tools/check.py examples/specs/toy_lock.json` once to see what the
   tool prints.
2. Take the tasks listed in `PILOT.txt`, in that order. For each task `<TASK>`:
   1. Read three things:
      - `tasks/<TASK>/task.md`: the task, its CWE and, for HardSecBench, its security requirements;
      - `tasks/<TASK>/topmodule.v`: the golden design;
      - the security testbench `tasks/<TASK>/tb_security_*.v`.
   2. Write `specs/<TASK>.json`. Copy `task_id`, `bench`, `case` and `cwe` from `tasks/<TASK>/task.json`.
   3. Run `python tools/check.py specs/<TASK>.json`. Correct the specification until the result is `RESULT: PASS`.
      A run can take several minutes.
   4. If even a custom harness cannot express the obligation, add the task to `specs/SKIPPED.md` with the reason.
   5. Add an entry to `LOG.md`:
      - the checks you wrote and why;
      - how many gate runs the task needed;
      - anything you were unsure about.
3. After the last task of `PILOT.txt`, run `python tools/check.py --status`, report the result, and stop. Do not start
   the tasks in `REST.txt` until you are asked to.
