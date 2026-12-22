# OWASP AIVSS v1.0 — LIA Scan Audit Suite (V0.6.0 — English Edition)

Native English edition of the operational human-audit, scoring, and remediation suite built on **OWASP AIVSS — Agentic AI Vulnerability Scoring System v1.0** (includes the full 610-row English OWASP reference corpus).

> **Governance Notice**: This suite documents and challenges a human evaluation of an established agentic AI finding. It does not perform automated vulnerability scanning, does not replace the FIRST CVSS v4.0 calculator or external AIVSS calculators, is not legal advice, and claims no official OWASP certification or endorsement.

---

## Contents of `AIVSS/EN/`

### 1. Excel Workbooks (21 native English sheets · 15 tables · 3,402 formulas · 712 links · 0 errors)

| File | Purpose |
| --- | --- |
| `LIA-Scan_AIVSS-v1.0_Audit-Workbook_V0.6.0_EN.xlsx` | **Blank English Audit Workbook** ready for live engagements (zero Excel repair warnings). |
| `LIA-Scan_AIVSS-v1.0_Fictive-Example_V0.6.0_EN.xlsx` | **Complete Worked Fictive Dossier**: `ASI06`, `CVSS 6.8` (boundary `7.0`), `AIVSS:1.0/LC:I/CP:C/AP:N/RH:X/ES:M` → firm `A2` despite `RH:X`, `U [8–9]`, `AIVSS 8.9`, 40/40 Blocking questions completed (`100%` Essential Track), 12 admitted pieces of evidence, 3 actions, and Q-104 Revision Log. |

### 2. Auditor Guide & Reports

| File | Purpose |
| --- | --- |
| `LIA-Scan_AIVSS-v1.0_Auditor-Guide_V0.6.0_EN.pdf` | **Auditor Guide** (13 pages A4): visual end-to-end decision tree & ecosystem diagrams, 7 golden rules, field guide for the 5 agentic metrics (`LC/CP/AP/RH/ES`), Tables 11 & 12, evidence admissibility, 10 role-based interview guides (106 questions), and 3 worked mini-cases. |
| `LIA-Scan_AIVSS-v1.0_Auditor-Guide_V0.6.0_EN.docx` | Editable Word version of the Auditor Guide. |
| `LIA-Scan_AIVSS-v1.0_Client-Report-FICTIVE_V0.6.0_EN.pdf` | Sample **5-page Executive Committee Report** auto-generated from the worked fictive dossier (KPI cards, domain coverage chart, tracked reserves, remediation plan, Q-104 Revision Log, and admitted evidence register). |
| `LIA-Scan_AIVSS-v1.0_Verification-Report_V0.6.0_EN.pdf` | **QA Verification Report** with structural audit counts, 1,280-vector §6.6 + Table 11 proof, and SHA-256 checksums. |

### 3. Companion Python CLI Tools & Normative §9.1 JSON Export

| File | Purpose |
| --- | --- |
| `tools/export_aivss_json.py` | Extracts any filled English workbook into a **normative §9.1 JSON payload** ready for LIA Scan, Jira, DefectDojo, or GRC ingestion. |
| `tools/generate_audit_report.py` | Generates a multi-page **Executive Committee PDF Report** with domain coverage charts in one command. |
| `LIA-Scan_AIVSS-v1.0_Fictive-Example_V0.6.0_EN_export.json` | Sample normative §9.1 JSON export generated from the worked fictive dossier. |

---

## Workbook Architecture (21 Sheets in 3 Color Zones)

- **Green Zone — Active Audit & Scoring (15 sheets)**: `Home`, `Executive Summary` (1-page A4), `Dashboard` (dynamic Audit Mode + Domain/Role matrices), `Mission`, `Finding Report`, `Agentic Metrics`, `Evidence`, `Interview Prep`, `Quick Entry`, `Audit Log`, `Responses`, `Timelines`, `Actions`, `Revision Log` (`Q-104`), `Controls` (21 traffic-light coherence checks including non-prescriptive §6.6, Table 11, Table 12, and ±0.2 CVSS boundary checks).
- **Blue Zone — Guide, GRC & Reference (5 sheets)**: `Questions` (106 normalized questions across 13 domains & 10 roles), `Compliance Mapping` (EU AI Act, ISO/IEC 42001, NIST AI RMF 1.0), `AIVSS Codes` (21 normative definitions), `Lookup Tables` (Tables 11 & 12), `Linked Paths`.
- **Gray Zone — Source Traceability (1 sheet)**: `OWASP Source Text` (610-row English OWASP AIVSS v1.0 reference corpus).

### Dynamic Audit Modes (`Mission!D33`)

- **Essential Track (40 questions)**: the 40 `Blocking` questions required to scope, qualify, score, and remediate a finding.
- **Level 2 Track (53 questions)**: adds SSVC / CISA BOD 26-04 scoping (legal obligation vs non-CVE analogy) and EPSS / KEV tracking.
- **Full Track (106 questions)**: adds second-line `Quality Review` and portfolio `Governance & Tooling` controls.

---

## Running the Companion Python Tools

Prerequisites: Python 3.10+, `openpyxl`, `matplotlib`, `pymupdf` (plus Chrome or Edge installed for PDF rendering).

```bash
# 1. Export a filled workbook to normative §9.1 JSON
python tools/export_aivss_json.py LIA-Scan_AIVSS-v1.0_Fictive-Example_V0.6.0_EN.xlsx

# 2. Generate the multi-page Executive Committee PDF Report
python tools/generate_audit_report.py LIA-Scan_AIVSS-v1.0_Fictive-Example_V0.6.0_EN.xlsx
```

---

## French Edition

The French edition (`V0.6.0`) is available in the parent folder [`../README.md`](../README.md).
