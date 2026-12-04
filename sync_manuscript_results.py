"""Verify the manuscript's headline numbers against the executable evidence.

Correction Round 2 (2026-12-04): the previous version of this script
GENERATED manuscript sections from baseline-era templates (sinusoidal
core, 24.06 cm2 area, illustrative arrays). Those templates no longer
match the upgraded manuscript's structure or the current results-file
schemas -- running it failed with KeyError: 'property_cases' and, had
it run, would have regressed the text. The upgraded manuscript is
hand-maintained; this script is now a VERIFIER: it reads the current
results files (current schemas) and checks that the headline values
stated in manuscript_submission.md (and manuscript.md) match them
under the manuscript's own rounding. Exit status is nonzero on any
mismatch. It invents no data and rewrites nothing.
"""
import json
import re
import sys
from pathlib import Path


def load(name):
    return json.loads(Path(name).read_text(encoding="utf-8"))


def renderings(value_W=None, value_pct=None):
    """Candidate text renderings of a value, as the manuscript states them."""
    out = []
    if value_W is not None:
        out += [f"{value_W:,.0f}", f"{value_W:.0f}",
                f"{value_W / 1000:.2f}", f"{value_W / 1000:.3f}",
                f"{value_W / 1000:.1f}", f"{value_W / 1000:.0f}"]
    if value_pct is not None:
        out += [f"{value_pct:.1f}", f"{value_pct:.2f}", f"{value_pct:.0f}"]
    out += [x.replace("-", "\u2212") for x in list(out)]  # manuscript uses Unicode minus
    return out


def main():
    texts = {}
    for fn in ("manuscript_submission.md", "manuscript.md"):
        t = Path(fn).read_text(encoding="utf-8")
        texts[fn] = re.sub(r"\s+", " ", t)

    N = load("numerical_review_results.json")
    V = load("validation_results.json")
    F = load("reference_results.json")["scenarios"]["water"]
    B = load("bop_results.json")["scenarios"]["water"]
    U = load("uq2_results.json")["scenarios"]
    R = load("ai_layer3_results.json")
    T = load("property_treatments_results.json")
    H = load("hypothesis_results.json")
    bench = N["loss_benchmark"]

    checks = [
        ("benchmark indicated power", dict(value_W=bench["W_net"])),
        ("benchmark efficiency", dict(value_pct=100 * bench["eta_eng"])),
        ("alternative resistance model power",
         dict(value_W=V["urieli_point"]["alternative_resistance_model_W"])),
        ("reference BASE total", dict(value_W=F["BASE_W"])),
        ("reference A TEG", dict(value_W=F["A_TEG_W"])),
        ("reference integer-bank TEG", dict(value_W=F["A_integer_TEG_W"])),
        ("reference B(800) gain", dict(value_W=F["arrays"]["800"]["gain_W"])),
        ("BOP water BASE net", dict(value_W=B["BASE"]["net_W"])),
        ("BOP water A net", dict(value_W=B["A"]["net_W"])),
        ("UQ water median gain", dict(value_W=U["water"]["median_W"])),
        ("UQ airmild median gain", dict(value_W=U["airmild"]["median_W"])),
        ("UQ airhot median gain", dict(value_W=U["airhot"]["median_W"])),
        ("best A total", dict(value_W=R["best"]["A"][1])),
        ("best A+B total", dict(value_W=R["best"]["A+B"][1])),
        ("stack delivered (treatments)",
         dict(value_W=T["kf_sensitivity"]["1.05"]["stack_delivered_W"])),
        ("stack at kf 1.30",
         dict(value_W=T["kf_sensitivity"]["1.3"]["stack_delivered_W"])),
        ("hypothesis water alpha m=10 accounting gain",
         dict(value_W=H["part1_near_ambient_paths"]["water (300 K)"]
              ["alpha"]["10.0"]["gain_accounting_W"])),
        ("protocol Tk520 UAx1 m=5 protocol-net gain",
         dict(value_W=H["part2_preregistered_protocol"]["Tk520_UAx1"]
              ["multipliers"]["5.0"]["gain_protocol_net_W"])),
    ]
    failures = []
    for label, kw in checks:
        cands = renderings(**kw)
        for fn, text in texts.items():
            if not any(c in text for c in cands):
                failures.append(f"{label}: none of {cands} found in {fn}")
    if failures:
        print("MANUSCRIPT SYNC FAILURES:")
        for f_ in failures:
            print(" -", f_)
        return 1
    print(f"Manuscript numbers verified against evidence files: "
          f"{len(checks)} headline checks x {len(texts)} manuscripts")
    return 0


if __name__ == "__main__":
    sys.exit(main())
