# Final scientific and reproducibility audit

December 9, 2026 · Version 1.1.0 · Audit and corrections to the preliminary research preprint

## Decision

**Ready for deposit as a preliminary, exploratory research preprint within the disclosed scope.** The reporting, presentation and licensing blockers identified in the pre-correction audit are resolved. The original experimental archives have not changed. No Zenodo record or DOI has been created; Zenodo's own draft/file checks remain part of depositing the prepared preprint.

This verdict concerns internal consistency and the bounded benchmark findings. Exact historical inference, independently authenticated model execution and external/human peer review remain unavailable and are not claimed.

## Results and statistical checks

| Check | Verified outcome |
| --- | --- |
| Original artifacts | All 13 original files match their original SHA-256 hashes, including the original paper, notebook, data and figures |
| Main predictions | 1,300 V5 + 10,800 V6 = 12,100 records; complete expected seed coverage and no duplicate observation keys |
| Calibration | All 80 additional V5 calibration answers checked; excluded from the main prediction count |
| Ground truth | Keys independently derived by following reporting links in each prompt; affected flags and changed-record counts agree |
| Prompt reconstruction | All 12,100 main prompts, keys and affected flags reproduce using the preserved generator |
| Accuracy | All 80 grouped accuracies and denominators match archived and release summaries |
| Tests | All nine paired exact McNemar/binomial tests and Holm adjustments match; SciPy independently confirms the exact p-values |
| Confidence intervals | All nine archived 95% percentile bootstrap intervals reproduce with 5,000 resamples and seed 63401 |
| Revised manuscript | All five tables render and match data-derived values, including all nine confidence intervals; PDF and Markdown numerical tokens agree |

The principal Qwen 7B result is unchanged: 99.0% clean working accuracy, 49.0% at full contamination, 55.5% with repetition and 97.5% with verified audit records. Audit recovers 48.5 of 50 lost percentage points (97% of the loss). The 50% affected/unaffected split remains 52/102 versus 91/98 correct.

The original bootstrap endpoints are preserved. An independent exact empirical-bootstrap-distribution calculation differs by 0.5 percentage points at two lower endpoints, consistent with finite Monte Carlo resampling. This is not an error requiring replacement of the original intervals. Confidence intervals are pointwise/unadjusted; only p-values receive the nine-test Holm correction.

See [complete accuracies](../results/audit-v1.1/accuracies.csv), [tests and intervals](../results/audit-v1.1/paired_tests_verified.csv), [calibration](../results/audit-v1.1/calibration.csv), [affected-question breakdown](../results/audit-v1.1/affected_accuracy.csv), and [machine-readable checks](../results/audit-v1.1/verification.json). Run `python scripts/verify_publication.py` with the audit requirements installed to reproduce the scientific and paper checks without modifying data.

## Corrections applied

- Defined the realized contamination mapping: nominal 25% changes 2/10 records (20%); nominal 75% changes 8/10 (80%). Both revised plot axes explicitly say nominal.
- Added all nine confidence intervals to the main paired-results table and specified level, pairing unit, resample count, RNG seed/order and multiple-comparison status.
- Fixed five Markdown tables; labeled full-contamination results and distinguished clean baselines from 50% conditions.
- Documented fixed graph/target structure, deterministic tie breaking (one V5 tie, 22 V6 ties, none for Qwen 7B), and limits of the sample-based qualification threshold.
- Expanded all four citations with verified author/venue/DOI details. [Original-source reference checks](REFERENCES.md) document the claim-to-source mapping.
- Added reproducible revised-figure and PDF build scripts, independent scientific verification and a tested audit/build environment.
- Clarified AI assistance, preliminary/non-peer-reviewed status and missing historical inference artifacts.
- Applied owner-approved CC BY 4.0 to research materials and MIT to code; added scoped license texts, preferred-preprint citation metadata and Zenodo deposit instructions.

## Methodological assessment

The evidence supports degradation under conflicting working records and recovery through the bundled verified-record intervention in this synthetic forced-choice task. It does not isolate authority wording, identify a nonlinear universal collapse threshold, establish a general model-size relationship, or demonstrate real agent-memory/multi-turn recovery. Those claims are explicitly excluded.

The same environments are reused across conditions; pairing by seed is appropriate. New seeds provide dataset replication rather than external replication or proof of equivalence. Prompt/depth choices followed pilot work, so nine-test Holm adjustment does not erase broader exploratory selection. SmolLM2 remains exploratory. These limits are now stated with the results and methods.

No original experimental values were corrected because no erroneous values were found. No fabricated or misattributed academic reference was found. The three archived 8/8 batch diagnostics remain summaries without per-case logits and cannot be independently verified offline.

## Reproducibility and publication presentation

The README includes clone, environment setup, offline verification, full CI/statistical checks, PDF/figure build and new-inference instructions. The revised PDF was rendered and inspected page by page; figures, tables, captions and references are legible, and numerical content matches the manuscript source. The original PDF and figures remain available separately.

Historical model/tokenizer revisions, complete original dependencies, hardware details and the V5 inference notebook remain missing. Audit/build pins are explicitly new and do not masquerade as historical inference pins. No fresh GPU inference is claimed. See [reproducibility notes](REPRODUCIBILITY.md).

## Privacy, licensing and metadata

Tracked text, nested experimental archives, notebook content/metadata, PDF text/metadata, image metadata and reachable commit metadata were reviewed for common credentials, personal email addresses, private home paths, private links and private-key material. No actionable leak was detected. Author attribution is intentional; dataset names are synthetic; the Git identity uses a noreply address. Scanning cannot guarantee detection of every possible secret encoding.

The revised CFF metadata validates against CFF 1.2.0. It separates repository citation from the preferred preliminary preprint, includes version/date/repository links and does not invent a DOI, ORCID, affiliation or peer-reviewed venue. The Zenodo metadata identifies the work as a preprint and documents the CC BY/MIT split. Third-party model terms remain separate, and no model weights are redistributed.

## Preservation and remaining deposit steps

`provenance/sha256.json` checks the original bytes at their current locations. The original manuscript and citation were moved to `provenance/v1.0/`, and `provenance/sha256.v1.0.json` preserves the prior path mapping. The original PDF, original figures, notebook, raw ZIP archives and original recomputed CSVs are unchanged.

The corrected research is ready for the deposit process described in [ZENODO.md](ZENODO.md). Upload the revised PDF as the current paper; retain old artifacts only as clearly identified provenance. Use the actual DOI if one is subsequently assigned, then update citation metadata and the paper consistently. No further experiment is required for the existing narrow exploratory claims; broader causal or generalization claims would require new experiments.
