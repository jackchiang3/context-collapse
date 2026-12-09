# Context Collapse

Preliminary empirical study of conflicting contextual information and recovery in language models. Jack Chiang, December 2026.

## Contents
- `Context_Collapse_Paper.pdf`: formatted manuscript (not peer reviewed).
- `manuscript.md`: editable source text.
- `data/`: original V5 and V6 result archives (including prompts, answer keys, logits, accuracy summaries and V6 statistical tests).
- `notebooks/Context_Collapse_V6.ipynb`: V6 notebook recovered from Google Drive; runtime outputs and transient Colab metadata removed.
- `audit.py`: independent offline recomputation of correctness consistency, argmax, grouped accuracy and exact paired McNemar tests with Holm adjustment. No model calls required.
- `*_recomputed.csv`: generated audit outputs.
- `figures/`: charts generated from recomputed accuracy.

## Verify recorded results
From the extracted folder, run `python audit.py` (Python 3 standard library only). It validates 1,300 V5 and 10,800 V6 rows and overwrites the recomputed CSVs. This validates the archived records and statistics, not whether recorded logits match a fresh inference run.

## Rerun inference
Open the V6 notebook in Colab with a suitable GPU, preferably enough memory for a 7B model in the notebook's selected precision. Run in a fresh environment. Exact historical model revisions and complete package versions are unavailable; numerical replication is not guaranteed. The original V5 inference notebook is not included. Preserve the original archives when rerunning.

## Interpretation
This benchmark measures constrained single-step factual retrieval. Contamination percentages refer to working records, not all prompt tokens. Audit and repetition conditions vary factual content as well as labeling; the study does not identify the causal effect of labeling alone. SmolLM2 did not qualify at the 80% baseline threshold. No sudden collapse threshold or universal model-size relationship was established.

## Before public release
Review author attribution and AI-assistance disclosure, license and repository contents; preserve model revisions and dependency versions if recoverable. Upload to a GitHub repository, then archive the reviewed release on Zenodo if desired. No repository, publication, or DOI has been created by this package.
