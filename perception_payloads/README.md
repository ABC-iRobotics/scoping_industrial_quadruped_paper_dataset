# Visual perception payloads on industrial quadruped robots: data and code

Data and code of a PRISMA-ScR scoping review of the visual perception payloads
(optical sensors and onboard computers) used on industrial quadruped robots, and
of how fully studies report them. It extends the earlier SISY 2026 review whose
data are in the root of this repository.

- **Protocol and amendment log:** OSF, <https://osf.io/r8zs6/overview>, and
  `protocol/osf_protocol.md`, `protocol/osf_amendment_log.md` (deviations A1–A20).
- **Search strings as executed:** `protocol/round2_search_strategy.md`.

## Contents

| Folder | What it holds |
|---|---|
| `METHODS.md` | How the charting table was produced and how accurate the pipeline was measured to be: stages, models and parameters, validation design, and the agreement and accuracy tables. |
| `data/charting_v2.xlsx` | The frozen charting table: one row per included study (108), final codes, controlled-vocabulary classes, the nine reporting-checklist items, and provenance columns (`code_source`, `correction`, `sector_source`, `optical_sensors_source`, `onboard_computer_source`, `fails_current_criteria`). |
| `data/pipeline/` | Every human decision and model output that fed the table: signed codebooks, adjudication and re-adjudication logs, the blind validation coding (with the original codes before correction), full-text decisions, the title-scan recheck, the baseline eligibility audit, per-pass extraction records with their verbatim evidence quotations, and the files that amendments keep as retained (`rci_A_v1`, `*_B_qwen36`, `fte_A_v1`). |
| `results/` | Agreement and accuracy tables, PRISMA counts, recall checks and the generated numbers, as CSV and XLSX. |
| `code/` | The scripts that produced every reported number and figure (`scripts/00`–`58`) and the prompts with their sampling parameters. |

## The reporting checklist and the `rci` columns

The nine items were registered as the Reporting Completeness Index (RCI). Under
amendment A14 they are reported as a nine-item reporting checklist: one by one,
in two groups, and as the number of items each study reports. The items and
their coding did not change, so the column names keep the registered prefix:

- `rci1_platform_model` … `rci9_artifact`: the nine items (1 = reported).
  Items 1–4 and 9 describe the system (S1–S5 in the paper), items 5–8 the
  experiment (E1–E4 in the paper).
- `rci_total`: the number of items a study reports.
- `rci3_compute_model`: item 3 (S3) under the strict reading of amendment A17, which
  requires the exact computer model. It equals `rci3_strict`. `rci3_family`
  keeps the reading under which a product family without its variant also
  counts.
- `correction`: codes the reviewer corrected after the data had been seen
  (amendments A16 and A20), each with its reason.
- `optical_sensors_source`: where the sensor string comes from; `manual (P.Z.,
  date)` marks the two strings the reviewer corrected (amendments A16 and A18).
- `sensor_specificity`, `compute_specificity`: the pass A extraction output,
  kept for provenance and not used by the analysis. The specificity levels the
  paper reports (Figure 5) are derived from the final S2 and S3 codes and the
  classes in `50_results.py`. The two disagree in 9 rows for sensors and 20
  for computers among the 107 readable studies: the pass A field was filled
  separately from the items and precedes adjudication, the blind human coding,
  the corrections of A16 and the strict reading of A17.

## Reproducing the analysis

`code/scripts/42_build_final.py` rebuilds the charting table from the pass
records and the human decisions, including the corrections of A16 and A20 and the
strict reading of A17. `50_results.py`, `51_pipeline_accuracy.py`,
`52_tables.py` and `40_emit_numbers.py` regenerate every reported number from
it, `56_tikz_figures.py` draws the figures as TikZ, and `58_products.py`
lists the platform, sensor and computer products the studies name
(`results/products_by_study.csv`). The extraction stages
call a language-model endpoint without a random seed, so re-running them will
not reproduce the model outputs exactly; the outputs used are included.

## Not included

Full texts (copyright), database exports and abstracts (providers' terms of
use; the Abstract, Keywords and Reference columns are removed from every
table), and raw activity logs (personal data; only the derived minutes are
included).

## Licences

Code (`code/`): MIT, see [`../LICENSE`](../LICENSE). Data, results and protocol
(`data/`, `results/`, `protocol/`): CC BY 4.0, see [`../data/LICENSE`](../data/LICENSE).
