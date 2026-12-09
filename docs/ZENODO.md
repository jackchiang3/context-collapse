# Zenodo preprint deposit preparation

Version 1.1.0 is prepared as a **preliminary research preprint, not peer reviewed**. No Zenodo deposit, reservation, record or DOI has been created by this repository update.

## Recommended deposit

Use the revised `manuscript/Context_Collapse_Preprint_v1.1.pdf` as the principal file. If depositing supporting research artifacts in the same record, include a source archive of the reviewed Git commit and the license scope notice. Keep the original v1.0 paper clearly identified as historical evidence inside that source archive, rather than presenting two PDFs as competing current papers.

A preprint-only record can link to the GitHub repository for software/data. A combined record may use the preprint resource type as its main contribution. For separate substantial software/data records, use their appropriate resource types and link the records; do not reuse a preprint DOI for a different object.

## Metadata to enter

| Field | Value |
| --- | --- |
| Title | Context Contamination and Authoritative Recovery in Large Language Models |
| Resource type | Publication → Preprint (not a peer-reviewed journal article) |
| Creator | Jack Chiang; do not invent an affiliation or ORCID |
| Version | 1.1.0 |
| Publication date | 2026-12-09, the date this revision was made publicly available on GitHub |
| License for paper/figures/data | Creative Commons Attribution 4.0 International (CC BY 4.0) |
| License for included software | MIT, explicitly scoped by LICENSE.md |
| Access | Public/open |
| Related resource | https://github.com/Doggo3/context-collapse |
| Description | Use the abstract and methodological limitations in `.zenodo.json`; retain preliminary/not-peer-reviewed status and AI disclosure |
| DOI | No existing DOI; allow Zenodo to assign one, or reserve one in the actual deposit before embedding it |

The prepared `.zenodo.json` uses the GitHub-integration metadata format. Its single primary license field is CC BY 4.0; its notes and `LICENSE.md` explicitly preserve MIT for code. In the current manual deposit form, add both licenses when including both research and software files, as Zenodo supports mixed-license uploads. For a PDF-only deposit, CC BY 4.0 alone is appropriate.

Do not manually create a GitHub release solely to test this metadata: a connected Zenodo GitHub integration could archive it. This preparation commits and pushes corrected files only. The local metadata checks are not a substitute for Zenodo's server-side draft validation and final preview.

Before publishing a deposit, run `python scripts/verify_publication.py`, inspect the final PDF, check the uploaded file set, and use Zenodo's Save draft/Preview checks. If a DOI is reserved, add only that actual identifier to citation metadata and the manuscript, rebuild and inspect the PDF, and then publish. A DOI is registered only when the record is published.

Official guidance, checked December 9, 2026: [create an upload](https://help.zenodo.org/docs/deposit/create-new-upload/), [resource types](https://help.zenodo.org/docs/deposit/describe-records/resource-type/), [licenses and mixed-license uploads](https://help.zenodo.org/docs/deposit/describe-records/licenses/), [metadata API](https://developers.zenodo.org/).
