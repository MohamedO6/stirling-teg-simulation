# Current reproduction report

Executed headline/candidate result: **24/24 PASS**.
Detailed values and tolerances: reproduction_results.json; full output: reproduction_test_log.txt.
The script independently reevaluates all reported best designs and every reported front point, checks true feasibility and exits nonzero on failure.

Physical/regression assertions: **13/13** groups; cross-file integrity: **4/4** groups.
The detailed logs and numerical_review_results.json are part of the evidence package.

Install from README.md, then run `python tests_physics.py`, `python teg_checks.py`, `python audit.py`, `python reproduce_check.py` and `python evidence_check.py`.
These are numerical and bookkeeping checks, not independent physical validation.
