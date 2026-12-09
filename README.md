# Context Collapse

**Version 1.1.0 — preliminary research preprint, not peer reviewed.** Research by Jack Chiang, December 2026.

[Read the revised paper](manuscript/Context_Collapse_Preprint_v1.1.pdf) · [Manuscript source](manuscript.md) · [Scientific audit](docs/SCIENTIFIC_AUDIT.md) · [Zenodo preparation](docs/ZENODO.md)

This synthetic forced-choice benchmark studies factual retrieval under conflicting contextual records. Across 12,100 main-evaluation predictions, Qwen 2.5 3B, Qwen 2.5 7B and SmolLM2 1.7B were evaluated. In V6, Qwen 7B working-condition accuracy fell from 99.0% to 49.0% at full contamination and reached 97.5% with appended verified records. The experiment does not establish a universal collapse threshold or isolate the causal effect of authority labeling.

## Reproduce the archived-data checks

```sh
git clone https://github.com/Doggo3/context-collapse.git
cd context-collapse
python3 scripts/verify.py
```

The basic check requires Python 3.9+ and the standard library only. It checks SHA-256 preservation, archive CRCs, 12,100 recorded answers, exact tests and the original recomputed tables. It writes into a temporary directory.

For the full scientific audit, confidence intervals, manuscript/PDF checks, and paper build, use Python 3.11+ (tested with Python 3.13.5):

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-audit.txt
python scripts/verify_publication.py
```

This additionally derives keys from prompt directories, regenerates all main prompts, verifies 80 grouped accuracies and 80 calibration predictions, checks all nine exact McNemar tests against SciPy, reproduces Holm adjustment and all nine original 95% paired bootstrap intervals, and checks all five revised manuscript tables against the data. It uses temporary output and does not alter experimental records. `requirements-audit-lock.txt` records the complete tested audit/build package environment; neither requirements file describes historical inference.

To inspect independently regenerated tables:

```sh
AUDIT_OUTPUT=$(mktemp -d)
python scripts/scientific_audit.py . "$AUDIT_OUTPUT"
```

The script refuses an output directory inside the repository. Archived logits cannot prove how a historical model run was executed; this workflow verifies the stored evidence and calculations.

## Rebuild the revised paper

After installing `requirements-audit.txt`:

```sh
python scripts/build_paper.py
python scripts/verify_publication.py
```

This rebuilds only `figures/v1.1/` and `manuscript/Context_Collapse_Preprint_v1.1.pdf` from verified audit tables and `manuscript.md`. It preserves the original PDF and original figures. The source, numerical verification, package pins, and explicit versioning are included.

## Rerun model inference

Open [the preserved V6 notebook](notebooks/Context_Collapse_V6.ipynb) in Google Colab, select a CUDA GPU, install any missing dependencies listed in [reproducibility notes](docs/REPRODUCIBILITY.md), and run cells in order in a fresh runtime. It writes to `/content/context-collapse-v6`; keep new results separate from the original ZIPs.

Historical model/tokenizer revisions, a complete environment lock, GPU details and the V5 inference notebook are unavailable. Exact historical inference is **not reproducible from this package alone**. No fresh GPU run is claimed. A new run should record model commit IDs, package versions, CUDA/GPU details and complete coverage. The available generator does reproduce all archived V5 and V6 main prompts.

## Repository guide

| Path | Contents |
| --- | --- |
| [manuscript.md](manuscript.md) | Revised preprint source, version 1.1.0 |
| [manuscript/](manuscript/) | Revised PDF and preserved original PDF |
| [data/](data/) | Unmodified V5/V6 result archives, including original prompts, logits and metadata |
| [notebooks/](notebooks/) | Unmodified cleaned V6 notebook |
| [figures/](figures/) | Original figures and explicitly versioned revised figures |
| [results/](results/) | Original recomputed CSVs and independent `audit-v1.1` tables |
| [scripts/](scripts/) | Original audit, preservation checks, full scientific audit and paper build |
| [provenance/](provenance/) | SHA-256 manifests, original README, original manuscript and citation metadata |
| [docs/](docs/) | Audit findings, reproduction notes, references and Zenodo deposit instructions |

## Interpretation and limitations

- Exposure is nominal: 25% and 75% settings change 20% and 80% of ten records because of integer rounding.
- Seeds instantiate the same two-chain template and fixed target position; observations are paired across conditions.
- Audit and repetition differ in factual content, authority wording and final evidence block, so the intervention is bundled.
- SmolLM2 is exploratory because its observed 78.5% baseline falls below the 80% rule; the rule does not establish a population capability boundary.
- Findings concern constrained single-step retrieval, not general agent memory, multi-turn dialogue or a universal model-size relationship.
- Hypotheses developed during pilot work were not preregistered. Bootstrap intervals are pointwise, while p-values are Holm-adjusted over nine contrasts.

## Citation, disclosure and licensing

[CITATION.cff](CITATION.cff) identifies the preliminary manuscript as the preferred citation. No DOI or Zenodo record has been created. AI assistance was used in code development, analysis and drafting; Codex assisted with repository preparation and verification. The manuscript describes this assistance and the missing historical model/version details. Automated checks are not independent human peer review.

**Paper, figures and data: CC BY 4.0. Code: MIT.** See [LICENSE.md](LICENSE.md) for scope and full texts. Third-party models retain their own terms; model weights are not included.
