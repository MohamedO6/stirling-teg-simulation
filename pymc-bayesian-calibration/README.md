# Bayesian calibration of a Stirling + TEG waste-heat system with PyMC

A runnable notebook that takes my Stirling engine + thermoelectric
generator (TEG) cascade simulation study and asks the question point
estimates can't answer: given uncertain physical parameters, what does
the posterior over predicted power look like, and which parameters can
bench data actually pin down?

- `stirling_teg_bayesian_calibration.ipynb` — executed notebook (start here)
- `stirling_teg_bayesian_calibration.html` — static export for reading
- `gen_surrogate_data.py` — regenerates the surrogate design + synthetic
  bench data from the simulator in
  [MohamedO6/stirling-teg-simulation](https://github.com/MohamedO6/stirling-teg-simulation)
- `surrogate_design.csv`, `synthetic_bench.npz` — cached outputs of the above

Honesty notes: there is no physical rebuild of this system, so the
"bench observations" are **synthetic** — simulator output at a chosen
ground-truth parameter set plus 1.2% Gaussian noise, labelled as such
throughout. The simulator takes ~2 s per evaluation, so inference runs
through a Gaussian-process surrogate trained on 256 simulator runs;
surrogate error is measured and folded into the likelihood.

Run it: `pip install pymc arviz scikit-learn matplotlib` then execute
the notebook top to bottom (a few minutes; sampling is modest).
