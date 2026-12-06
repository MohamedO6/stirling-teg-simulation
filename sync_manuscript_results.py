"""
Numeric synchronisation check: manuscript_submission.md (the single
canonical manuscript; the former byte-identical manuscript.md copy was
removed in the ATE submission cleanup) against the stored result files.

Round 2: 18 headline checks x 2 manuscripts.
Round 3 (2026-12-04): extended to a full audit -- every cell of Table 2
(60 cells), the Section 3.5 pathway table, the Section 3.5 absolute-ZT
table, the reference B-gain triples for all three scenarios, and every
audited percentage, each recomputed from the current result files
(bop_results.json, ai_layer3_results.json, uq2_results.json,
hypothesis_results.json, validation_results.json,
reference_results.json, property_treatments_results.json,
numerical_review_results.json, de_reevaluation.json). Percentages are
checked together with the basis named in the text (accounting /
delivered-electrical / net). Stale superseded strings are checked
absent. The verifier invents no data and rewrites nothing.

Round 4 (2026-12-04): the UA-contrast decomposition of Section 3.5 /
Section 2.6(a) is recomputed from the stored protocol records (matched
fair vs 4x UA states: coolant re-solve, cold-end and junction shifts,
engine-power and delivered-harvest changes, auxiliary-term change,
protocol-net gain change), and stale-string guards cover the removed
auxiliary-only / fixed-junction-state UA claims and the removed
threshold-as-fact ZT phrasings.
"""
import json
import math
import re

R = lambda fn: json.load(open(fn))
bop = R("bop_results.json")
ai3 = R("ai_layer3_results.json")
uq = R("uq2_results.json")["scenarios"]
hyp = R("hypothesis_results.json")
val = R("validation_results.json")
ref = R("reference_results.json")
num = R("numerical_review_results.json")
der = R("de_reevaluation.json")

fails = []
count = [0]


def expect(text, s, label):
    count[0] += 1
    if s not in text:
        fails.append(f"{label}: missing {s!r}")


def expect_absent(text, s, label):
    count[0] += 1
    if s in text:
        fails.append(f"{label}: stale string present {s!r}")


def num_cells(line):
    return [c.strip().strip("*") for c in line.strip().strip("|").split("|")]


def close(a, b, tol):
    return abs(a - b) <= tol


def check_tables(text, tag):
    # ---- Table 2: all 60 numeric cells, parsed row by row ----
    scen_label = {"water": "Water", "airmild": "Air mild",
                  "airhot": "Air hot"}
    cfg_label = {"BASE": "BASE", "A": "A", "B800": "B (800)",
                 "AB800": "A+B (800)"}
    fields = ["indicated_W", "plus_conditioned_teg_W", "delivered_W",
              "net_W", "aux_W"]
    rows = {}
    for line in text.splitlines():
        if line.startswith("| Water |") or line.startswith("| Air "):
            cells = num_cells(line)
            rows[(cells[0], cells[1])] = cells[2:7]
    for sk, sl in scen_label.items():
        for ck, cl in cfg_label.items():
            key = (sl, cl)
            count[0] += 1
            if key not in rows:
                fails.append(f"{tag} Table2 {key}: row missing")
                continue
            for j, f in enumerate(fields):
                count[0] += 1
                got = float(rows[key][j].replace(",", ""))
                want = bop["scenarios"][sk][ck][f]
                if not close(got, want, 0.51):
                    fails.append(f"{tag} Table2 {key} {f}: text {got} "
                                 f"vs stored {want:.1f}")
    # ---- Section 3.5 pathway table (water, accounting basis) ----
    p1 = hyp["part1_near_ambient_paths"]["water (300 K)"]
    prow = {"Seebeck-only": "alpha", "Resistivity-only": "rho",
            "Conductivity-only": "k", "Joint": "joint"}
    seen = set()
    for line in text.splitlines():
        for lab, key in prow.items():
            if line.startswith(f"| {lab}"):
                cells = num_cells(line)
                seen.add(key)
                for j, m in enumerate(("2.0", "4.0", "10.0")):
                    count[0] += 1
                    got = float(cells[1 + j].replace("\u2212", "-"))
                    want = p1[key][m]["gain_accounting_W"]
                    if not close(got, want, 0.51):
                        fails.append(f"{tag} pathway {key} m={m}: text "
                                     f"{got} vs stored {want:.1f}")
                r10 = p1[key]["10.0"]
                for j, f in ((4, "dT_j_K"), (5, "Tk_engine_K")):
                    count[0] += 1
                    got = float(cells[j])
                    if not close(got, r10[f], 0.051):
                        fails.append(f"{tag} pathway {key} {f}: text "
                                     f"{got} vs stored {r10[f]:.2f}")
    count[0] += 1
    if seen != set(prow.values()):
        fails.append(f"{tag} pathway table: rows found {seen}")
    # ---- Section 3.5 absolute-ZT table ----
    az = hyp["part2_absolute_zt"]
    tab, sweep = az["tabulation_multiplier_sweep"], az["absolute_sweep"]
    for line in text.splitlines():
        mrow = re.match(r"\| (320|380|450|520) \|", line)
        if not mrow:
            continue
        tk = mrow.group(1)
        cells = num_cells(line)
        count[0] += 1
        for j, mk in ((2, "1.0"), (3, "5.0")):
            count[0] += 1
            got = float(cells[j])
            want = tab[f"Tk{tk}_UAx1"][mk]
            if not close(got, want, 0.006):
                fails.append(f"{tag} absZT Tk{tk} m={mk}: text {got} "
                             f"vs stored {want:.3f}")
        count[0] += 1
        got_m = float(cells[4])
        want_m = sweep[f"Tk{tk}_UAx1"]["5.0"]["m_required"]
        if not close(got_m, want_m, 0.06):
            fails.append(f"{tag} absZT Tk{tk} m_req: text {got_m} "
                         f"vs stored {want_m:.2f}")
        gains = cells[5].replace("\u2212", "-").split("/")
        for j, ua in enumerate(("UAx1", "UAx4")):
            count[0] += 1
            got = float(gains[j])
            want = sweep[f"Tk{tk}_{ua}"]["5.0"]["gain_protocol_net_W"]
            if not close(got, want, 0.51):
                fails.append(f"{tag} absZT Tk{tk} {ua} gain@ZT5: text "
                             f"{got} vs stored {want:.1f}")


def check_values(text, tag):
    S = lambda s, lab: expect(text, s, f"{tag} {lab}")
    A = lambda s, lab: expect_absent(text, s, f"{tag} {lab}")
    pct = lambda a, b: f"{100 * (a / b - 1):+.0f}%"
    uni = lambda s: s.replace("-", "\u2212")
    # headline set (round 2, corrected schemas)
    sc = bop["scenarios"]
    S(f"{sc['water']['A']['net_W']:,.0f}", "A BOP-net water")
    S(f"{ref['scenarios']['water']['A_integer_TEG_W']:,.0f}",
      "A integer TEG")
    S(f"{ref['scenarios']['water']['A_TEG_W']:,.0f}", "A conditioned TEG")
    S(f"{ai3['best']['A'][1] / 1000:.2f} kW", "best A")
    S(f"{ai3['best']['A+B'][1] / 1000:.2f} kW", "best A+B")
    S(f"{100 * uq['water']['upper_95_probability_positive']:.1f}%",
      "Clopper-Pearson bound")
    S(uni(f"{hyp['part1_near_ambient_paths']['water (300 K)']['alpha']['10.0']['gain_accounting_W']:.0f}"),
      "alpha m10 gain")
    S(f"{num['loss_benchmark']['W_net'] / 1000:.2f} kW", "benchmark kW")
    S(f"{val['urieli_point']['power_error_pct']:+.1f}%", "benchmark error")
    # reference B gains, all scenarios (accounting basis)
    for sk in ("water", "airmild", "airhot"):
        arr = ref["scenarios"][sk]["arrays"]
        S(uni("/".join(f"{arr[str(n)]['gain_W']:,.0f}"
                       for n in (200, 400, 800))), f"B gains {sk}")
    # air advantages with named bases (delivered pre-aux / net)
    S(f"{pct(sc['airmild']['A']['delivered_W'], sc['airmild']['BASE']['delivered_W'])}"
      f" (mild) / {pct(sc['airhot']['A']['delivered_W'], sc['airhot']['BASE']['delivered_W'])}"
      " (hot) (pre-auxiliary, delivered-electrical basis)",
      "air delivered advantage")
    S(f"{pct(sc['airmild']['A']['net_W'], sc['airmild']['BASE']['net_W'])}"
      f" (mild) / {pct(sc['airhot']['A']['net_W'], sc['airhot']['BASE']['net_W'])}"
      " (hot)** on the net basis", "air net advantage")
    S(f"{pct(sc['water']['A']['net_W'], sc['water']['BASE']['net_W'])}",
      "water net advantage")
    A("+109%", "stale mixed-basis advantage")
    # validation details
    ratios = [r["brake_over_model"] for rows in
              val["table3_5_heater_series"].values() for r in rows]
    S(f"{min(ratios):.2f}\u2013{max(ratios):.2f}", "Table 3-5 ratio span")
    A("0.79\u20131.14", "stale ratio span")
    S(f"{num['loss_benchmark']['Q_sh_cyc'] * 41.72:.0f} W", "shuttle watts")
    A("338 W", "stale shuttle watts")
    S(f"{val['urieli_point']['Q_h_model_W'] / 1000:.2f} kW", "heater duty")
    # UA values (bop UA_required at the reference; 981 K needs ~360)
    ua = [sc[s]["UA_required_WK"] for s in ("water", "airmild", "airhot")]
    S("/".join(f"{v:.0f}" for v in ua) + " W/K", "UA required triple")
    A("356 W/K", "stale UA 981K")
    A("294/266/237", "stale UA triple")
    # device checks (BVP vs mean-temperature model)
    dev = [d for d in num["devices"] if d["material"] == "bi2te3"
           and d["Th"] == 500.0 and abs(d["r_factor"] - 1.15) < 1e-9
           and d["mesh"] == 160]
    S(uni(f"{dev[0]['power_difference_percent']:.1f}%")
      + " for the standard module", "BVP standard module")
    A("\u22128.2% for the standard module", "stale BVP value")
    maxres = max(abs(d["rel_balance"]) for d in num["devices"])
    S(f"below {math.ceil(maxres * 1e4)}\u00d710\u207b\u2074",
      "BVP residual bound")
    A("below 2\u00d710\u207b\u2074", "stale residual bound")
    # DE re-evaluation (Fix 1)
    ff = der["full_fidelity"]
    S(f"{ff['W_A_W'] / 1000:.2f} kW as configuration A",
      "DE full fidelity")
    S(f"{ff['W_A_integer_bank_W'] / 1000:.2f} kW", "DE integer bank")
    A("reaches 11.20 kW (396 evaluations, bank fraction 0.32)",
      "stale DE claim")
    # protocol absolute ZT (Fix 2)
    az = hyp["part2_absolute_zt"]
    S(f"{az['tabulation_multiplier_sweep']['Tk450_UAx1']['5.0']:.2f}",
      "achieved ZT 450 @m5")
    S(f"{az['tabulation_multiplier_sweep']['Tk520_UAx1']['5.0']:.2f}",
      "achieved ZT 520 @m5")
    S(f"{az['absolute_sweep']['Tk450_UAx1']['5.0']['m_required']:.1f} (450 K)",
      "m required 450")
    S(f"{az['absolute_sweep']['Tk520_UAx1']['5.0']['m_required']:.1f} (520 K)",
      "m required 520")
    # UQ medians (BOP-net basis)
    for sk in ("water", "airmild", "airhot"):
        S(uni(f"{uq[sk]['median_W']:.0f}"), f"UQ median {sk}")


def check_round4(text, tag):
    S = lambda s, lab: expect(text, s, f"{tag} {lab}")
    A = lambda s, lab: expect_absent(text, s, f"{tag} {lab}")
    uni = lambda s: s.replace("-", "\u2212")
    # ---- UA contrast decomposition, recomputed from stored records ----
    p2 = hyp["part2_preregistered_protocol"]
    d = dict(amb=[], tk=[], tcj=[], eng=[], pteg=[], gain=[], aux=[])
    for tk in (320, 380, 450, 520):
        a, b = p2[f"Tk{tk}_UAx1"], p2[f"Tk{tk}_UAx4"]
        d["amb"].append(b["T_amb_K"] - a["T_amb_K"])
        for m in a["multipliers"]:
            ra, rb = a["multipliers"][m], b["multipliers"][m]
            d["tk"].append(rb["Tk_engine_K"] - ra["Tk_engine_K"])
            d["tcj"].append(rb["Tc_j_K"] - ra["Tc_j_K"])
            d["eng"].append(rb["engine_W"] - ra["engine_W"])
            d["pteg"].append(rb["P_teg_delivered_W"]
                             - ra["P_teg_delivered_W"])
            d["gain"].append(rb["gain_protocol_net_W"]
                             - ra["gain_protocol_net_W"])
            d["aux"].append((rb["aux_B_W"] - rb["aux_base_W"])
                            - (ra["aux_B_W"] - ra["aux_base_W"]))
    S(f"{min(d['amb']):.1f}\u2013{max(d['amb']):.1f} K warmer",
      "UA coolant re-solve range")
    S(uni(f"{max(d['gain']):.1f} to {min(d['gain']):.1f} W across the "
          "24 matched states"), "UA gain-change range")
    S(f"{min(d['tcj']):.2f}\u2013{max(d['tcj']):.2f} K higher",
      "UA junction shift range")
    S(f"{abs(max(d['eng'])):.1f}\u2013{abs(min(d['eng'])):.1f} W lower "
      "(largest at Tk 320 K, multiplier 2)", "UA engine-power range")
    S(f"at most {max(abs(v) for v in d['pteg']):.2f} W",
      "UA delivered-harvest bound")
    count[0] += 1
    if not max(abs(v) for v in d["aux"]) < 0.01:
        fails.append(f"{tag} UA aux-term change exceeds the stated "
                     "0.01 W bound")
    S("less than 0.01 W", "UA aux-term statement")
    S("up to \u22480.3 K", "UA shift summary 2.6")
    S("up to \u22485 W", "UA engine summary 2.6")
    # ---- stale guards: removed UA claims (Fix 1) ----
    A("acts only through the auxiliary term", "stale UA aux-only 2.6")
    A("acts only through the small auxiliary term",
      "stale UA aux-only 3.5")
    A("UA lever is weak in this implementation", "stale UA lever claim")
    A("does not change the junction state", "stale UA junction claim")
    A("at most \u22486 W in every condition", "stale UA bound")
    # ---- stale guards: threshold-as-fact ZT phrasings (Fix 2) ----
    A("no crossing occurs at an absolute ZT", "stale abs-ZT fact")
    A("no crossing in any of the eight conditions",
      "stale protocol fact")
    A("no crossing exists at multiplier", "stale protocol existence")
    A("ZT* is above the swept range", "stale ZT-star placement")
    A("No pathway crosses zero", "stale pathway fact")
    A("finds no crossing anywhere", "stale abstract anywhere")
    A("of 5 at any protocol temperature", "stale conclusions scope")
    A("remains negative in all eight conditions",
      "stale abs-ZT sweep scope")
    # ---- required point-wise phrasings (Fix 2) ----
    S("no crossing was observed at an absolute ZT of 5 at any tested "
      "protocol temperature", "abs-ZT point-wise claim")
    S("no crossing at any of the 48 tested points",
      "protocol point-wise claim")
    S("no crossing observed at any tested point with absolute ZT "
      "\u2264 5", "abs-ZT sweep point-wise claim")


for fn in ("manuscript_submission.md",):
    text = open(fn, encoding="utf-8").read()
    check_tables(text, fn)
    check_values(text, fn)
    check_round4(text, fn)

print(f"SYNC: {count[0]} checks, {len(fails)} failures")
for f in fails:
    print("FAIL", f)
raise SystemExit(1 if fails else 0)
