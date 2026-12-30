# ViHDR: A Vietnamese Benchmark for Context-Grounded Hallucination Diagnosis and Repair

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Language: Vietnamese](https://img.shields.io/badge/Language-Vietnamese-red.svg)](#dataset-overview)
[![Tasks: QA & SUM](https://img.shields.io/badge/Tasks-QA%20%26%20Summarization-green.svg)](#dataset-statistics)

Official dataset release for **ViHDR** (*Trang Hong Pham, Ngoc Nhu-Hong Ho, Tin Van Huynh, and Kiet Van Nguyen*, University of Information Technology, VNU-HCM).

**ViHDR** is a Vietnamese benchmark for context-grounded hallucination **detection (Layer 1)**, **span localization & evidence linking (Layer 2)**, **five-class error diagnosis (Layer 3)**, and **repair-action prediction & text repair (Layer 4)** across **Question Answering (QA)** and **Summarization (SUM)** in six domains: *education, finance, law, medicine, general news,* and *science*.

![ViHDR Construction Pipeline](figures/vihdr_construction.png)

---

## Dataset Overview

ViHDR comprises **29,138 responses** (**14,992 QA** and **14,146 SUM**) and **25,810 hallucination-span annotation entries** (**11,140 QA** and **14,670 SUM**) partitioned into document-disjoint **80 / 10 / 10** train, development, and test splits. All 3,888 document IDs shared between QA and SUM receive consistent split assignments, enabling document-disjoint cross-task evaluation.

![ViHDR Distributions](figures/vihdr_dataset_distribution.png)

### Dataset Statistics

| Category | QA Train | QA Dev | QA Test | **QA Total** | SUM Train | SUM Dev | SUM Test | **SUM Total** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Responses** | 12,012 | 1,444 | 1,536 | **14,992** | 11,327 | 1,418 | 1,401 | **14,146** |
| **Documents** | 5,941 | 743 | 743 | **7,427** | 7,524 | 944 | 935 | **9,403** |
| **Passages** | 7,753 | 947 | 973 | **9,673** | 11,327 | 1,418 | 1,401 | **14,146** |
| **Span entries** | 8,950 | 1,078 | 1,112 | **11,140** | 11,807 | 1,446 | 1,417 | **14,670** |
| No hallucination | 4,464 | 539 | 594 | **5,597** | 3,064 | 405 | 414 | **3,883** |
| Intrinsic | 3,321 | 359 | 397 | **4,077** | 3,020 | 373 | 360 | **3,753** |
| Extrinsic | 2,995 | 394 | 398 | **3,787** | 2,230 | 269 | 268 | **2,767** |
| Mixed | 1,232 | 152 | 147 | **1,531** | 3,013 | 371 | 359 | **3,743** |

- **Span types:** QA has 5,616 `contradicted` and 5,524 `unsupported` spans; SUM has 7,874 `contradicted` and 6,796 `unsupported` spans.
- For complete taxonomy definitions, annotation protocol, domain breakdown, and ethical considerations, see [DATASET_CARD.md](DATASET_CARD.md).

---

## Repository Structure

```text
ViHDR/
├── README.md                  # Benchmark overview, schema, usage, and citation
├── DATASET_CARD.md            # Detailed datasheet, taxonomy, and ethical notice
├── CITATION.cff               # GitHub citation metadata
├── LICENSE                    # MIT License
├── data/
│   ├── qa/
│   │   ├── train.json         # 12,012 QA instances
│   │   ├── dev.json           #  1,444 QA instances
│   │   └── test.json          #  1,536 QA instances
│   ├── sum/
│   │   ├── train.json         # 11,327 SUM instances
│   │   ├── dev.json           #  1,418 SUM instances
│   │   └── test.json          #  1,401 SUM instances
│   └── checksums.sha256       # SHA-256 checksums for all split files
├── examples/
│   ├── qa_sample.json         # 4 representative QA examples (1 per response label)
│   └── sum_sample.json        # 4 representative SUM examples (1 per response label)
├── figures/
│   ├── vihdr_construction.png
│   └── vihdr_dataset_distribution.png
└── scripts/
    └── verify_dataset.py      # Integrity, schema, leakage, and statistics checker
```

---

## Data Format & Schema

Each split file is a UTF-8 JSON array of instance objects. Browse small readable previews directly in [`examples/qa_sample.json`](examples/qa_sample.json) and [`examples/sum_sample.json`](examples/sum_sample.json).

### Instance Fields

| Field | Type | Description |
|---|---|---|
| `qa_id` / `sum_id` | `string` | Unique instance identifier (`qa_id` in QA, `sum_id` in SUM). |
| `doc_id` | `string` | Source document identifier (disjoint across train/dev/test). |
| `chunk_id` | `string` | Grounding passage identifier within the source document. |
| `domain` | `string` | One of `education`, `finance`, `legal`, `medical`, `news` (General News), `science`. |
| `content` | `string` | Grounding source context $c$. |
| `question` | `string` | Question (QA) or summarization instruction (SUM) $q$. |
| `answer` | `string` | Generated response $a$ to be verified. |
| `label` | `string` | Response-level label: `no_hallucination`, `intrinsic_hallucination`, `extrinsic_hallucination`, `mixed_hallucination`. |
| `span_label` | `list[dict]` | List of hallucination-span annotation entries (`[]` for `no_hallucination`). |
| `fixed_answer` | `string` | Context-grounded corrected response (matches `answer` when `no_hallucination`). |

### Span Entry Fields (`span_label[*]`)

| Field | Type | Description |
|---|---|---|
| `span` | `string` | Minimal erroneous substring in `answer`. |
| `label` | `string` | `contradicted` or `unsupported`. |
| `evidence` | `string \| null` | Refuting/corrective context excerpt from `content` (`null` for `unsupported`). |
| `diagnosis` | `string` | One of `circumstance_error`, `entity_substitution`, `numerical_distortion`, `predicate_error`, `unsupported_addition`. |
| `repair_action` | `string` | One of `replace_span`, `delete_span`, `delete_claim`, `rewrite_claim`. |

---

## Quickstart & Verification

### Verify Checksums, Schema & Paper Statistics

```bash
python3 scripts/verify_dataset.py
```

### Load in Python

```python
import json
from pathlib import Path

qa_test = json.loads(Path("data/qa/test.json").read_text(encoding="utf-8"))
sum_test = json.loads(Path("data/sum/test.json").read_text(encoding="utf-8"))

print(f"QA test:  {len(qa_test):,} responses")
print(f"SUM test: {len(sum_test):,} responses")
```

---

## Summary of Test-Set Baselines

Top test-split results reported in the ViHDR paper (%):

| Task | Metric | QA Best Fine-Tuned | QA Best Prompted LLM | SUM Best Fine-Tuned | SUM Best Prompted LLM |
|---|---|---|---|---|---|
| **L1: Response Detection** | Macro-F1 | ViCLSR: **84.62** | Qwen3.5-4B (FS): 60.21 | XLM-R-large: **68.45** | Qwen3.5-4B (FS): 43.27 |
| **L2: Span & Evidence** | S-F1 / E-F1 | XLM-R-large **76.77** / ViT5 **55.33** | Qwen (FS) 65.76 / Gemma (ZS) 33.40 | XLM-R-large **58.17** / ViT5 **50.89** | Qwen (ZS) 56.57 / Gemma (ZS) 32.98 |
| **L3: Gold-Span Diagnosis** | Macro-F1 | XLM-R-large: **86.71** | Gemma-4-E4B-it (FS): 63.43 | mmBERT-base: **78.75** | Qwen3.5-4B (FS): 60.94 |
| **L4: Repair (Err / Clean EM)** | Edit $F_{0.5}$ / Clean EM | mT5-base: **46.24** / **98.82** | Qwen (ZS) 33.96 / (FS) 83.84 | mT5 **53.64** / ViT5 **80.19** | Qwen (FS) 39.18 / Gemma (ZS) 63.04 |

---

## Citation

If you use **ViHDR** in your research, please cite:

```bibtex
@misc{pham2026vihdr,
  title        = {{ViHDR}: A {Vietnamese} Benchmark for Context-Grounded Hallucination Diagnosis and Repair},
  author       = {Pham, Trang Hong and Ho, Ngoc Nhu-Hong and Huynh, Tin Van and Nguyen, Kiet Van},
  year         = {2026},
  howpublished = {\url{https://github.com/hongngoc1210/ViHDR}}
}
```

---

## License & Acknowledgements

- ViHDR is released under the **MIT License** (see [LICENSE](LICENSE) and [DATASET_CARD.md](DATASET_CARD.md)).
- This research is funded by **Vietnam National University Ho Chi Minh City (VNU-HCM)** under grant number **DS2025-26-01**.
- Contact: `{23521630, 23521021}@gm.uit.edu.vn`, `{tinhv, kietnv}@uit.edu.vn`.
