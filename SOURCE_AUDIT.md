# Source and claim audit — 2026-12-04

This is a targeted verification of the manuscript's load-bearing claims,
not a claim that every page of every cited book has been inspected.

| Item | Evidence inspected | Decision |
|---|---|---|
| GPU-3 3,958 W / 35% comparison | [Urieli/Berchowitz case study, p. 35](https://people.ohio.edu/urieli/stirling/engines/Rhombic-GPU-3.pdf) | The source calls power **indicated**. The earlier brake label and mechanical-efficiency bracketing argument are withdrawn. |
| Engine motion | Same case study, rhombic-drive discussion | Actual motion is non-sinusoidal; this code uses a sinusoidal approximation. Numerical agreement is not proof of an exact GPU-3 reconstruction. |
| Tube and regenerator dimensions | Same case study, Table 2.5 | Broad geometry is supported. The adopted 24.06 cm² regenerator velocity-reference area is not reconciled to an identified source/convention. It is disclosed as an unresolved model input. |
| NASA high-power tests | [Thieme, NASA TM-82646](https://ntrs.nasa.gov/citations/19810023544) and its full report | The report gives different test conditions and multiple methods for indicated power. It does not establish the manuscript's former 0.69–0.84 conversion at the 977/288 K comparison point. That interval is now explicitly illustrative. |
| Design manual | [Martini, NASA CR-168088](https://ntrs.nasa.gov/citations/19830022057) | Report identity/year confirmed. It is general design context, not a newly extracted multi-condition validation dataset. |
| Closest exhaust hybrid | [Omam, publisher abstract](https://www.sciencedirect.com/science/article/abs/pii/S1359431120336899) | Title, author and DOI 10.1016/j.applthermaleng.2020.116210 confirmed. The arrangement uses thermoelectric modules on a redesigned Stirling heater; it is not identical to the present exhaust-bottoming layout. |
| Solar hybrid | [Mohammadnia/Ziapour, publisher abstract](https://www.sciencedirect.com/science/article/abs/pii/S1359431120332816) | Metadata/DOI 10.1016/j.applthermaleng.2020.115799 confirmed. Used as context, not evidence of the present placement ranking. |
| Cavity-temperature control | [Author-affiliated university record](https://pure.au.dk/portal/da/publications/utilizing-thermoelectric-generator-as-cavity-temperature-controll/) | Title, authors, DOI and scope checked. It concerns cavity/hot-side temperature management, not direct experimental validation of the present cold-end derivative. |
| PbTe/Bi₂Te₃ arrays | Exact arrays in teg.py versus broad references [10,11] | No specimen, page/table or original measured dataset has been identified for these exact numbers. They are explicitly illustrative; no traceable material-data claim is retained. |
| Pumping scenario | [DOE sourcebook, 2006](https://www.energy.gov/sites/default/files/2014/05/f16/pump.pdf) | Source identity confirmed. The manuscript's circuit pressure drops and efficiencies are assumptions, not measurements or values verified from this source. |
| Earlier school project | Reference [1] in supplied manuscript | No independent audit of the original project report/data was possible. It motivates the question and supplies no validation data here. |
| Other background references | Bibliographic entries retained with their stated scope | Full numerical verification of every historical tabulation, including the 8,300 W ideal-core comparison, was not established. It is removed as an exact verification target. |

## Implications for review

The source audit corrects attribution and scope; it does not fill missing
physical evidence. Exact material-data traceability, regenerator area/velocity
convention, and a same-basis multi-condition engine comparison remain important
scientific additions. The screening identity and standard optimisation tools
must not be presented as a new independently validated physical law.
