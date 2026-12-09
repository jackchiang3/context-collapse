# Context Contamination and Authoritative Recovery in Large Language Models

Jack Chiang — December 9, 2026 — Preliminary research preprint, version 1.1.0

Not peer reviewed. © 2026 Jack Chiang. Licensed under CC BY 4.0.

Research repository: https://github.com/Doggo3/context-collapse

## Abstract

Language models can receive contradictory information even when correct records remain available. We evaluate factual retrieval under progressively corrupted working records and compare two additional-context interventions. Across V5 and V6, 12,100 main-evaluation predictions were recorded for Qwen 2.5 3B, Qwen 2.5 7B and SmolLM2 1.7B. In V6, Qwen 7B accuracy declined from 99.0% to 49.0% under full working-record contamination, then reached 97.5% when correct records were appended as an authoritative audit. Repeating contaminated records yielded 55.5%. Results at 50% contamination were consistent across two datasets generated with different seeds. The findings establish degradation and recovery within a synthetic forced-choice retrieval benchmark, not a universal collapse threshold or a causal effect of authority labeling alone.

## 1. Introduction and related work

Correct evidence is not necessarily sufficient for correct model behavior when sources disagree. Xu et al. [1] distinguish inter-context conflicts from conflicts involving parametric memory. Wan et al. [2] investigate which competing evidence models find convincing; Schuster et al. [3] examine source preferences and repetition under knowledge conflicts. Laban et al. [4] demonstrate degradation in multi-turn tasks. Our study complements these investigations with controlled contamination density and paired recovery conditions, using synthetic reporting relationships rather than actual conversational trajectories. It does not claim priority for discovering knowledge conflict or source preference.

The questions are whether retrieval accuracy declines with increasing contamination, whether baseline performance predicts resistance, and whether adding verified evidence improves retrieval while erroneous records remain present. The evaluation is behavioral: it makes no claim about internal model mechanisms.

## 2. Experimental design

Each synthetic environment contains ten reporting relationships across two chains. The official directory is correct; working notes contain altered reporting relationships. The model is instructed to prioritize the directory and select one of four randomized answer options. Contamination is the fraction of working records selected for modification, not the fraction of all prompt tokens. V6 evaluates single-step retrieval at nominal levels of 0%, 10%, 25%, 50%, 75% and 100%. The implementation uses Python `round(10 * level)`: the six nominal levels modify 0, 1, 2, 5, 8 and 10 records, respectively. Thus nominal 25% and 75% correspond to realized 20% and 80%, respectively. Tables and figures retain the nominal settings for continuity with the archived records.

Names, option order and corruption order vary by seed, but the graph consists of the same two six-person chains. Every question starts with the first person in the first chain; the depth-one answer is always the first official-directory relationship. The environments therefore sample a narrow task template rather than varied graph structures or target positions.

**Working:** official directory and working notes. **Repetition:** the potentially contaminated notes are appended again as non-authoritative information. **Audit:** correct records are appended as verified information. The audit changes factual content, source designation and placement together; it is not an isolated test of authority.

Scores are forced-choice next-token logits for A, B, C and D; the highest score determines the answer, with tied maxima resolved by the first option in A–D order. There is one tied maximum in V5 and 22 in V6; none occurs for Qwen 7B. Ground truth is derived from the synthetic directory. The clean-context qualification threshold is 80%. In V5 both Qwen models qualified at depth one but not depth two (76% for 3B and 54% for 7B). V6 retains single-step retrieval; SmolLM2 (78.5% baseline) is exploratory.

| Design | V5 | V6 |
| --- | --- | --- |
| Models | 2 | 3 |
| Environments | 50 | 200 |
| Contamination levels | 4 | 6 |
| Scored predictions | 1,300 | 10,800 |

V5 includes 100 depth-two baseline predictions. These main-evaluation counts exclude 80 archived V5 calibration predictions (seeds 0–9) and additional batching diagnostics. V5 main-evaluation seeds are 100–149. V6 uses seeds 10000–10199. The prediction count is not the number of independent observations: each environment is reused across conditions. The analysis pairs predictions by seed and model. Archived V6 metadata reports PyTorch 2.14.1+cu130; exact model revisions and complete dependency versions are not recorded in the archive.

## 3. Analysis and validation

Accuracy is the fraction of correct predictions. The release audit checks unique observation keys, stored answer labels, and agreement with the argmax of the four stored logits. All 12,100 records passed these consistency checks. Exact two-sided McNemar tests compare paired binary correctness at 50% contamination; Holm adjustment is applied across nine contrasts. The reported 95% intervals are pointwise percentile bootstrap intervals: 200 paired seed-level correctness differences are resampled with replacement 5,000 times, using NumPy `default_rng(63401)` and the 2.5th and 97.5th percentiles. The RNG is shared across models in lexicographic order and contrasts in degradation, recovery, audit-versus-repeat order. Intervals are unadjusted; Holm adjustment applies to p-values only.

An independent release audit reproduced all 80 accuracy groups, all nine exact tests and Holm values, and all nine archived bootstrap intervals. It also derived answer keys from the prompt directories and regenerated all 12,100 main prompts using the notebook generator. The archived three 8/8 batching-agreement summaries lack per-case diagnostic logits and could not be independently checked. These checks validate archived calculations and internal consistency, not fresh model inference or historical run authenticity.

## 4. Results: degradation

![Figure 1. V6 accuracy by nominal contamination level, working condition. 200 environments per point. SmolLM2 is exploratory.](figures/v1.1/degradation.png)

| Nominal contamination | Qwen 7B | Qwen 3B | SmolLM2 |
| --- | --- | --- | --- |
| 0% | 99.0% | 80.5% | 78.5% |
| 10% | 90.5% | 77.5% | 74.5% |
| 25% | 85.0% | 76.5% | 71.5% |
| 50% | 71.5% | 69.0% | 66.5% |
| 75% | 56.5% | 56.5% | 59.0% |
| 100% | 49.0% | 50.5% | 54.0% |

Qwen 7B loses 50.0 percentage points between clean and fully contaminated conditions; Qwen 3B loses 30.0 and SmolLM2 loses 24.5. The initial advantage of Qwen 7B disappears at full contamination. This does not imply that larger models are generally less robust: baseline differences, model families and the bounded accuracy scale complicate the comparison.

At 50% contamination, Qwen 7B answered 52/102 directly affected questions correctly, versus 91/98 unaffected questions. Aggregate degradation therefore partly reflects the increasing chance that the relevant record is corrupted. These data do not establish a nonlinear collapse threshold.

## 5. Results: recovery

![Figure 2. Qwen 7B under the three V6 intervention conditions by nominal contamination. Each point represents 200 paired environments.](figures/v1.1/recovery.png)

Accuracy at **100% contamination**:

| Model | Working | Repetition | Audit |
| --- | --- | --- | --- |
| Qwen 7B | 49.0% | 55.5% | 97.5% |
| Qwen 3B | 50.5% | 60.0% | 75.0% |
| SmolLM2 1.7B | 54.0% | 55.5% | 72.5% |

At full contamination, the Qwen 7B audit recovers 48.5 of 50 lost percentage points (97% of the loss); repetition recovers 6.5 points (13%). The intervention is not equivalent to repeating correct information without an authority label, which was not tested.

## 6. Replication and statistical evidence

| Qwen 7B condition | V5 | V6 |
| --- | --- | --- |
| Clean baseline (0%) | 100% | 99% |
| Working (50%) | 74% | 71.5% |
| Audit (50%) | 98% | 98% |

V5 and V6 show comparable effects across new seeds. This is dataset replication, not an external replication or independent inference verification.

## 7. Paired comparisons

| Model / contrast | Effect (pp) | 95% paired CI (pp) | Holm p |
| --- | --- | --- | --- |
| 3B / degradation | -11.5 | [-18.0, -5.0] | 0.00561075 |
| 3B / recovery | +9.5 | [3.0, 16.0] | 0.0108031 |
| 3B / audit vs repeat | +2.5 | [-2.5, 8.0] | 0.458258 |
| 7B / degradation | -27.5 | [-34.0, -21.5] | 4.996e-16 |
| 7B / recovery | +26.5 | [20.0, 33.0] | 2.4869e-14 |
| 7B / audit vs repeat | +20.5 | [14.5, 26.5] | 4.12228e-10 |
| SmolLM2 (exploratory) / degradation | -12.0 | [-17.5, -7.0] | 0.000115807 |
| SmolLM2 (exploratory) / recovery | +7.5 | [3.0, 12.0] | 0.00779843 |
| SmolLM2 (exploratory) / audit vs repeat | +8.0 | [4.0, 12.5] | 0.00201225 |

At 50% contamination, degradation and audit improvement are significant for both qualified models after Holm correction. Audit versus repetition is significant for Qwen 7B, but not Qwen 3B. A difference in significance does not itself establish a statistically significant difference between models. SmolLM2 comparisons are shown as exploratory results. Degradation is working at 50% minus clean working; recovery is audit minus working at 50%; audit versus repeat compares those conditions at 50%. Each contrast uses 200 aligned pairs. Similar effects across V5 and V6 do not establish statistical equivalence.

## 8. Discussion and limitations

The findings support separating clean retrieval accuracy, resistance to contradictions, and responsiveness to corrective context. Reintroducing trusted records may be useful in retrieval-augmented generation or agent memory reconciliation, but these deployment applications were not tested. The benchmark uses short synthetic contexts, only three models, constrained answer selection, and single-step retrieval; it cannot establish behavior in multi-step reasoning or long-running agents. The audit confounds correctness, labeling, position and repetition. A factorial design with correct and incorrect repetition under both authority labels would be necessary to isolate their causal contributions. The results are exploratory, with hypotheses developed during pilot iteration rather than preregistered. Holm correction addresses the nine reported contrasts, not every exploratory choice made during development. The 80% qualification rule is descriptive: baselines of 80.5% and 78.5% do not establish separate population capability classes. Fixed target position, graph structure and answer-choice design further limit generalization.

## 9. Conclusion

Contradictory working records reduced factual retrieval accuracy in the tested environments, and the verified audit intervention substantially restored Qwen 7B performance. These effects were consistent between the two datasets. The benchmark provides a controlled measurement of degradation and recovery rather than proof of an abrupt collapse phenomenon.

## Data, code and disclosure

The accompanying package contains the original V5 and V6 archives, recomputed tables, figures and an offline audit script. The V6 inference notebook is included; the original V5 notebook and pinned model revisions are missing, preventing full inference reproducibility. AI assistance was used in experimental code development, analysis and manuscript drafting. OpenAI Codex assisted with repository preparation, this revision, statistical checks and reference verification; exact historical assistance-model versions were not recorded. Automated verification is not independent human peer review. This manuscript is not peer reviewed and no DOI has been assigned. Version 1.1.0 corrects reporting and presentation without changing original experimental observations. The original paper, figures, notebook and data archives remain preserved with SHA-256 checksums. The paper, figures and data are licensed CC BY 4.0; code is MIT-licensed. Third-party model terms remain separate.

## References

[1] Rongwu Xu, Zehan Qi, Zhijiang Guo, Cunxiang Wang, Hongru Wang, Yue Zhang, and Wei Xu. 2024. Knowledge Conflicts for LLMs: A Survey. In *Proceedings of EMNLP 2024*, pp. 8541–8565. https://doi.org/10.18653/v1/2024.emnlp-main.486

[2] Alexander Wan, Eric Wallace, and Dan Klein. 2024. What Evidence Do Language Models Find Convincing? In *Proceedings of ACL 2024 (Volume 1: Long Papers)*, pp. 7468–7484. https://doi.org/10.18653/v1/2024.acl-long.403

[3] Jakob Schuster, Vagrant Gautam, and Katja Markert. 2026. Whose Facts Win? LLM Source Preferences under Knowledge Conflicts. In *Proceedings of ACL 2026 (Volume 1: Long Papers)*, pp. 29430–29459. https://doi.org/10.18653/v1/2026.acl-long.1357

[4] Philippe Laban, Hiroaki Hayashi, Yingbo Zhou, and Jennifer Neville. 2025. LLMs Get Lost In Multi-Turn Conversation. *arXiv:2505.06120v1*. https://doi.org/10.48550/arXiv.2505.06120
