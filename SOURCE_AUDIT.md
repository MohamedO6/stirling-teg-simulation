# Source and claim audit — 2026-12-04 (updated through Correction Round 4)

This is a targeted verification of the manuscript's load-bearing claims,
not a claim that every page of every cited book has been inspected.

| Item | Evidence inspected | Decision |
|---|---|---|
| GPU-3 3,958 W / 35% comparison | [Urieli/Berchowitz case study, p. 35](https://people.ohio.edu/urieli/stirling/engines/Rhombic-GPU-3.pdf) | The source's wording is **"measured indicated power output"** and the manuscript quotes it as such. The earlier brake label and mechanical-efficiency bracketing argument are withdrawn. |
| Engine motion | Same case study, rhombic-drive discussion | The documented rhombic-drive kinematics are implemented in the code (swept volume and phase verified in the test suite); the earlier sinusoidal approximation is superseded. Numerical agreement is not proof of an exact GPU-3 reconstruction. |
| Tube and regenerator dimensions | Same case study, Table 2.5 | Broad geometry is supported. The regenerator velocity-reference question is reconciled (Correction Round 2): the former 24.06 cm² figure traces to an incompatible literature convention (Prieto & García); the primary correlation is the standard Ergun equation on the superficial (gross-area) velocity, its interstitial re-expression uses the transformed coefficients (A·ε, B·ε²) and is asserted identical in the test suite, and the former free-flow variant is retained only as a labelled alternative resistance model in sensitivity analyses. |
| NASA high-power tests | [Thieme, NASA TM-82646](https://ntrs.nasa.gov/citations/19810023544) and its full report | The report gives different test conditions and multiple methods for indicated power. It does not establish a conversion at the 977/288 K comparison point. The manuscript's delivered factor is a stated assumption, η_conv = 0.9215 = 0.97 (drive) × 0.95 (generator), defined in code and text — not a quantity derived from this report. |
| Design manual | [Martini, NASA CR-168088](https://ntrs.nasa.gov/citations/19830022057) | Report identity/year confirmed. It is general design context, not a newly extracted multi-condition validation dataset. |
| Closest exhaust hybrid | [Omam, publisher abstract](https://www.sciencedirect.com/science/article/abs/pii/S1359431120336899) | Title, author and DOI 10.1016/j.applthermaleng.2020.116210 confirmed. The arrangement uses thermoelectric modules on a redesigned Stirling heater; it is not identical to the present exhaust-bottoming layout. |
| Solar hybrid | [Mohammadnia/Ziapour, publisher abstract](https://www.sciencedirect.com/science/article/abs/pii/S1359431120332816) | Metadata/DOI 10.1016/j.applthermaleng.2020.115799 confirmed. Used as context, not evidence of the present placement ranking. |
| Cavity-temperature control | [Author-affiliated university record](https://pure.au.dk/portal/da/publications/utilizing-thermoelectric-generator-as-cavity-temperature-controll/) | Title, authors, DOI and scope checked. It concerns cavity/hot-side temperature management, not direct experimental validation of the present cold-end derivative. |
| PbTe/Bi₂Te₃ property tables | Freer, Ekren, Ghosh, Biswas et al. (2022), J. Phys. Energy 4(2), 022002, DOI 10.1088/2515-7655/ac49dc (compilation; attribution verified against the Manchester publication record, Correction Round 2) | The tables are rebuilt from traceable measured compilation rows and published fits; the earlier illustrative arrays and the Ghosh-only attribution are superseded. The PbTe 400–500 K interval is interpolated between anchors and the range above the top anchor is extrapolated — both declared in the manuscript. Bi₂Te₃ specimen spread is probed with coherent-specimen alternatives propagated to configuration B. |
| Cold-end response evidence | Literature search documented in the repository (`research_teg_coldend.md`) | Our search found no suitable published coolant-sweep curve or validated dW/dT_cooler for the GPU-3; the coupled cold-end response is a model result without independent experimental validation, and the manuscript says so. |
| Pumping scenario | [DOE sourcebook, 2006](https://www.energy.gov/sites/default/files/2014/05/f16/pump.pdf) | Source identity confirmed. The manuscript's circuit pressure drops and efficiencies are assumptions, not measurements or values verified from this source. |
| Earlier school project | Reference [1] in supplied manuscript | No independent audit of the original project report/data was possible. It motivates the question and supplies no validation data here. |
| Other background references | Bibliographic entries retained with their stated scope | Full numerical verification of every historical tabulation, including the 8,300 W ideal-core comparison, was not established. It is removed as an exact verification target. |

## Implications for review

The source audit corrects attribution and scope; it does not fill missing
physical evidence. Material-data traceability and the regenerator
velocity convention — open items in the pre-correction audit — are now
resolved as documented above. What remains open is physical, not
bibliographic: no independent experimental validation of the coupled
cold-end response exists in the accessible literature, the engine
benchmark is a single operating point whose heater-duty gap is
structural, and the screening identity and standard optimisation tools
must not be presented as a new independently validated physical law.
