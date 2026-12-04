# Literature comparison — Stirling–TEG hybrid placement

**Purpose:** Position our simulation-only placement study against the closest published
Stirling–thermoelectric (TEG) hybrid work, field by field, with a source for every claim.

**Evidence rule used throughout:** All three *Applied Thermal Engineering* papers are
paywalled. No accessible full text was found for them (Semantic Scholar lists no open-access
PDF for any of the three). Every statement about them below therefore rests on the
publisher / university record of the **abstract**, plus detailed secondary summaries where
noted, and is marked accordingly. Anything the abstract does not establish is written as
**"not obtainable"** — it is *not* inferred from the title or from citing papers.
Bekele & Ancha (2022) is open access and was read in full text.

**Our study, in one paragraph (the comparator):** Simulation-only, head-to-head placement
comparison with a **finite** heat source — an 1100 K exhaust stream, heat-capacity rate
150 W/K, heater UA 300 W/K — so the source cools as heat is extracted and no temperature
is imposed for free. Placements: **(A)** TEG bottoming on the exhaust *downstream* of the
Stirling heater; **(B)** TEG inserted *in series in the engine's cold-end rejection path*;
**(A+B)** both. BASE and B share the **same** cold-side exchanger (fair cooling — B is not
given a better cooler than the engine it penalises); A uses a separate coolant loop.
Findings: A adds substantial power; B is a net liability at every evaluated point, because
raising the engine cold end costs more engine power than the TEG harvests; a
harvest–penalty accounting identity screens the placement before any detailed design.

---

## 1. Comparison table

| Field | **1. Hasanpour Omam 2021** — Otto–ATEG–Stirling | **2. Mohammadnia & Ziapour 2020** — CPV/Stirling/TEG, beam splitter | **3. Mohammadnia et al. 2020** — TEG as cavity controller, dish-Stirling | **4. Mohammadnia et al. 2020 (ECM)** — hybrid energy harvesting | **5. Bekele & Ancha 2022** — dish/Stirling/TEG irrigation | **6. Rahman & Mahkamov 2015/16** — TEG–LTD Stirling |
|---|---|---|---|---|---|---|
| **Citation / DOI** | *Appl. Therm. Eng.* 183, 116210. DOI: 10.1016/j.applthermaleng.2020.116210 | *Appl. Therm. Eng.* 180, 115799. DOI: 10.1016/j.applthermaleng.2020.115799 | *Appl. Therm. Eng.* 165, 114568. DOI: 10.1016/j.applthermaleng.2019.114568 | *Energy Convers. Manag.* 205, 112352. DOI: 10.1016/j.enconman.2019.112352 | *Heliyon* 8, e10629. DOI: 10.1016/j.heliyon.2022.e10629 | ASME IMECE2015-53320. DOI: 10.1115/IMECE2015-53320 |
| **Integration arrangement — where exactly the TEG sits** | **Upstream / on the heater, not in the cooler and not downstream bottoming.** A Stirling engine is added to recover a gasoline (Otto) engine's exhaust heat. Its heater had to be redesigned for the project: a shell-and-tube heat exchanger **with places to install thermoelectric modules on its shell**. The ATEG therefore sits on the Stirling *heater*, intercepting exhaust heat at the hot end, in parallel/competition with heat delivery to the Stirling working gas. Abstract via Semantic Scholar [S1]. | **On the Stirling rejection path, by the authors' description — but asserted penalty-free.** A "novel TEG heat exchanger used to harvest energy from rejected heat of the Stirling engine, while it doesn't have any adverse effect on performance of the Stirling engine." The abstract does not say whether the TEG is in series in the cooler (raising $T_k$) or in a side/bypass exchanger, and gives no cold-end temperature rise. Series-vs-bypass detail: **not obtainable**. Aalborg University record of abstract [S2]; abstract via Semantic Scholar [S5]. | **At the hot end, inside the solar receiver cavity, upstream of / around the heater — the opposite end from our B.** Solar TEGs in the cavity act as a **cavity temperature controller**: they bleed off heat to stop the Stirling hot side exceeding a critical temperature at midday, allowing a larger solar concentration. Aalborg record [S3]; abstract [S6]. | Same cavity-STEG concept as row 3, embedded in the larger CPV system: STEGs "used in the cavity to protect the Stirling engine from overheating." Aalborg record [S4]; abstract via Semantic Scholar. | **Not in the Stirling cooler.** In the full text the TEG is a separate Bi₂Te₃ unit fed from the dish receiver / working-fluid outlet stream, analysed as its own subsystem (hot-/cold-junction balances, Eqs. 18–21); the Stirling engine is analysed separately with its own heater/cooler (expansion gas 413.8 K, compression gas 303.15 K). The TEG does not sit in series in the Stirling rejection path and no $T_k$ penalty is coupled back into the engine model. Full text, PMC [S7]. | **Upstream of the Stirling, in series on the heat-supply side — the mirror image of our B.** The question posed is whether enough heat flux reaches the *heating part* of a low-temperature-difference (LTD) Stirling engine **from the "cold" side of the TEG**: i.e. the TEG is the topping device and the Stirling is fed with the TEG's rejected heat. Northumbria record of abstract [S8]. |
| **Heat source / sink boundary conditions — finite stream or imposed temperatures?** | Source is a real gasoline-engine exhaust (finite in reality; Stirling power is reported over an exhaust temperature range, 358–535 °C). Whether the model treats the exhaust as a finite stream with a heat-capacity rate and a heater pinch, or as imposed gas temperatures at each operating point: **not obtainable** from the abstract. Sink / TEG cold-side condition: **not obtainable**. | Solar input split by a spectral beam splitter between CPV and Stirling; the design variable is the splitter cut-off wavelength. No finite exhaust stream exists in this system. TEG sink condition and any cold-end temperature imposed on the Stirling: **not obtainable** from the abstract. | Solar (dish) input varying over the day; cavity / hot-side temperature is the controlled variable, capped at a "critical temperature defined for the system." Sink condition for the TEG cold side: **not obtainable** from the abstract. | Solar input at Aalborg, Denmark; daily simulation, peak condition quoted at 455 suns. TEG sink condition: **not obtainable** from the abstract. | **Imposed temperatures, explicitly.** Stirling expansion / compression gas temperatures are fixed inputs (413.8 K / 303.15 K, Table of engine parameters); the TEG parametric study fixes the cold side at 323.15 K while the heat-source temperature is varied (full text §3.4, §4.3 and Fig. 15 discussion) [S7]. No finite-stream source and no coupled cooler. | Heat flux to the LTD Stirling hot plate is the quantity of interest; boundary temperatures / flux model beyond the abstract: **not obtainable** (publisher-elided abstract; secondary abstract only) [S8]. |
| **Model type and validation — against what data?** | Component modelling + CFD. "A gasoline engine, a Stirling engine, and a commercial thermoelectric module were first modeled and validated" — validated **against what data is not stated in the abstract** (**not obtainable**). The redesigned heater heat exchanger was then analysed in **ANSYS CFX**. [S1] | **Theoretical simulation in Engineering Equation Solver (EES)** only, per the abstract. No validation claim in the abstract; validation against any experiment: **not obtainable / none stated**. [S2][S5] | **Coupled analytical model** developed in the study, per the abstract. No validation claim in the abstract; validation: **not obtainable / none stated**. [S3][S6] | Coupled governing equations solved in EES; abstract states the analytical model's results "are in good agreement with experimental results and previous studies for the considered energy harvesting mechanisms" — i.e. component-level agreement with *other* published experiments, not a validation of this integrated system on hardware. [S4] | Analytical / numerical: second-order (ideal) adiabatic Stirling model; TEG from standard junction energy balances with a commercial module's datasheet parameters (TEHP1-12635-1.2, Bi₂Te₃). Solar resource estimates cross-checked against SWERA / Meteonorm / RETScreen / NASA data (within a few %); **no experimental validation of the engine or the TEG system** is reported in the full text. [S7] | Performance analysis (modelling) of single-layer, cascaded two-layer, and combined three-layer TEG arrangements. Validation: **not obtainable** from the available abstract. [S8] |
| **Auxiliaries / cooling burdens costed?** | **Partly, on the gas side only, as far as the abstract shows:** the one burden quantified is the heater pressure drop — maximum ≈ 2.63 mbar. Coolant pumping, fan power, or any extra cooling burden for the TEG cold side: **not obtainable / none stated in the abstract**. [S1]; the 2.63 mbar figure is independently repeated in a secondary summary [S9]. | **No — as far as the abstract shows.** No pumping, fan, or added-cooling cost is mentioned, consistent with the claim of "no adverse effect": if the TEG is in the rejection path, the thermal resistance it adds is not costed in the abstract. Any costing in the full text: **not obtainable**. | **No costing stated in the abstract.** The TEG's benefit is framed as protection + extra generation, not net of a cooling burden. Full-text detail: **not obtainable**. | **Cost *performance* (economics) is estimated** for the harvester components — CPV and STEG rank highest — but that is a cost-per-output comparison, not a costing of pumping/fan auxiliaries or of a cold-end penalty. [S4] | **No.** No pumping/fan auxiliary for the TEG cold side is costed in the full text; the cold side is simply held at a fixed temperature (see above), which is exactly the "free cooling" assumption our fair-cooling comparison removes. [S7] | **Not obtainable.** |
| **Main quantitative conclusions (as reported)** | TEG module set net power **223–528 W**; Stirling power **1.8–6.8 kW** over the 358–535 °C range; combined-cycle power **+≈7%** and efficiency **+≈2.5%**; fuel consumption **−≈8%**, of which **≈0.7 percentage points** are attributed to the TEG modules. [S1][S9] | Best system performance at a beam-splitter cut-off wavelength of **875 nm**; TEG modules harvest **≈400 W** from the Stirling engine's rejected heat. (The 400 W figure is repeated in later citing work [S10].) No Stirling power loss is reported — the harvest is presented as pure gain. [S2][S5] | Dish-Stirling generates **14.1 kW at solar noon**; the cavity-control strategy improves overall performance by **20–30% in the beginning and ending hours** of the day, and permits higher concentration at midday. A citing full text (Bekele) adds that in this line of work the TEG harvested "up to 1.2 kW at midday" with a 9 m dish — treat that number as **secondary-source only** [S7, lit. review]. [S3][S6] | Overall system conversion efficiency **21.8%**, total electric output **45.4 kW at 455 suns** at peak irradiance; STEG produces **1.2 kW** in that period. [S4] | At heat-source temperature 413.8 K: TEG maximum **5.2 W at 2.78%** efficiency; Stirling thermal efficiency **18.61%**, driving a pump delivering a cumulative **173,594.95 L/day**. TEG output is three orders of magnitude below the engine scale and is not netted against any engine loss. [S7] | Single- and two-layer TEGs both provide sufficient heat flux to drive an LTD Stirling; total power output is considerably higher for some multi-layer combinations (single- and three-layer couplings named). No absolute power figures in the available abstract: **not obtainable**. [S8] |

### Other Stirling–TEG work found (searched, not tabulated in full)

- **Al-Nimr & Al-Ammari 2020**, *Renewable Energy* 153, 1053–1066 — Stirling / vacuum
  evaporator / **thermoelectric *cooler* (TEC)**, i.e. the thermoelectric device is a
  *load* driven by the Stirling (for condensation in desalination), not a generator
  harvesting heat. Rejected heat from the Stirling cold side and the TEC hot side preheats
  saline water. Overall efficiency 65.8%, net power 506 W at the quoted optimum.
  **Not a TEG-placement study**; included here so it is not mistaken for one. [S11]
- **Feng et al. and Mehrpooya et al.** (as summarised in Bekele's literature review):
  linear-Fresnel / parabolic-dish systems combining Stirling + TEG, reporting subsystem
  outputs of 1.46 kW at 39.52% (with phase-change storage) and an optimum 26.2 kW at
  39.17% respectively. Both are solar, whole-system optimisations; neither isolates a
  cold-end insertion penalty. **Secondary-source only — full texts not obtained.** [S7]
- **US Patent 10,876,456** — TEG module in fluid communication with the *exhaust* of a
  Stirling-electric hybrid vehicle (exhaust bottoming, conceptually closest to our A, in a
  patent, with back-pressure explicitly designed against). Not peer-reviewed evidence and
  no placement comparison. [S12]
- **Search result, stated plainly:** no published paper was found that (a) inserts a TEG in
  series in a Stirling engine's **cold-end / cooler / rejection path**, (b) charges the
  resulting rise in engine cold-end temperature back against the engine's own power, and
  (c) compares that placement head-to-head with exhaust bottoming under identical,
  fair boundary conditions. Mohammadnia & Ziapour 2020 (row 2) is the nearest miss: it
  harvests Stirling rejected heat and asserts *no adverse effect*, which is precisely the
  assumption a series-insertion analysis has to test rather than assume.

---

## 2. (i) What none of them does that our study does

1. **A placement *comparison* at all.** Every paper above studies **one** arrangement and
   reports its (positive) output. None evaluates A vs B vs A+B for the *same* engine, the
   *same* source and the *same* sink. Omam puts the TEG on the heater; Mohammadnia et al.
   put it in the cavity; Mohammadnia & Ziapour harvest rejection heat; Rahman & Mahkamov
   feed a Stirling from a TEG. The placements are never alternatives inside one study.
2. **Charging the cold-end penalty to the placement that causes it.** Row 2 claims ≈400 W
   from rejected heat with "no adverse effect on performance of the Stirling engine."
   No paper in the set reports a $\Delta T_k$, a $\partial W/\partial T_k$, or a net
   (harvest − engine loss) figure for a rejection-path TEG. Our B is negative *because*
   that term is included; the literature's B-equivalents are positive *because* it is not.
3. **A finite heat source.** Our 1100 K stream (150 W/K, heater UA 300 W/K) cools as the
   heater and the bottoming TEG extract heat, so A competes for a depleting stream and a
   pinch can bind. The solar papers have an effectively imposed receiver/cavity
   temperature or a daily irradiance profile; Bekele fixes the engine's gas temperatures
   outright; Omam's treatment of the exhaust as finite or imposed is not obtainable from
   the abstract, and no heater pinch result is reported in it.
4. **Fair cooling.** BASE and B share the identical cold-side exchanger in our study, so B
   cannot win by quietly receiving a better cooler. Bekele instead *fixes* the TEG cold
   side at 323.15 K; the other abstracts state no sink condition at all. A fixed cold-side
   temperature is an infinite-UA cooler supplied for free.
5. **Costed auxiliaries / cooling burden as part of the placement verdict** — a separate
   coolant loop for A, shared fair cooling for B. Of the set, only Omam quantifies any
   burden (heater $\Delta p$ ≈ 2.63 mbar, a gas-side cost of the *heater* redesign), and
   none costs the pumping/fan power needed to hold a TEG cold side down.
6. **A screening identity, not just a case result.** Our harvest–penalty accounting
   (TEG harvest vs $|\partial W/\partial T_k|\,\Delta T_k$ + auxiliaries) is a *pre-design
   test* that can reject a placement before a system model is built. None of the papers
   offers a criterion of this kind; each reports numbers for its own configuration only.
7. **A negative result, reported as a result.** B is a net liability at every evaluated
   point. The published set contains no negative placement verdict — every hybrid is
   reported as an improvement, which is what a literature built on un-costed penalties
   would be expected to produce.

## 3. (ii) What they do that ours does not

1. **Other system contexts and other value streams.** Omam closes the loop to a real
   gasoline engine and reports a **fuel-consumption** benefit (−≈8%); the Mohammadnia
   papers optimise a **spectral beam splitter / CPV split** (875 nm optimum) and a
   **daily solar** operating strategy; Bekele delivers an **application output**
   (litres of irrigation water per day). Ours is a single-source, steady placement study
   with no prime mover upstream, no optics, and no end-use load.
2. **A control / protection function for the TEG.** In rows 3–4 the TEG is not primarily a
   generator: it is a **thermal-overload protector** that caps the cavity temperature and
   thereby *enables* higher concentration and +20–30% shoulder-hour performance. That is
   a benefit category — operability, not watts — that our accounting does not credit to
   any placement. A B-type device that also relieved a cooling constraint could in
   principle earn such a credit; our study does not model one.
3. **Hardware-adjacent work.** Omam designs a specific shell-and-tube heater and runs
   **ANSYS CFX** on it, with a pressure-drop result; Rahman & Mahkamov address physical
   multi-layer module arrangements; Bekele uses a named commercial module's datasheet.
   Ours is device-agnostic simulation with no CFD, no geometry, and no hardware.
4. **Component validation claims.** Omam states the engine, Stirling and commercial TEG
   models were "modeled and validated" (against unstated data); the ECM paper claims
   agreement with experimental results and previous studies for its mechanisms. Our
   engine core is validated against published GPU-3 data (per the project record), but
   the *placement system* — like theirs — has no integrated hardware validation; we
   should not claim a validation advantage at system level.
5. **Economics.** The ECM paper estimates cost performance of each harvester; none of
   our placement verdicts is monetised.

## 4. (iii) One specific, testable hypothesis for a defensible new result

> **Hypothesis (ZT-threshold crossover at high rejection temperature).**
> Cold-end insertion (B) becomes net-positive **iff** the TEG's effective figure of merit
> exceeds a threshold of order $ZT^\ast \approx 4$ **when the engine rejects heat at a
> high cold-end temperature** ($T_k \gtrsim 450$ K, i.e. a low source-to-sink temperature
> ratio), with high-UA cooling so that the coolant-side temperature drop does not add to
> the TEG's own $\Delta T$. With present commercial Bi₂Te₃-class material ($ZT \approx 1$)
> B stays negative at *every* $T_k$ — consistent with our findings — so the crossover is
> a material-and-regime statement, not a design-tuning statement.

**Reasoning (first-order, stated so it can be falsified).** Inserting the TEG raises the
engine cold end by roughly the temperature drop across the TEG itself,
$\Delta T_k \approx \Delta T_{\mathrm{TEG}}$, if its cold face is held at the original
coolant temperature. Then, per kelvin of cold-end rise:

- **Penalty rate:** $|\partial W/\partial T_k|$. For an ideal Stirling,
  $W \propto (T_h - T_k)$, so $|\partial W/\partial T_k| \approx W/(T_h - T_k)$.
- **Harvest rate:** the TEG converts rejected heat $Q_{\mathrm{rej}}$ at a small-$\Delta T$
  efficiency $\eta_{\mathrm{TEG}} \approx ZT\,\Delta T/(4T_k)$ (maximum-power, small-signal
  form), i.e. a harvest per kelvin of $\approx Q_{\mathrm{rej}}\, ZT/(4T_k)$.
- **Ratio:** with $Q_{\mathrm{rej}}/W = T_k/(T_h - T_k)$ for the ideal engine, harvest ÷
  penalty $\approx ZT/4$ — *independent of temperatures to first order*. Hence B is
  net-positive only for $ZT \gtrsim 4$ in the ideal limit, and real engines (regenerator
  and flow losses making $|\partial W/\partial T_k|$ larger, contact resistances and
  coolant-side $\Delta T$ making the effective $\Delta T_{\mathrm{TEG}}$ smaller than
  $\Delta T_k$) push $ZT^\ast$ **above** 4. High $T_k$ enters through the *finite*-$\Delta T$
  correction and through material reality: $ZT \approx 3$–4-class materials
  (skutterudites / half-Heuslers / segmented legs) exist at 450–600 K, not at 320 K,
  and a high-$T_k$ engine also rejects more heat per unit work, enlarging the harvestable
  stream once the threshold is crossed.

**How to test it (with the existing model, no new physics):**
1. Sweep $ZT \in \{0.5, 1, 2, 3, 4, 5\}$ × base $T_k \in \{320, 380, 450, 520\}$ K ×
   cold-side UA ∈ {fair (BASE-identical), 4× fair}, holding source, heater UA and engine
   geometry fixed; record net $\Delta W_B = W_{\mathrm{TEG}} - |\Delta W_{\mathrm{eng}}| -
   W_{\mathrm{aux}}$ at each point.
2. **Prediction to falsify:** the zero-crossing $ZT^\ast(T_k)$ is $>4$ everywhere,
   decreases towards ≈4 as $T_k$ rises and UA increases, and *no* crossing exists at
   $ZT \le 2$ for any $T_k$ — i.e. no cooling or sizing tweak rescues B with
   near-term materials.
3. **Defensible either way:** if the crossover appears where predicted, B is rehabilitated
   for a named, bounded regime (high-$T_k$, high-$ZT$, high-UA) and the screening identity
   gains a quantitative threshold; if $ZT^\ast$ comes out far above the $ZT/4$ estimate,
   the discrepancy measures exactly how much real-engine cold-end sensitivity exceeds the
   ideal — itself a publishable number, and it strengthens the negative verdict for B.

*Status of this section:* our derivation and proposal, not a literature finding. The
$ZT/4$ ratio is a first-order ideal-engine estimate and must be replaced by the model's
own $\partial W/\partial T_k$ and TEG curves before it is quoted in the manuscript.

---

## Sources

- **[S1]** Hasanpour Omam, S. (2021). Exhaust waste energy recovery using Otto-ATEG-Stirling
  engine combined cycle. *Applied Thermal Engineering*, 183, 116210.
  DOI: 10.1016/j.applthermaleng.2020.116210 — abstract via Semantic Scholar API
  (api.semanticscholar.org, paper 7d304532dad70c6da2a53ae411a5db5355020ead); Crossref
  record confirms author, volume, article number. Full text paywalled — not obtained.
- **[S2]** Mohammadnia, A. & Ziapour, B. M. (2020). Investigation effect of a spectral beam
  splitter on performance of a hybrid CPV/Stirling/TEG solar power system. *Applied
  Thermal Engineering*, 180, 115799. DOI: 10.1016/j.applthermaleng.2020.115799 — abstract,
  Aalborg University Research Portal:
  https://vbn.aau.dk/en/publications/investigation-effect-of-a-spectral-beam-splitter-on-performance-o-2
- **[S3]** Mohammadnia, A., Ziapour, B. M., Sedaghati, F., Rosendahl, L. & Rezania, A.
  (2020). Utilizing thermoelectric generator as cavity temperature controller for
  temperature management in dish-Stirling engine. *Applied Thermal Engineering*, 165,
  114568. DOI: 10.1016/j.applthermaleng.2019.114568 — abstract, Aalborg University
  Research Portal:
  https://vbn.aau.dk/en/publications/utilizing-thermoelectric-generator-as-cavity-temperature-controll/
- **[S4]** Mohammadnia, A., Rezania, A., Ziapour, B. M., Sedaghati, F. & Rosendahl, L.
  (2020). Hybrid energy harvesting system to maximize power generation from solar energy.
  *Energy Conversion and Management*, 205, 112352.
  DOI: 10.1016/j.enconman.2019.112352 — abstract, Aalborg University Research Portal.
- **[S5]** Mohammadnia & Ziapour 2020 (115799) — abstract via Semantic Scholar API
  (paper b050f133a5faee6b047e59dea745aa76a6f22513), identical to [S2].
- **[S6]** Mohammadnia et al. 2020 (114568) — abstract via Semantic Scholar API
  (paper 75e10cba0d1a324f65e510a5cf1a219d7e610205), identical to [S3].
- **[S7]** Bekele, E. A. & Ancha, V. R. (2022). Transient performance prediction of solar
  dish concentrator integrated with Stirling and TEG for small scale irrigation system:
  A case of Ethiopia. *Heliyon*, 8, e10629. DOI: 10.1016/j.heliyon.2022.e10629 —
  **full text read**, PMC: https://pmc.ncbi.nlm.nih.gov/articles/PMC9494259/
  (engine parameters incl. 413.8 K / 303.15 K; TEG §3.4; cold side fixed at 323.15 K in
  §4.3; literature-review summaries of Feng, Mehrpooya and Mohammadnia cavity work).
- **[S8]** Rahman, M. W. & Mahkamov, K. (2016). Performance Analysis of Multi-Layer
  Thermoelectric Generators to be Used in a Thermoelectric Generator-Stirling Engine
  Hybrid System. *Proc. ASME IMECE2015*, V06AT07A039.
  DOI: 10.1115/IMECE2015-53320 — abstract, Northumbria University Research Portal:
  https://researchportal.northumbria.ac.uk/en/publications/performance-analysis-of-multi-layer-thermoelectric-generators-to-
- **[S9]** Secondary summary of [S1] in Vu Quang, K. et al. (2021), *Applied Thermal
  Engineering*, 195, 117229 (introduction): "maximum pressure drop is about 2.63 mbar…
  net power generated by the system ranges from 223 to 528 W, and the Stirling engine
  power for the temperature ranges from 358 °C to 535 °C was reported to be 1.8–6.8 kW…
  total combined cycle power and efficiency increased by 7% and 2.5% respectively" —
  via the citing paper's text as indexed by Scribd/Google-indexed PDF.
- **[S10]** Secondary confirmation of the ≈400 W rejected-heat figure from [S2]:
  Mishamandani, A. S. et al. (2024), *Renewable Energy Focus*, 50, 100610 (ScienceDirect
  abstract page): "Mohammadnia et al. have taken advantage of TEGs to recover the energy
  losses of Stirling engine and managed to generate a power of 400 W."
- **[S11]** Al-Nimr, M. A. & Al-Ammari, W. A. (2020). A novel hybrid and interactive solar
  system consists of Stirling engine / vacuum evaporator / thermoelectric cooler for
  electricity generation and water distillation. *Renewable Energy*, 153, 1053–1066 —
  abstract via RePEc: https://ideas.repec.org/a/eee/renene/v153y2020icp1053-1066.html
- **[S12]** Junio, M. A. et al. US Patent 10,876,456 (2020). Thermoelectric heat energy
  recovery module generator for application in a Stirling-electric hybrid automobile —
  TEG module in fluidic communication with the Stirling engine's exhaust flow:
  http://patents.justia.com/patent/10876456

*Compiled 2026-12-04. Paywalled full texts (S1–S4) were not obtained; all claims about
them are abstract-level and marked as such above.*
