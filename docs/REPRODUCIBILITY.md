# Reproducibility of version 1.1.0

## Preserved evidence

All 13 original release files remain byte-identical, tracked by `provenance/sha256.json`. The original manuscript and citation metadata are now under `provenance/v1.0/`; the original PDF, notebook, figures, result archives and recomputed tables retain their original content. `provenance/sha256.v1.0.json` records the historical mapping before the two moves. Historical prose may describe the pre-license or pre-publication state; current root documentation supersedes that status.

## Verified analysis and paper build

Follow the commands in the root README. `verify.py` requires only the standard library. `verify_publication.py` uses the pinned audit environment to recompute archived science in a temporary directory, compare the results to `results/audit-v1.1/`, check SciPy exact tests, and validate the revised paper's tables and PDF numerical content. It reproduces bootstrap intervals with NumPy RNG seed 63401 and 5,000 resamples.

`build_paper.py` reads `results/audit-v1.1/accuracies.csv` and `manuscript.md`, generates revised figures, and renders the revised PDF. Install `requirements-audit.txt` for tested direct dependencies or `requirements-audit-lock.txt` for the complete captured audit/build package environment. These are new CPU analysis/build environments, not recovered historical inference environments. Cross-platform fonts or rendering libraries may produce different binary PDF/PNG hashes; numerical checks are independent of those bytes.

## New inference replication

1. Open `notebooks/Context_Collapse_V6.ipynb` in a fresh Google Colab runtime and select a CUDA GPU with sufficient memory for a 7B model in float16. GPU memory and runtime requirements have not been measured independently here.
2. The notebook imports torch, transformers, numpy, scipy, pandas, matplotlib and tqdm; `device_map='auto'` also requires accelerate. Install missing packages in a setup cell, for example `%pip install transformers accelerate numpy scipy pandas matplotlib tqdm`; keep Colab's CUDA-compatible PyTorch installation unless deliberately constructing a new environment.
3. Record exact package versions, Python/CUDA versions, GPU model, tokenizer settings, chat templates, and immutable model/tokenizer commit IDs before running. The preserved notebook uses unpinned model identifiers. Pin revisions in a separately saved new-run copy; do not imply those revisions were used historically.
4. Run cells in order. Output paths are `/content/context-collapse-v6` and `/content/context-collapse-v6-results.zip`. Start with an empty output directory and export results before disconnecting. The final download cell requires `google.colab`; replace it only in a separately saved non-Colab copy.
5. Check every model's failures, qualification and complete 200-seed × six-level × three-condition coverage. Compare new results separately; never overwrite the archived original ZIPs.

## Known limits and operational caveats

- The V5 inference notebook, historical model/tokenizer revisions, full historical dependency lock and hardware details are missing. Recorded V6 metadata reports PyTorch `2.14.1+cu130`; that string is not a tested installation recommendation.
- The available pure generator reproduces every main V5/V6 prompt and key. This does not reconstruct model execution or validate the provenance of logits.
- The notebook resumes files based on its saved configuration, but that configuration omits model revisions and several environment details. Mixing runs can silently combine incompatible records. Use fresh directories.
- Analysis in the preserved notebook drops duplicate keys and permits partial pairs after failures. Do not treat a completion message as proof of full coverage. The supplied archived datasets pass the stricter independent checks.
- Single-versus-batch diagnostics report 8/8 agreements for each model, but per-case diagnostic logits were not saved. Those agreement summaries cannot be independently verified offline.
- No fresh GPU inference, external replication or human peer review is claimed by this release.

Official model cards and terms: [Qwen 3B](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct) (qwen-research), [Qwen 7B](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct) (Apache-2.0), [SmolLM2](https://huggingface.co/HuggingFaceTB/SmolLM2-1.7B-Instruct) (Apache-2.0).
