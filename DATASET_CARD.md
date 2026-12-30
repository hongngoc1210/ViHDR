# Dataset Card for ViHDR

## Dataset Summary

**ViHDR** is a Vietnamese benchmark for context-grounded hallucination detection, span localization, contextual evidence linking, factual error diagnosis, and structured repair across **Question Answering (QA)** and **Summarization (SUM)**.

- **Total instances:** 29,138 responses (14,992 QA + 14,146 SUM)
- **Total span entries:** 25,810 hallucination-span annotation entries (11,140 QA + 14,670 SUM)
- **Language:** Vietnamese (`vi`)
- **Domains (6):** Education (`education`), Finance (`finance`), Law (`legal`), Medicine (`medical`), General News (`news`), Science (`science`)

---

## Supported Tasks

1. **Layer 1 — Response-Level Hallucination Detection:** 4-way classification of `(content, question, answer)` into `no_hallucination`, `intrinsic_hallucination`, `extrinsic_hallucination`, or `mixed_hallucination`.
2. **Layer 2 — Span Localization & Evidence Linking:** Extract minimal erroneous spans from `answer`, classify each as `contradicted` or `unsupported`, and link `contradicted` spans to refuting/corrective evidence in `content`.
3. **Layer 3 — Five-Class Error Diagnosis:** Given a localized erroneous span in context, classify the factual mismatch into one of five diagnosis categories.
4. **Layer 4 — Structured Repair Action Prediction (4A) & Text Repair (4B):** Predict one of four edit actions per span and generate a context-grounded `fixed_answer` while preserving clean responses unchanged.

---

## Annotation Taxonomy

### Response-Level Labels
- `no_hallucination`: No contradicted or unsupported factual claims relative to `content`.
- `intrinsic_hallucination`: One or more claims contradicted by `content`, and no unsupported claims.
- `extrinsic_hallucination`: One or more claims unsupported by `content`, and no contradicted claims.
- `mixed_hallucination`: Both contradicted and unsupported claims appear in the same response.

### Span Types
- `contradicted`: Directly conflicts with information stated in `content` (linked to `evidence`).
- `unsupported`: Not established by `content`, regardless of external world truth (`evidence` is `null`).

### Five Diagnosis Categories
- `circumstance_error`: Incorrect time, duration, location, condition, scope, or degree of obligation.
- `entity_substitution`: Incorrect person, organization, agency, title, pronoun, or subject/object entity.
- `numerical_distortion`: Incorrect quantity, numerical value, ratio, unit, or quantitative comparison.
- `predicate_error`: Incorrect action, state, relation, trend, negation, or causal link.
- `unsupported_addition`: Unsupported factual detail, scope restriction, attribution, or inference absent from `content`.

### Four Repair Actions
- `replace_span`: Locally substitute an erroneous span with grounded content from `content`.
- `delete_span`: Remove an unsupported span while preserving the surrounding supported claim.
- `delete_claim`: Remove an entire unsupported claim when no supported proposition remains.
- `rewrite_claim`: Structurally rewrite a claim when contradictions require non-contiguous edits.

---

## Domain Distribution & Corpus Notes

| Domain (`domain` key) | QA | SUM | Total | Share |
|---|---:|---:|---:|---:|
| General News (`news`) | 3,002 | 3,019 | 6,021 | 20.66% |
| Science (`science`) | 2,644 | 2,910 | 5,554 | 19.06% |
| Medicine (`medical`) | 2,383 | 2,932 | 5,315 | 18.24% |
| Finance (`finance`) | 2,570 | 2,704 | 5,274 | 18.10% |
| Law (`legal`) | 2,186 | 1,856 | 4,042 | 13.87% |
| Education (`education`) | 2,207 | 725 | 2,932 | 10.06% |
| **Total** | **14,992** | **14,146** | **29,138** | **100.00%** |

- **Education in SUM:** Education has fewer SUM instances (725; 5.13%) because collected Vietnamese educational source materials frequently contain short notices, fragmented lists, and tabular structures, limiting coherent self-contained passages suitable for summarization.
- **Span-entry counting unit:** Diagnosis and repair counts refer to exported span annotation entries (`span_label`), which may differ from distinct textual intervals or atomic claims when multiple annotations overlap.
- **Optional QA offset keys:** Six legacy QA span entries (5 in `qa/train.json`, 1 in `qa/test.json`) retain optional `span_offset` or `evidence_offset` metadata from construction. These optional fields are preserved in the release.

---

## Construction & Quality Control

1. **Source Preparation:** Vietnamese documents from public academic materials, official legal/electronic repositories, and online news outlets were cleaned, normalized, deduplicated, and segmented into grounding passages.
2. **Response Generation:** Questions/instructions were generated with `Qwen3.5-9B` from human-written seeds; grounded responses were generated with `GPT-5.6-Luna`; targeted hallucinated variants were created with `DeepSeek-V4-Flash-0731` (provisional labels only).
3. **Verification & Difficulty-Aware Selection:** Multi-stage LLM verification (`Gemma-4-31B-it` / `Gemma-4-26B-A4B-it`, `GPT-5.6-Luna`, `GPT-5.6-Terra`) and difficulty-aware selection (`ViHallu`-adapted `Qwen3-4B-Instruct-2507` and `XLM-R-large`) retained challenging errors, confusions, and mixed cases.
4. **Hierarchical Annotation & Adjudication:** `GPT-6-Luna` and `GLM-5.3-Flash` independently assigned diagnosis and repair labels, disagreements were escalated to `Claude Sonnet 5.5`, and unresolved or ambiguous cases underwent human review and adjudication against the source context and evidence.
5. **Document-Disjoint Splitting:** Approximate 80/10/10 document-level splits with zero document ID or normalized exact-context overlap across partitions within either task, and consistent split alignment across all 3,888 shared QA–SUM document IDs.

---

## Limitations & Ethical Considerations

- **Synthetic & Selection Bias:** Targeted hallucination generation and detector-guided selection may introduce synthetic-data and detector-family biases; generalization to naturally occurring hallucinations from unseen generators should be evaluated separately.
- **Class Imbalance:** `unsupported_addition` dominates diagnosis annotations, while `rewrite_claim` is rare (134 QA, 255 SUM); macro-averaged metrics and per-class reporting are recommended.
- **License & Copyright:** ViHDR is released under the **MIT License** (see [LICENSE](LICENSE)). Underlying Vietnamese text passages remain subject to the copyrights of their original publishers; please contact the authors for takedown or attribution requests.

### Privacy & Takedown

ViHDR uses publicly accessible source documents. Public availability does not eliminate privacy risks, and the dataset is not fully anonymized. Names, dates, and contact details may remain in source passages; entity and date information can be necessary for context-grounded hallucination detection, evidence linking, and repair.

**Targeted redaction:** Seven national identity card (CCCD) numbers in the `content` of one SUM training instance (`doc_id: education_utc_23525`) have been replaced with `[REDACTED_ID]`. These numbers do not occur in that instance's question, answer, fixed answer, or span annotations. Record IDs, record counts, split assignments, response text, and annotations are preserved. SUM preview examples avoid exposing candidate lists or identity numbers.

The checksums in [`data/checksums.sha256`](data/checksums.sha256) identify the public-release files.

To request correction, further redaction, removal, or attribution review, contact [23521021@gm.uit.edu.vn](mailto:23521021@gm.uit.edu.vn) with the affected instance/document IDs and a brief explanation. Please avoid including additional sensitive identifiers in the request. The authors will review requests and make appropriate updates to the public release.
