# Amendment log: A Scoping Review of Visual Perception Payloads on Industrial Quadruped Robots (OSF registration r8zs6)

Deviations from the registered protocol, each with its date and reason.
The source copy is section 17 of `osf_protocol.md` in the project repository.

### A1 - 4 September 2026: RCI item 9 tightened

**Change.** Item 9 now requires the artefact to be one the *authors of that
paper* released, and explicitly excludes publisher supplementary-material
boilerplate.

**Why.** Pass A over the 88-study baseline returned 19 of 87 positives for item
9, against 3 of 88 in the round-1 charting - a variable the prior review
verified by hand. Reading the 19 evidence quotes showed the item was collecting
three different things: genuine author releases, standard publisher sentences
("This article has supplementary downloadable material available at <doi>",
usually attached to a video), and third-party tools the authors merely used
("ROS 2 Wrapper for Spot. Available online: ...", "we forked the public Y
repository"). Roughly half the positives were of the latter two kinds.

**Why this could not be left to adjudication.** The design routes disagreement
between the two passes to a human. This error is not a disagreement: both
models read publisher boilerplate the same way and both are wrong, so it is
invisible to the inter-pass check and would survive into the reported number.
Correlated error is exactly the failure mode the two-pass design cannot catch,
which is why the instrument, not the adjudication, had to change.

**Consequence.** Item 9 is re-extracted for the whole corpus under the amended
wording. The pre-amendment coding is retained as `rci_A_v1` / `rci_B_v1` rather
than discarded, so the effect of the amendment is auditable.

**What was not changed.** The other eight items, the specificity scale, and the
capability instrument are untouched.

### A2 - 4 September 2026: unreadable PDFs are no longer coded

**Change.** Before extraction, a document's text layer is checked as characters
per page. Below 1,000 the record is marked `text extraction failed`, no model
call is made, and it is routed to manual retrieval instead of being coded.

**Why.** One baseline PDF (`paper043`) is a 6-page scanned document yielding
2,160 characters - 360 per page, against a corpus median of 4,795 and a lowest
genuine document of 1,981. The previous guard tripped only below 100 characters,
so this document passed and was coded: every item returned "not reported", and
those negatives entered the prevalence counts as if they were findings. It is
the same failure the chunked reading was introduced to prevent, arriving through
a different door - an unread document and an uninformative one are
indistinguishable in the output unless something checks.

**Scope.** One study in the 88-record baseline. The guard matters more for
round 2, where 76 full texts are being retrieved and scanned copies are likelier.

**Consequence.** `paper043` is excluded from the coded set and flagged for
retrieval of a text-layer copy; if none exists it is reported as a study whose
full text could not be assessed, which is a PRISMA-ScR category, not a zero.

### A3 - 26 September 2026: pass-B model replaced

**Change.** The second extraction pass now uses `Qwen3.8-Flash-Next` instead of
`qwen3.6:35b-a3b`, and it is re-run over the **whole corpus** - the 88-study
baseline as well as round 2 - for the RCI instrument, the capability instrument
and full-text eligibility.

**Why.** On 26 September 2026 the institutional endpoint stopped serving
`qwen3.6:35b-a3b` (HTTP 400, `Model not found`). Round 2 could not be coded
with the registered pass-B model. Of the models still served, `Qwen3.8-Flash-Next`
answered a trivial call in 3.5 s; it is a Qwen model, so it keeps pass B in a
different model family from pass A (`gpt-oss:120b`), which is the property the
two-pass design depends on.

**Why the whole corpus, not only round 2.** Using the new model for round 2 only
would leave the corpus with two pass-B models, and inter-pass agreement would mix
two different rater pairs. Re-running the baseline costs machine time only; no
adjudication had yet been done, so no human work is lost.

**Consequence.** The `qwen3.6:35b-a3b` outputs are retained as `rci_B_qwen36` and
`cap_B_qwen36` and are not used for any reported agreement figure. The
same-model test-retest figures are unaffected: they came from pass A.

### A4 - 26 September 2026: how the Context criterion is applied at full text

**Change.** The full-text eligibility prompt now states how the registered
Context criterion is applied: a laboratory validation of an industrial task on
physical quadruped hardware qualifies; "laboratory-only experiments not
emulating industrial conditions" excludes only work with no industrial task or
use case at all; simulation-only work without hardware validation stays
excluded. The criterion text itself is unchanged.

**Why.** The first advisory LLM pass over the round-2 full texts read the
criterion literally and recommended excluding 32 of 38 documents, most for lack
of a field deployment - far stricter than the human reading in round 1, which
included 7 of 88 studies without real-world validation and records real-world
versus laboratory validation as a separate charting variable. Applying the
literal reading to round 2 only would have made the two rounds inconsistent.
P.Z. decided the round-1 reading applies.

**Consequence.** The first pass is retained as `fte_A_v1` and the eligibility
passes are re-run with the clarified prompt. The model output remains advisory:
P.Z. makes every final inclusion decision, recorded with its reason.

### A5 - 8 October 2026: validation subsample set at 24 studies

**Change.** The blind human validation subsample is 24 studies instead of the
registered "approximately 30": 18 from the round-1 baseline and 6 from round 2.
The baseline stratum was drawn as 24 studies on 26 September 2026 (seed
`20260926-baseline`, recorded in `validation_sample.md`); it is truncated to the
first 18 of that drawn list in record-id order. The six dropped are `paper066`,
`paper069`, `paper075`, `paper080`, `paper081` and `paper083`. The round-2
stratum of 6 is drawn as planned once the round-2 eligibility decisions are made.

**Why.** Coding time: about 40 minutes per study for a single human coder, with
a submission deadline. The loss in precision is small: at about 90% agreement the
95% Wilson interval is roughly 74-98% at n = 24 against 74-97% at n = 30.

**When.** Decided on 8 October 2026, after 11 baseline studies had been coded and
**before any human-LLM agreement figure had been computed or looked at**. The
truncation rule (first 18 in record-id order) is fixed in advance and does not
depend on any coded value, so it cannot select for agreement.

**Consequence.** The six dropped studies are not coded and are not part of the
reference standard. Reported validation figures carry n = 24 (or fewer per item
where an item is not codable) and are labelled accordingly.

### A6 - 20 October 2026: validation subsample is 23 studies

**Change.** The round-2 stratum of the validation subsample has 5 studies, not
6, so the subsample is 23 (18 baseline + 5 round 2) instead of the 24 in A5.

**Why.** The round-2 stratum was drawn on 19 October 2026 (seed
`20260926-round2`) from the 19 round-2 records then marked include. One drawn
record, `r2-0581`, was excluded at full text on 20 October (low-level control
only) before it was coded. A study outside the corpus cannot be part of its
reference standard. It was not replaced: by then round-2 extraction output
existed, so a replacement draw would no longer have been blind to model output.

**Consequence.** Validation figures carry n = 23 (or fewer per item where an
item is not codable).

### A7 - 20 October 2026: five human reference codes for RCI item 4 corrected

**Change.** In the blind human coding, five studies were coded positive on RCI
item 4 (middleware named *with version*) on the strength of an unversioned
"ROS". The registered rule requires a version, so these five reference codes
were corrected to negative.

**Why.** The error was in applying the rule, not in the rule: the coder
recorded that ROS was mentioned, which the item does not ask. It was found
when the human and model codes were compared, i.e. after unblinding, which is
why it is logged rather than silently fixed.

**Consequence.** The blind codes are kept unaltered as
`rci4_middleware_version__blind`, and agreement is reported against both: pass A
agrees with the corrected reference on 23 of 23 studies and with the blind
codes on 18 of 23. No other item was changed after unblinding.

### A8 - 21 October 2026: human title scan of the model's title/abstract exclusions

**Change.** Section 8 states that screening is LLM-assisted and that the human
makes every final inclusion decision. At title and abstract level, records the
model passes excluded would otherwise never reach a human. P.Z. therefore read
the title of every one of the 1,473 round-2 records the model passes excluded,
with the abstract available, and marked those that might meet the criteria.

**Result.** 27 records were marked. On re-reading at abstract level, 9 were sent
to full text and 18 stayed excluded. Of the 9, 3 were included, 5 excluded and
1 could not be retrieved.

**Why.** The earlier review checked this stage the same way (a title scan of the
excluded records for false negatives). Without it, round-2 title/abstract
exclusions would rest on the model alone.

**Consequence.** The included corpus is 108 studies (88 baseline + 20 round 2).
The three added studies are extracted with the same instruments, models and
procedure as the rest.

### A9 - 19-21 October 2026: technical changes to the extraction runs

These change how documents are read and how requests are sent, not what is
coded. They are logged because they alter the run parameters on record.

- **Text decoding.** Two baseline PDFs (`paper011`, `paper028`) carry a text
  layer whose characters are shifted by a constant 29 code points, which
  passes the A2 characters-per-page check but is unreadable. A page is now
  decoded when the shift raises its share of English words to at least 0.12
  and to more than 1.5 times the undecoded share. Both studies were
  re-extracted in both passes.
- **Request limits for pass B.** `Qwen3.8-Flash-Next` spends part of its token
  budget on reasoning and takes about three minutes per chunk. With the
  prompt's own `max_tokens` and the client's 120 s timeout it returned empty
  replies. Pass B was re-run with `max_tokens` = 16,000 and a 900 s timeout;
  incomplete pass-A records were retried once with `max_tokens` = 8,000. The
  overrides are printed into every run log.

### A10 - 23 October 2026: two coding-rule clarifications made after data were seen

**Change.** (1) For RCI items 2 and 3, a product family named without its
variant ("NVIDIA Jetson", "Jetson Orin", "Raspberry Pi", "Intel NUC", "Intel i5
CPU") counts as model level. (2) For the capability item obstacle avoidance,
stairs and slopes are terrain features, not obstacles: climbing them does not
by itself code the item.

**Why.** Both questions arose during coding and adjudication; the registered
wording does not settle them. Rule (1) followed P.Z.'s practice in the blind
validation coding, rule (2) her adjudication of conflicting cases.

**Consequence.** Because both were fixed after codes had been seen, each is
reported with a sensitivity check. For item 3, a strict version (`rci3_strict`)
requires at least one onboard compute string naming a specific model; it is
reported beside the main figure (31 against 44 studies on the current data).
Every adjudicated obstacle-avoidance case that rested on stairs alone was
re-decided under rule (2).

### A11 - 23 October 2026: adjudication re-checked with context; human codes used for the validation subsample

**Change.** (1) Every inter-pass disagreement that was first adjudicated "yes"
from the quotes alone was re-adjudicated with the quote shown in its paragraph
and with counter-evidence passages from the rest of the paper (simulation,
laboratory, teleoperation and similar cues). The re-adjudicated code replaces
the first. (2) For the 23 studies of the blind validation subsample, the blind
human codes are the final codes of the charting table.

**Why.** On the validation subsample the first, quote-only adjudication matched
P.Z.'s own blind full-text codes in 19 of 34 cases, and 14 of the 15 mismatches
were "yes" where the full-text reading said "no". A quote shows the evidence for
a positive code but not the context that undoes it, so quote-only adjudication
leans towards "yes". Across all items the final codes on the subsample had 183
positives against 155 in the blind human coding.

**Consequence.** The accuracy figures reported for the pipeline are computed
from the pass and adjudication codes before either replacement, so the
replacement does not flatter them. The first adjudication is kept unaltered
in the adjudication log, beside the re-adjudicated code.

### A12 - 28 October 2026: eligibility audit of the 88 baseline studies, reported as a sensitivity analysis

**Change.** The 88 round-1 studies were re-checked against the eligibility
criteria as they were applied in round 2. `gpt-oss:120b` read each full text
with the round-2 full-text eligibility prompt (advisory only); P.Z. reviewed
every study it did not recommend for inclusion (18 exclude, 7 unclear) and
decided whether the study would be included today. 16 would not: simulation
only (paper017, paper022, paper084), low-level or locomotion control without
an industrial task (paper006, paper024), and no concrete industrial task or
setting (paper014, paper018, paper020, paper026, paper030, paper032, paper033,
paper067, paper071, paper075, paper076). Building condition assessment
(defect and thermal inspection of buildings) was judged an AEC/construction
task and passes; a generic method tested only in an office does not.

**Why.** Section 4 keeps the baseline inclusion decisions, but round 2 applied
the same criteria more strictly and excluded studies of the kinds listed above
(for example r2-0581, low-level control). Leaving the difference unexamined
would mix two readings of one criterion in one corpus.

**Consequence.** The 16 studies stay in the corpus, as Section 4 requires,
and are flagged (`fails_current_criteria`). Every main result is also reported
for the 92 studies without them, so a reader can see whether any finding
depends on the earlier, looser reading.
### A13 - 28 October 2026: one more human reference code corrected; sources of the sensor and compute strings

**Change.** (1) In the blind validation coding, RCI item 2 for `r2-0677` was
coded positive on the strength of a radiation detector (RadEye SPRD-ER). The
item asks for an *optical* sensor named at model level, so the reference code
was corrected to negative; the blind code is kept as
`rci2_sensors_model__blind`, as for item 4 under A7. (2) The sensor and
compute strings that feed the controlled vocabulary now come from the blind
human coding for the validation studies (consistent with A11), from pass A
otherwise, and from pass B where pass A listed none (2 studies for sensors,
5 for compute). Each study records which source it used. The few strings this
added to the codebooks were classified by the signed rules and are marked as
added.

**Why.** (1) Same reason as A7: a rule-application error found after
unblinding. (2) Pass A missed the sensor list of two studies that pass B and
the human coder both read, which left them counted as reporting no optical
modality while their RCI item 2 said a model was named.

**Consequence.** The human reference now has 154 positives on the
validation subsample (155 before); the pipeline figures in A11 change by one
accordingly.

### A14 - 19 November 2026: the index is presented as a reporting checklist

**Change.** The nine items registered as the Reporting Completeness Index are
presented as a nine-item reporting checklist. The number of items each study
reports (the registered index) is still reported, with its median and
distribution, but it is no longer called an index, and the items are also
reported one by one and in two groups: items that describe the system
(platform, sensors, onboard computer, middleware version, own code or data;
items 1-4 and 9) and items that describe the experiment (algorithms,
parameters, test environment, success metric; items 5-8). The items, their
wording and their coding are unchanged.

**Why.** The items do not carry equal weight for an attempt at
reimplementation: a missing sensor model and a missing success metric do not
limit it in the same way, and the sum alone hides which information is
absent. Two conjunctions are added as summary figures: how many studies name
the platform, the sensors and the onboard computer as products, and how many
report all four experiment items.

**When.** After the data had been seen, following the supervisor's review of
the manuscript. It changes how results are presented, not any code.

**Consequence.** Figure 6 shows the distribution of the number of reported
items, the per-item shares in the two groups, and the per-item shares by
sector. Table S2 lists the items each study reports.

### A15 - 19 November 2026: title wording

**Change.** The title ends in "... and Completeness of Reporting" instead of
the registered "... and Reporting Completeness".

**Why.** The registered wording can be read as "reporting the completeness"
rather than "the completeness of the reporting". The scope, the research
questions and the instrument are unchanged.

### A16 - 20 November 2026: three codes corrected after the data had been seen

**Change.** While checking why LiDAR appears beside instrument reading, the
reviewer found three errors and corrected them:
(1) `paper046`: instrument reading set to no; the study reads a radiation
detector, not an optical instrument.
(2) `paper001`: instrument reading set to no; a remote operator watches the
gauges on video, and the system itself reads nothing.
(3) `paper048`: the sensor string ("UTM-30LX LIDAR, Solid-State Lidar") was
removed and checklist item 2 set to no; both LiDARs appear only in the
references and in future work, and the camera the study uses is not named.

**Why.** Each code contradicts the written rules. The corrections are
recorded in the `correction` and `optical_sensors_source` columns of
`charting_v2.xlsx`, and the previous table is archived.

**Scope.** These are the only corrections. No systematic recheck of other
codes was made, so errors of the same kind may remain elsewhere; the
validation subsample remains the estimate of their rate.

### A17 - 20 November 2026: the strict reading becomes final for item 3

**Change.** Checklist item 3 (onboard computer named as a product) now
requires the exact model. A product family named without its variant
("NVIDIA Jetson", "Intel NUC", "Raspberry Pi") counts only as the class. This
reverses rule (1) of A10 for item 3; for item 2 (sensors) A10 stands. The
family reading is kept in `charting_v2.xlsx` as `rci3_family`, and its count
is reported beside the final figure.

**Why.** Members of one computer family differ by an order of magnitude in
computing power, so a family name does not let an engineer rebuild the
payload, which is what the item is meant to capture. Reporting two readings
side by side left the reader to choose; one final reading is clearer.

**Consequence.** Item 3, the compute specificity in Figure 5, the number of
items per study and every figure derived from them use the strict reading.


### A18 - 15 December 2026: descriptive analyses beyond the synthesis plan, and two charting corrections

**Change.** The results include descriptive analyses that section 13 does not
list: onboard computer classes by optical modality and by capability, the
products named under items 1-3 and the sensor products by optical modality, the
share of studies with a semantic capability by sector, the reporting of items
2-4 by publication period (before 2024 and from 2024 onward) and of item 3 by
platform manufacturer, and the validation errors of each variable beside the
main tables. The comparison of the checklist with the holistic reproducibility
judgment moves from the main text to the supplementary materials.

Listing the sensor products by modality also exposed two charting errors, which
were corrected. In one study (`paper072`) the Velodyne VLP-16 on which the
adjudicated item 2 rests was missing from the sensor string, so the study did
not count as using a LiDAR. One codebook row (`intel t265 camera`) classed the
Intel RealSense T265 tracking camera as a monocular camera, against the stereo
rule and the other T265 rows.

**Why.** The computer cross-tabulations answer RQ3 more fully than
frequencies alone. The other analyses were requested in the co-author review
of the manuscript. The corrections make the modality coding agree with the
adjudicated item 2 and with the written codebook rule.

**When.** After the data had been seen. The analyses use only charted
variables. P.Z. decided both corrections on 15 December 2026.

**Consequence.** The analyses are descriptive and exploratory, and the
manuscript labels them as such. No registered analysis is dropped. With the
corrections, LiDAR is reported in 60 studies instead of 59, stereo cameras in
10 instead of 9 and monocular cameras in 46 instead of 47, and the figures
derived from these counts change accordingly. The charting table before the
corrections is the one in release `v2.1-perception`.

### A19 - 16 December 2026: backend build not recorded at run time; endpoint description corrected

**Change.** Section 8 states that the backend build and the server-side
sampling defaults are recorded at run time. They were not: the run scripts did
not record the system fingerprint returned with each response, and the
server-side defaults are not known. The fingerprints were first checked on
26 October 2026, after all extraction runs (`b9371-f12cc6d0f` for
`gpt-oss:120b`, `b11332-869034b4b` for `Qwen3.8-Flash-Next`). By 15 December
2026 the fingerprint of `Qwen3.8-Flash-Next` had changed to `b1-5d4c8eeb2`, so
the fingerprints checked after the runs need not be those of the builds that
produced the codes.

Section 8 also describes the endpoint as an Open WebUI/Ollama endpoint. When
the model metadata were queried on 15 December 2026, the endpoint reached both
models through an OpenAI-compatible connection and listed no Ollama model.
Which software serves the models behind that connection is not reported.

**Why.** The run scripts were adapted from the earlier review's pipeline,
which did not record the fingerprint either, and the endpoint description was
taken from that pipeline's documentation without being checked.

**When.** The fingerprints were first checked on 26 October 2026 and the model
metadata on 15 December 2026, both after all runs. Logged on 16 December 2026.

**Consequence.** No code and no reported figure changes. The run parameters on
record are the sampling parameters in the front matter of each prompt and the
overrides printed in the run logs (A9). The manuscript states that the build
was not recorded and that the endpoint reports neither the quantization of the
models nor the parameter count of `Qwen3.8-Flash-Next`.

### A20 - 17 December 2026: one evaluation setting corrected from simulated to real

**Change.** One study (`paper003`) was charted as evaluated in simulation
only. Its five experiments ran a physical Deep Robotics X30 Pro quadruped, an
Amovlab SU17 UAV and a charging station on a staged 200 m² construction site
section, which the paper calls a simulated construction environment. The
extraction prompt defines `real` as physical hardware in a physical setting and
`simulated` as a simulator or otherwise digital environment, so the setting
was recoded as real.

**Why.** Both passes and the blind reference coding read the word "simulated"
literally. The corrected code follows the written definition. The other four
studies charted as simulation-only were checked by a search of their full
texts; each evaluates in a simulator only (PyBullet, Gazebo or Unity).

**When.** After the data had been seen. P.Z. decided the correction on
17 December 2026 after rereading the full text. The blind reference coding in
the validation file is left as coded, and the studies charted as real, both or
unclear were not rechecked.

**Consequence.** A real evaluation setting is reported for 60 studies instead
of 59 and a simulation-only setting for 4 instead of 5; all four come from the
earlier review and fail the current eligibility criteria. No other reported
figure changes. The correction is listed in the column `correction` of the
charting table; the table before it is the one in release `v2.4-perception`.
