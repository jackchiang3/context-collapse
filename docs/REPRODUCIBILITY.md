# Reproducibility notes

## Preserved evidence

All 13 files from the supplied release archive are preserved byte-for-byte, with renamed locations recorded in `provenance/sha256.json`. The Markdown manuscript remains at the repository root so its original relative figure links resolve on GitHub. The source ZIP itself and local working files are excluded from the repository.

V5 includes results, qualification, calibration, summary, and an empty failures log. V6 includes configuration, qualification, results, paired tests, diagnostics, summary, and its original accuracy image. These nested files remain inside the original archives. The empty V5 failures log is retained as part of the evidence.

## Offline validation

Run `python3 scripts/verify.py` from any directory using its full path if needed. The wrapper copies archives and the unchanged audit into a temporary directory, invokes Python with environment overrides disabled, and checks CSV cell equality. It leaves repository files untouched. Hashes demonstrate preservation relative to the supplied package, not independent authenticity.

## Inference environment

Use a fresh Google Colab CUDA GPU runtime with sufficient memory for a 7B model at float16. Install missing packages: torch, transformers, accelerate, numpy, scipy, pandas, matplotlib, tqdm. The notebook uses `device_map='auto'`, Hugging Face downloads, and a final `google.colab.files.download` call. For a non-Colab port, change output paths and replace the download cell in a separately saved copy.

No tested dependency lock is available. The V6 archive reports PyTorch `2.14.1+cu130`; this is archived metadata, not a verified installation recommendation. Exact model/tokenizer revisions, CUDA environment, GPU details and complete package versions were not captured. Preserve these details and new outputs for future runs.

## Known limitations

- The V5 inference notebook is missing. Full historical inference cannot be reconstructed from this release alone.
- The V6 notebook resumes using local output files. Do not mix runs, dependency versions or model revisions in the same output directory; its configuration check does not capture all of these details.
- On resumed runs, qualification metadata can depend on which models complete successfully. Inspect failures and coverage, not only the completion message.
- Notebook analysis drops duplicate observation keys and permits partial paired tests; the release audit instead checks uniqueness and matches the supplied complete record counts.
- Original bootstrap confidence intervals are preserved but are not independently recomputed by the offline audit.
- Figures and paper are preserved; their rendering code is not fully included. No figures were regenerated.
- No model inference, external replication, peer review, or bibliographic verification was performed during repository preparation.
