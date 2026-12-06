# ATE submission package — build report

Built from `manuscript_submission.md` at main `a4f54cc` (Correction Round 4
final) on branch `submission/ate-package`. No scientific content, number or
claim was changed; this was a formatting/build task only.

## Package contents

- `submission/manuscript_ate.docx` — full manuscript in Elsevier/ATE
  submission layout: separate title page (title; Mohamed Tamer Mohamed —
  Communications and Information Engineering Program, Zewail City of Science
  and Technology, Giza, Egypt, corresponding author,
  s-mohamed.tamer@zewailcity.edu.eg; Mohamed Awad Nabieh — Department of
  Electronics and Communications Engineering, Egypt-Japan University of
  Science and Technology (E-JUST), New Borg El Arab City, Alexandria,
  Egypt); abstract and keywords; numbered sections; 4 tables and the 3
  manuscript figures embedded with captions in place; references in Elsevier
  numbered style in citation order; CRediT statement verbatim; Declaration of
  competing interest (none); Funding (none); Data and code availability
  (public repository URL). Single column, Times New Roman 12, 1.5 spacing,
  continuous line numbering, page numbers.
- `submission/highlights.txt` — 5 Highlights (counts below).
- `submission/cover_letter.docx` and `submission/cover_letter.md`.

## Mechanical verification (docx vs manuscript_submission.md)

Method: text extracted from the .docx with python-docx and compared against
the Markdown source after markup normalisation.

- **Headline numbers:** all 44 checked headline values present in the .docx
  (benchmark 5,627 W / 32.9% / +42.2% vs 3,958 W / 35%; alternative model
  4,060 W / 23.7%; reference 5,025 W, A +5.49 kW conditioned, 292-module
  integer bank +4,709 W, BOP nets 9,834 / 4,614 W, B −402 W; optima
  12.62 / 12.29 / 7.34 / 7.21 kW; DE re-evaluation 12.61 / 11.98 kW;
  UQ medians −390 / −361 / −329 W with bounds 13.9 / 10.5 / 6.7%;
  absolute-ZT multipliers 15.8 / 11.0, achieved ZT 1.60 / 2.28, least
  negative extended-sweep gain −123 W; −20.8 W/K secant; heater duty
  17.12 vs 11.31 kW; η_conv = 0.9215; 48 tested protocol points). 0 missing.
- **Numeric tokens (whole text):** identical multisets except one token,
  the "2" of the stale branch name `fix/review-round-2` in the source's
  data-availability clause, which was intentionally dropped (see below).
- **Tables:** 4 tables in both; every cell compared — 0 mismatches.
- **References:** 18 numbered references in both, same order; entry texts
  identical. (The one flagged diff in the raw comparison is a parser
  artefact: the unnumbered "Additional sources" paragraph that follows
  reference [18] in the Markdown is a separate paragraph in the .docx,
  exactly as typeset there; its text is present and unchanged.)
- **CRediT statement:** byte-identical to the source (exact string match
  after whitespace normalisation of the extraction).
- **Word-level diff:** confined to the title-page destination line, the
  added "Funding" heading, and the dropped branch clause.

## Highlights (Elsevier limit: ≤ 85 characters including spaces)

| # | Characters | Highlight |
|---|---|---|
| 1 | 75 | Exhaust bottoming adds 5.49 kW conditioned TEG power at the reference point |
| 2 | 75 | Cold-end insertion is negative at every tested point, even at absolute ZT 5 |
| 3 | 71 | Air cooling cuts the bottoming net advantage from +113% (water) to +27% |
| 4 | 77 | 98.5% of the exhaust gain is heat the engine already discards, not conversion |
| 5 | 62 | Balance of plant, not the device, decides air-cooled bottoming |

All counts computed programmatically with Python `len()` on the exact
strings in `highlights.txt`.

## Formatting adaptations (no scientific change)

1. The source's single "Declaration of competing interest" section carried
   both the competing-interest and the funding sentences; in the .docx they
   appear under Elsevier's two standard headings ("Declaration of competing
   interest" / "Funding") with the same sentences.
2. Data availability: the source clause "(branch `fix/review-round-2`,
   merged to `main`)" is stale submission metadata and was dropped; the
   statement and the public repository URL are preserved verbatim otherwise.
3. Markdown source links in the bibliography (`[Source](URL)`) are rendered
   as "Source (URL)"; no entry, wording or numbering changed.
4. The source contains no LaTeX mathematics (all symbols are Unicode), so
   no equation conversion was required; symbols are reproduced as text.
5. Figures are embedded at 6.2 in width with their captions; the three
   embedded figures are exactly those referenced by the manuscript
   (step2_ladder.png, step4_v2.png, step5_v3.png).

## Styling pass (author's standing document standard)

Applied on branch `submission/ate-styling` by `submission/restyle_ate.py`
(kept in the package so the pass is reproducible) and verified by
`submission/verify_styling.py`. Formatting only — no wording, number or
scientific content changed.

- **One font everywhere — Times New Roman:** set at run level for every
  run (body, headings, title page, all table cells, captions, the footer
  page-number field, the reference list), in `docDefaults`, in all 165
  styles of each file, and in the theme major/minor Latin fonts;
  `fontTable.xml` pruned to the single TNR entry. This eliminated the 4
  Consolas runs (code filenames) and the coloured built-in template
  styles (blue `Caption`, `Title`, Heading 4–9 and Char styles, the
  Courier `macro` styles) that the original build had inherited.
- **All text black (000000)** — headings and table text included. The
  only exception: the 10 DOI URLs in the reference list, which were
  plain text in the original build, are now real clickable hyperlinks
  coloured 0563C1 and underlined, exactly the DOI strings as printed
  (visible text unchanged). All other URLs (GitHub repository, NASA
  NTRS, Ohio University) remain black plain text.
- **Unified margins:** 2.54 cm on all four sides in every section of
  both documents (verified identical); line spacing 1.5 via the Normal
  style in both files (the cover letter was unified from 1.15 to 1.5);
  page numbers present (manuscript footer PAGE field intact);
  continuous line numbering in the manuscript untouched.
- **Polish:** the manuscript title-page block (destination line, title,
  authors, affiliations, corresponding-author line) is fully centred;
  heading hierarchy set to H1 14 / H2 13 / H3 12 pt, bold, black, TNR
  (Title style 18 pt); all 4 tables keep "Table Grid" with bold header
  rows that now repeat across pages (`tblHeader`).

**Verification (`verify_styling.py`, all checks passed):**

- Font/colour audit — manuscript: 728 runs audited, 718 black TNR +
  10 DOI-blue TNR, 0 nonconforming; cover letter: 24/24 runs black TNR;
  165/165 styles in each file conform (Hyperlink style blue by design);
  theme Latin fonts = Times New Roman in both files.
- Content re-verification against the pre-styling documents — paragraph
  texts identical (303 paragraphs, tables included), numeric-token
  multisets identical (1,146 tokens), reference list identical
  (18 entries, same order), CRediT paragraph identical, all 44 headline
  numbers present; cover-letter text identical (17 paragraphs).
- Margins — every section of both documents at 2.54 cm on all sides.
- Visual check — LibreOffice renders: manuscript 25 pages, cover
  letter 2 pages; title page centred; DOI links render blue/underlined,
  all other text black.
- The `submission/` package files are outside the audit-manifest
  coverage (only `manuscript_submission.md` is covered, unchanged), so
  no manifest regeneration was required.

## Repository cleanup (author instruction: no redundant versions)

Removed in one cleanup commit (no history rewriting):

- `manuscript.md` — byte-identical duplicate of `manuscript_submission.md`
  (SHA-256 match verified before removal). `manuscript_submission.md` is
  now the single canonical manuscript. `sync_manuscript_results.py` was
  updated accordingly (docstring + it now checks the canonical file only).
- `step1_pv.png` — a figure not embedded in or referenced by the
  manuscript, the README or the reproduction instructions (an output of
  the historical `schmidt.py` Schmidt-model script).
- `round2_ai.log`, `round2_bop.log`, `round2_dataset.log`, `round2_de.log`,
  `round2_hypothesis.log`, `round2_numerical.log`, `round2_reference.log`,
  `round2_sobol.log`, `round2_treatments.log`, `round2_uq.log`,
  `round2_uqscen.log`, `round2_validation.log` — Correction-Round-2
  regeneration run logs; unreferenced anywhere and outside the manifest
  coverage (which covers `*_log.txt` evidence logs only).
- `__pycache__/` — untracked local bytecode cache (removed from the
  working tree; it was never tracked).

Deliberately kept, and why:

- All source code, including the historical numbered scripts
  (`gen_data.py`, `gen_data2.py`, `ai_layer.py`, `ai_layer2.py`,
  `fig_v2.py`, `fig_step4.py`, `fig5_v3.py`, `uq_conv*.py`,
  `uq_crossover.py`): the README documents them as retained provenance,
  and several reference the historical datasets below.
- `dataset.csv`, `dataset2.csv`, `pareto.csv`: historical datasets
  referenced by the historical scripts above and listed in the README.
- All result JSONs, `uq_scenarios.json` (output of `uq_scenarios.py` in
  the documented regeneration path), the `*_log.txt` evidence logs, and
  the full audit/evidence/manifest chain (`AUDIT.md`, `FULL_REVIEW.md`,
  `REPRODUCTION.md`, `RESULTS.md`, `README_EVIDENCE.md`,
  `audit_manifest.json`, `verify_manifest.py`, `finalize_review.py`).
- `UPGRADE_LOG.md`, `README.md`, `SOURCE_AUDIT.md`, `MODEL_INPUTS.md`,
  `NOTES.md` (an explicitly historical log; its mentions of
  `manuscript.md` are historical record, left as-is).

## Post-cleanup checks

Full suite re-run on the post-cleanup state (all exit 0):

- `tests_physics.py`: **16/16 groups — ALL TESTS PASSED**
- `teg_checks.py`: pass (device/BVP checks, all converged)
- `audit.py`: **AUDIT DONE**
- `reproduce_check.py`: **32/32 checks pass**
- `evidence_check.py`: **4/4 groups passed**
- `sync_manuscript_results.py`: **180 checks, 0 failures** (the verifier
  previously reported 360 = 180 × the two manuscript copies; it now checks
  the single canonical manuscript)
- `audit_manifest.json` regenerated **last** by `finalize_review.py` after
  the cleanup: **92 files** (93 − the removed `manuscript.md`;
  `step1_pv.png` and the `round2_*.log` files were never in coverage), and
  `verify_manifest.py` confirms **zero hash mismatches**. The documented
  clean-checkout path is unaffected: no referenced file was moved or
  renamed — the only referenced-file change is the sync verifier's target
  list, updated in the same cleanup.
