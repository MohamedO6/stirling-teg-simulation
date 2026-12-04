# Reproduction report — independent computational revision

Run `python reproduce_check.py` from the repository root after installation.

Latest executed result: **34/34 PASS**.
The detailed values, tolerances and statuses are in `reproduction_results.json`.
Every stored best design and front point is recomputed using `verification.py`;
the script exits nonzero on a failed comparison or infeasible stored design.
This checks numerical consistency, not independent physical accuracy.

`python tests_physics.py` separately checks ten physical/regression groups.
See `README.md` for the full regeneration order and `AUDIT.md` for scope.
