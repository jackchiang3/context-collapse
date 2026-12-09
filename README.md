# Context Collapse

A preliminary empirical study of factual retrieval under conflicting contextual information and recovery through verified records. Research by **Jack Chiang**, December 2026. The accompanying manuscript is not peer reviewed.

Across 12,100 archived predictions, this synthetic forced-choice benchmark evaluates Qwen 2.5 3B, Qwen 2.5 7B, and SmolLM2 1.7B. In V6, Qwen 7B accuracy falls from 99.0% to 49.0% under full working-record contamination and reaches 97.5% with an appended verified audit. These findings do not establish a universal collapse threshold or isolate the causal effect of authority labeling.

## Repository guide

| Path | Contents |
| --- | --- |
| [manuscript/](manuscript/) and [manuscript.md](manuscript.md) | Original PDF and Markdown manuscript, unchanged |
| [data/](data/) | Original V5 and V6 ZIP archives, unchanged; prompts, answers, logits, summaries and run metadata |
| [notebooks/](notebooks/) | Original cleaned V6 inference notebook |
| [figures/](figures/) | Original degradation and recovery figures |
| [results/](results/) | Original offline recomputation tables |
| [scripts/](scripts/) | Preserved audit and non-destructive verification entry point |
| [provenance/](provenance/) | Original package README and SHA-256 preservation manifest |
| [docs/RELEASE_REVIEW.md](docs/RELEASE_REVIEW.md) | Privacy review, validation results and release decisions |

## Verify the recorded results

Python 3.9+; no third-party packages, GPU, model downloads, or network access required:

```sh
python3 scripts/verify.py
```

Verification checks original-file SHA-256 hashes and ZIP CRCs, validates 1,300 V5 and 10,800 V6 records, runs the original audit in a temporary directory, and compares all three recomputed CSVs cell-for-cell with the preserved copies. The audit checks correctness labels, four-logit argmax agreement, unique seeds within groups, paired accuracy differences, exact McNemar tests and Holm adjustment across nine contrasts. Notebook code syntax and absence of runtime outputs are also checked.

The original audit is retained for provenance; use the wrapper above because it supplies the original directory layout without overwriting preserved results. This verifies recorded calculations, not fresh inference or the provenance of stored logits.

## Rerun inference

See [reproducibility notes](docs/REPRODUCIBILITY.md). The notebook targets Google Colab with a CUDA GPU and writes to `/content/context-collapse-v6`. It requires PyTorch, Transformers, Accelerate, NumPy, SciPy, pandas, matplotlib and tqdm, plus Colab for its download cell. Use a fresh runtime and keep new output separate from the archived datasets.

Historical model revisions, tokenizer revisions, a complete environment lockfile, and the V5 notebook are unavailable. No guessed version pins are supplied. A fresh numerical replication is **not guaranteed**, and inference was not rerun during release preparation.

## Interpretation and limitations

- Contamination measures the fraction of working records selected for modification, not all prompt tokens.
- Environments are reused across conditions; prediction counts are not independent sample sizes.
- Audit and repetition conditions differ in factual content as well as labeling and placement.
- SmolLM2 falls below the 80% baseline qualification threshold and remains exploratory.
- Findings concern short synthetic single-step retrieval, not general agent memory or long conversations.

## Citation and disclosure

See [CITATION.cff](CITATION.cff) and the [paper](manuscript/Context_Collapse_Paper.pdf): *Context Contamination and Authoritative Recovery in Large Language Models*, Jack Chiang (2026), preliminary manuscript. No DOI is assigned. AI assistance was used in experimental code development, analysis and manuscript drafting, as disclosed in the original manuscript.

## License

The source package contains no license. No new reuse permissions are granted by this preparation. A rights holder should select a license for code and research materials before describing this repository as open source. Third-party models retain their own terms.
