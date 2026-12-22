# OWASP AIVSS v1.0 — LIA Scan Audit Suite (V0.7.0 — English Edition, AISVS-Harmonized)

Native English edition of the operational human-audit, scoring, and remediation suite built on **OWASP AIVSS — Agentic AI Vulnerability Scoring System v1.0**, harmonized with the governed evidence chain, **AI-BOM / Annex A Evidence Freshness** model, centralized `Lists`, and **typed non-flat Crosswalk** architecture of [`owasp_aisvs_1_0_1_workbook_v1.xlsx`](../../AISVS/owasp_aisvs_1_0_1_workbook_v1.xlsx).

[![OWASP AIVSS v1.0 Video Preview — 35s Full-HD](../../media/preview_aivss_v1_0.gif)](../../media/LIA-Scan_OWASP-AIVSS-v1.0_SwarmStyle-35s_16x9.mp4)

> **Video Overview (35s, 1920×1080, 30 fps)**: [Watch / Download Full-HD MP4](../../media/LIA-Scan_OWASP-AIVSS-v1.0_SwarmStyle-35s_16x9.mp4) · [LIA Scan Platform Video](../../media/LIA-Scan_Promo-35s_16x9_Loop.mp4)

> **Governance Notice**: This suite documents and challenges a human evaluation of an established agentic AI finding. It does not perform automated vulnerability scanning, does not replace the FIRST CVSS v4.0 calculator or external AIVSS calculators, is not legal advice, and claims no official OWASP certification or endorsement.

---

## What’s New in V0.7.0 (AISVS Harmonization)

1. **3-Tier Governed Evidence Chain**:
   - **`Repositories`** (`RegRepositories`, `RefsRepositories`): governed evidence vaults (type, retention, access control, last review).
   - **`Evidence`** enriched (`RegEvidence`): 10 AISVS `Evidence Type` categories, `Repository ID`, **`Observed` vs `Attested`** nature, automatic **`Freshness Status`** (`Fresh` / `Aging (≤30d)` / `Expired`), and **Annex A progressive `Freshness Score` (0–100%)** decaying assurance with evidence age (rolled up to `Dashboard` & `Executive Summary`).
   - **`Evidence Links`** (`RegEvidenceLinks`): SOC 2 / AISVS **`Coverage Type`** (`Design`, `Implementation`, `Operating effectiveness`, `Supporting`) + **`Validation Status`** supporting the 2-artefact rule (design + operating evidence).
2. **5-Axis `AI-BOM` Envelope** in `Mission` (`R34:R38`): `Model`, `Retrieval & Memory`, `Prompts & Policies`, `Tools & Extensions`, `Permissions & IAM` linked to `Revision Log (Q-104)`.
3. **Typed `Crosswalk` (Never Flat) + Dynamic `Compliance` Dashboard**: 75 typed relationships (`direct_obligation`, `implementation_evidence`, `supporting_measure`, `partial`) computed from responses with confidence scores and covered/uncovered elements across **9 frameworks** — all **6 AISVS frameworks** (`ISO_27001_2022`, `NIST_CSF_2_0`, `NIS2_DIRECTIVE`, `EU_AI_ACT`, `HIPAA`, `ANSSI`) plus **3 AI & financial-resilience extensions** (`ISO_42001`, `NIST_AI_RMF`, `DORA`). *Not full compliance with any listed framework: scope covers strictly the AI / agentic vulnerability slice intersecting them.*
4. **Centralized `Lists` Tab**: single source of truth for dropdown validations (zero inline lists > 255 characters; zero Excel repair warnings).

---

## Contents of `AIVSS/EN/` (V0.7.0 EN)

| File | Purpose |
| --- | --- |
| `LIA-Scan_AIVSS-v1.0_Audit-Workbook_V0.7.0_EN.xlsx` | **Blank English Audit Workbook** (26 native EN sheets, 19 tables, 4,151 formulas, 716 internal links, traffic lights). |
| `LIA-Scan_AIVSS-v1.0_Fictive-Example_V0.7.0_EN.xlsx` | **Complete Worked Fictive Dossier** (`ASI06`, `CVSS 6.8`, firm `A2` despite `RH:X`, `U [8–9]`, `AIVSS 8.9`, 40/40 Blocking = 100% Essential Track, 5-axis AI-BOM, 4 repositories, 12 typed/observed evidences, 16 Design/Operating links, 3 actions, `Q-104` Revision Log). |
| `LIA-Scan_AIVSS-v1.0_Auditor-Guide_V0.7.0_EN.pdf` & `.docx` | **Illustrated Auditor Guide** (visual decision trees, 5 agentic metrics, Tables 11 & 12, 10 role interview guides covering all 106 questions, 3 worked cases). |
| `LIA-Scan_AIVSS-v1.0_Client-Report-FICTIVE_V0.7.0_EN.pdf` | Sample **5-page Executive Committee PDF Report** auto-generated from the fictive dossier. |
| `LIA-Scan_AIVSS-v1.0_Verification-Report_V0.7.0_EN.pdf` | **QA Verification Report** with structural audit counts and SHA-256 checksums. |
| `tools/export_aivss_json.py` & `tools/generate_audit_report.py` | Python CLI tools for **§9.1 JSON + AI-BOM + Repositories + Crosswalk** export and **Client PDF Report** generation. |
| `LIA-Scan_AIVSS-v1.0_Fictive-Example_V0.7.0_EN_export.json` | Sample normative JSON export generated from the worked fictive dossier. |

---

## Running the Python CLI Tools

```bash
python tools/export_aivss_json.py LIA-Scan_AIVSS-v1.0_Fictive-Example_V0.7.0_EN.xlsx
python tools/generate_audit_report.py LIA-Scan_AIVSS-v1.0_Fictive-Example_V0.7.0_EN.xlsx
```

---

## French Edition

The French edition (`V0.7.0`) is available in [`../README.md`](../README.md).
