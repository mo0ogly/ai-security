#!/usr/bin/env python3
"""
LIA Scan — Automated Client Executive Audit Report PDF Generator — V0.7.0 EN
Reads a filled English LIA Scan AIVSS v1.0 workbook (.xlsx) and generates a
multi-page A4 executive committee PDF report with charts, reserves, actions,
revision log, and admitted evidence register.

Usage:
    python tools/generate_audit_report.py <workbook.xlsx> [-o client_report.pdf]
"""

import argparse
import base64
import html
import io
import os
import pathlib
import subprocess
import sys

import fitz
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from export_aivss_json import extract_workbook


def fig_to_uri(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=160, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def build_domain_chart(responses):
    domains_order = [
        "Mandate", "Applicability", "Evidence", "CVSS", "LC", "CP", "AP", "RH", "ES",
        "Effect Class & Uncertainty", "Threat & Timelines", "Remediation", "Reporting"
    ]
    stats = {d: {"Substantiated": 0, "Tracked Reserve": 0, "Reasoned Exclusion": 0, "To Assess": 0} for d in domains_order}
    for r in responses:
        d = r["domain"]
        if d in stats:
            st = r["status_computed"]
            stats[d][st if st in stats[d] else "To Assess"] += 1

    labels = domains_order[::-1]
    s1 = [stats[d]["Substantiated"] for d in labels]
    s2 = [stats[d]["Tracked Reserve"] for d in labels]
    s3 = [stats[d]["Reasoned Exclusion"] for d in labels]
    s4 = [stats[d]["To Assess"] for d in labels]

    fig, ax = plt.subplots(figsize=(7.6, 4.1))
    y = range(len(labels))
    ax.barh(y, s1, color="#2E7D5B", label="Substantiated", height=0.68)
    ax.barh(y, s2, left=s1, color="#D98A1C", label="Tracked Reserve", height=0.68)
    l2 = [a + b for a, b in zip(s1, s2)]
    ax.barh(y, s3, left=l2, color="#7F8C9B", label="Reasoned Exclusion", height=0.68)
    l3 = [a + b for a, b in zip(l2, s3)]
    ax.barh(y, s4, left=l3, color="#E2E8F0", label="To Assess", height=0.68)

    ax.set_yticks(list(y))
    ax.set_yticklabels(labels, fontsize=8.4, color="#162E41", fontweight="bold")
    ax.set_xlabel("Number of Questions", fontsize=8.5, color="#526576")
    ax.set_title("Audit Coverage by Domain (13 Normalized Domains)", fontsize=10, fontweight="bold", color="#16344B", pad=10)
    ax.spines["top"].set_visible(False); ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#CBD5E1"); ax.spines["bottom"].set_color("#CBD5E1")
    ax.grid(axis="x", linestyle="--", alpha=0.4); ax.set_axisbelow(True)
    ax.legend(loc="lower right", frameon=True, facecolor="white", edgecolor="#D0DCE5", fontsize=8)
    plt.tight_layout()
    return fig_to_uri(fig)


def esc(v, default="—"):
    return default if (v is None or v == "") else html.escape(str(v))


def build_report_pdf(xlsx_path, out_pdf):
    data = extract_workbook(xlsx_path)
    m, r, met, dl, chk, prog = (
        data["mission"], data["finding_report"], data["agentic_metrics"],
        data["level2_timelines"], data["coherence_checks"], data["progress_summary"]
    )
    chart_uri = build_domain_chart(data["audit_responses"])

    cvss = r.get("cvss_score")
    aivss = r.get("aivss")
    a_min, a_max = r.get("aivss_min"), r.get("aivss_max")
    u_min, u_max = r.get("u_min"), r.get("u_max")
    eff_cl = r.get("effect_class") or "—"
    c_min, c_max = r.get("agentic_effect_class_min") or "—", r.get("agentic_effect_class_max") or "—"
    aivss_disp = f"{aivss:.1f}" if isinstance(aivss, (int, float)) else "—"
    aivss_sub = f"Range [{a_min:.1f}–{a_max:.1f}] (provisional)" if (a_min is not None and a_max is not None and a_min != a_max) else "Firm value (equal bounds)"
    u_disp = f"{u_min}" if (u_min is not None and u_min == u_max) else (f"{u_min}–{u_max}" if u_min is not None else "—")
    u_sub = "Point value" if (u_min is not None and u_min == u_max) else "Ordinal range (non-arithm.)"
    reserves = [q for q in data["audit_responses"] if q["status_computed"] == "Tracked Reserve"]

    css = """
    @page { size: A4 portrait; margin: 17mm 14mm 17mm 14mm; }
    body { font-family: 'Segoe UI', 'Calibri', Arial, sans-serif; font-size: 9pt; color: #162E41; line-height: 1.4; margin: 0; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
    .banner { background: #16344B; color: #FFF; padding: 18pt; border-radius: 4pt; margin-bottom: 13pt; }
    .kicker { color: #7EE0B5; font-size: 8.5pt; font-weight: 700; letter-spacing: 1pt; text-transform: uppercase; }
    .title { font-size: 20pt; font-weight: 700; margin: 4pt 0; }
    .sub { color: #CBD8E4; font-size: 9.8pt; }
    .kpi-grid { display: flex; gap: 8pt; margin: 10pt 0 13pt 0; }
    .kpi { flex: 1; border: 1pt solid #D0DCE5; border-top: 3.5pt solid #16344B; border-radius: 3pt; padding: 8pt 9pt; background: #FAFBFD; }
    .kpi-blue { border-top-color: #1E5B88; } .kpi-green { border-top-color: #2E7D5B; }
    .kpi-red { border-top-color: #B42318; } .kpi-purple { border-top-color: #5A4A78; }
    .kpi-lbl { font-size: 7.4pt; text-transform: uppercase; color: #526576; font-weight: 700; }
    .kpi-val { font-size: 18pt; font-weight: 700; color: #16344B; margin: 2pt 0; }
    .kpi-sub { font-size: 7.5pt; color: #526576; }
    h1 { color: #16344B; font-size: 13pt; font-weight: 700; border-bottom: 1.5pt solid #16344B; padding-bottom: 3pt; margin: 12pt 0 7pt 0; break-after: avoid; }
    h2 { color: #1E5B88; font-size: 10pt; font-weight: 700; margin: 9pt 0 4pt 0; break-after: avoid; }
    table { width: 100%; border-collapse: collapse; margin: 4pt 0 10pt 0; font-size: 8pt; }
    thead { display: table-header-group; } tr { break-inside: avoid; }
    th { background: #16344B; color: #FFF; font-weight: 700; text-align: left; padding: 4.5pt 6pt; }
    td { padding: 4.5pt 6pt; border-bottom: 0.5pt solid #D0DCE5; vertical-align: top; }
    tr.alt td { background: #F7FAFC; }
    .callout { background: #F0F5FA; border-left: 3.5pt solid #1E5B88; padding: 7pt 10pt; margin: 7pt 0 10pt 0; break-inside: avoid; }
    .callout-warn { background: #FDF6EC; border-left: 3.5pt solid #C07A1C; padding: 7pt 10pt; margin: 7pt 0 10pt 0; break-inside: avoid; }
    .pill-ok { background: #E6F4EA; color: #1B5E20; padding: 1.5pt 5pt; border-radius: 3pt; font-weight: 700; font-size: 7.5pt; display: inline-block; }
    .pill-warn { background: #FEF7E0; color: #8D5B00; padding: 1.5pt 5pt; border-radius: 3pt; font-weight: 700; font-size: 7.5pt; display: inline-block; }
    .pill-err { background: #FCE8E6; color: #A50E0E; padding: 1.5pt 5pt; border-radius: 3pt; font-weight: 700; font-size: 7.5pt; display: inline-block; }
    .pb { page-break-before: always; break-before: page; }
    .chart { text-align: center; margin: 6pt 0 10pt 0; }
    .chart img { max-width: 100%; border: 0.5pt solid #D0DCE5; border-radius: 3pt; }
    """
    pill = lambda ok, o="Consistent", b="Review": f'<span class="pill-ok">{o}</span>' if ok else f'<span class="pill-err">{b}</span>'

    met_html = "".join(
        f"<tr{' class=\"alt\"' if i%2 else ''}><td><b>{c}</b> — {esc(met.get(c,{}).get('name'))}</td>"
        f"<td style='text-align:center'>{'<span class=\"pill-warn\">X</span>' if met.get(c,{}).get('value')=='X' else '<b>'+esc(met.get(c,{}).get('value'))+'</b>'}</td>"
        f"<td>{esc(met.get(c,{}).get('evidence_id'))}</td><td>{esc(met.get(c,{}).get('rationale'))}</td><td>{esc(met.get(c,{}).get('uncertainty'))}</td></tr>"
        for i, c in enumerate(["LC", "CP", "AP", "RH", "ES"])
    )
    res_html = "".join(
        f"<tr{' class=\"alt\"' if i%2 else ''}><td><b>{esc(q['id'])}</b><br/><span style='color:#526576'>{esc(q['domain'])}</span></td>"
        f"<td>{esc(q['observation'])}</td><td>{esc(q['follow_up'])}</td><td>{esc(q['owner'])}</td><td><b>{esc(q['reassess_by'])}</b></td></tr>"
        for i, q in enumerate(reserves)
    ) or "<tr><td colspan='5'>No open tracked reserves.</td></tr>"
    act_html = "".join(
        f"<tr{' class=\"alt\"' if i%2 else ''}><td><b>{esc(a['id'])}</b></td>"
        f"<td><span class=\"{'pill-ok' if a.get('status')=='Remediated' else 'pill-warn'}\">{esc(a.get('status'))}</span></td>"
        f"<td>{esc(a['owner'])}</td><td>{esc(a['description'])}</td><td>{esc(a['due_date'])}</td>"
        f"<td>{esc(a['evidence_id'])}</td><td>{esc(a['residual_risk_limit'])}</td></tr>"
        for i, a in enumerate(data["actions"])
    )
    rev_html = "".join(
        f"<tr{' class=\"alt\"' if i%2 else ''}><td><b>{esc(rv['revision_id'])}</b></td><td>{esc(rv['date'])}</td><td>{esc(rv['trigger_event'])}</td>"
        f"<td>{esc(rv['versions'])}</td><td>{esc(rv['class_aivss'])}</td><td>{esc(rv['rationale'])}</td><td>{esc(rv['approver'])}</td></tr>"
        for i, rv in enumerate(data["revision_history"])
    )
    ev_html = "".join(
        f"<tr{' class=\"alt\"' if i%2 else ''}><td><b>{esc(e['id'])}</b></td><td>{esc(e['issuer'])}</td><td>{esc(e['collected_at'])}</td>"
        f"<td>{esc(e['proves'])}</td><td>{esc(e['does_not_prove'])}</td><td>{pill(e['admitted_computed'], 'Admitted', 'Not Admitted')}</td></tr>"
        for i, e in enumerate(data["evidences"])
    )

    doc_html = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><style>{css}</style></head><body>
    <div class="banner">
      <div class="kicker">LIA SCAN  /  EXECUTIVE COMMITTEE AUDIT REPORT — OWASP AIVSS v1.0</div>
      <div class="title">{esc(m.get('organisation'))}</div>
      <div class="sub">Engagement {esc(m.get('mission_id'))} · Finding {esc(r.get('finding_id'))} / Path {esc(r.get('path_id'))} · Reference Date: {esc(m.get('date_ref'))}</div>
    </div>
    <div class="kpi-grid">
      <div class="kpi kpi-blue"><div class="kpi-lbl">FIRST CVSS v4.0</div><div class="kpi-val">{esc(cvss)}</div><div class="kpi-sub">{esc(r.get('cvss_nomenclature'))} · E:{esc(r.get('cvss_e'))}</div></div>
      <div class="kpi kpi-green"><div class="kpi-lbl">Effect Class (§6.6)</div><div class="kpi-val">{esc(eff_cl)}</div><div class="kpi-sub">Bounds [{esc(c_min)}–{esc(c_max)}] · Prov.: {esc(r.get('provisional_class'))}</div></div>
      <div class="kpi kpi-red"><div class="kpi-lbl">AIVSS v1.0 Severity</div><div class="kpi-val">{aivss_disp}</div><div class="kpi-sub">{aivss_sub}</div></div>
      <div class="kpi kpi-purple"><div class="kpi-lbl">Ordinal U (Table 11)</div><div class="kpi-val">{u_disp}</div><div class="kpi-sub">{u_sub}</div></div>
    </div>
    <h1>1. Executive Synthesis &amp; Audited Scope</h1>
    <table>
      <tr><th style="width:24%">Field</th><th style="width:76%">Documented Record</th></tr>
      <tr><td><b>Process &amp; Decision</b></td><td>{esc(m.get('processus'))} — {esc(m.get('decision_metier'))}</td></tr>
      <tr class="alt"><td><b>System &amp; Versions</b></td><td>{esc(m.get('agent_name'))} v{esc(m.get('agent_version'))} · Model {esc(m.get('model_name'))} ({esc(m.get('model_version'))}) · Harness {esc(m.get('harness_name'))} {esc(m.get('harness_version'))} · Env: {esc(m.get('env'))}</td></tr>
      <tr><td><b>Taxonomy &amp; §3.4</b></td><td><b>{esc(r.get('risk_category'))}</b> ({esc(r.get('cve_id'), 'No CVE')}) · Goal Pursuit = <b>{esc(r.get('model_directed_goal_pursuit'))}</b>, Action Selection = <b>{esc(r.get('action_selection_or_sequencing'))}</b></td></tr>
      <tr class="alt"><td><b>Established Fact</b></td><td>{esc(r.get('fait'))}</td></tr>
      <tr><td><b>Business Impact</b></td><td>{esc(r.get('impact_metier'))}</td></tr>
      <tr class="alt"><td><b>Separate Vectors</b></td><td><b>CVSS:</b> <code>{esc(r.get('cvss_vector'))}</code><br/><b>AIVSS:</b> <code>{esc(r.get('aivss_vector'))}</code></td></tr>
      <tr><td><b>Level 2 Timelines</b></td><td>Scope: <b>{esc(dl.get('scope_bod'), 'Level 1')}</b> · BOD: {esc(dl.get('unmodified_bod_timeline'))} → AIVSS: <b>{esc(dl.get('aivss_recommended_timeline'))}</b> · Internal Due: <b>{esc(dl.get('internal_due'))}</b></td></tr>
      <tr class="alt"><td><b>Human Sign-Off</b></td><td>Assessor: {esc(r.get('assessor'))} ({esc(r.get('tool'))} {esc(r.get('tool_version'))}) · Reviewer: {esc(r.get('human_reviewer'))} ({esc(r.get('review_date'))}) · Outcome: <b>{esc(r.get('review_outcome'))}</b></td></tr>
    </table>
    <div class="callout-warn"><b>Key Reserves &amp; Limits Presented to Committee:</b><br/>{esc(r.get('review_limit'))}
    {f"<br/><b>CVSS Band-Boundary Sensitivity (±0.2):</b> adjacent AIVSS score recorded = <b>{r.get('boundary_adjacent_aivss')}</b>." if r.get('boundary_adjacent_aivss') is not None else ""}</div>

    <h1>2. Five Agentic Metrics &amp; Independent Coherence Checks</h1>
    <table><thead><tr><th style="width:19%">Metric</th><th style="width:7%">Val.</th><th style="width:9%">Evid.</th><th style="width:36%">Rationale</th><th style="width:29%">Uncertainty / Limit</th></tr></thead><tbody>{met_html}</tbody></table>
    <table><thead><tr><th>Independent Verification</th><th>Status</th><th>Independent Verification</th><th>Status</th></tr></thead><tbody>
      <tr><td>Vector ↔ 5 Metrics</td><td>{pill(chk.get('vector_matches_metrics'))}</td><td>Observed Class &amp; Bounds ↔ §6.6</td><td>{pill(chk.get('class_matches_6_6'))}</td></tr>
      <tr class="alt"><td>Ordinal U [min–max] ↔ Table 11</td><td>{pill(chk.get('u_matches_table_11'))}</td><td>AIVSS Severity ↔ Table 12</td><td>{pill(chk.get('aivss_matches_table_12'))}</td></tr>
      <tr><td>CVSS Boundary (±0.2) Documented</td><td>{pill(chk.get('boundary_documented'))}</td><td>Blocking Questions (Essential Track)</td><td><span class="pill-ok">{prog['blocking_completed']} / {prog['blocking_total']} completed</span></td></tr>
    </tbody></table>

    <div class="pb"></div>
    <h1>3. Audit Coverage by Domain &amp; Open Tracked Reserves</h1>
    <div class="chart"><img src="{chart_uri}" alt="Domain Coverage"/></div>
    <h2>Open Tracked Reserves ({len(reserves)})</h2>
    <table><thead><tr><th style="width:14%">ID / Domain</th><th style="width:31%">Observation / Gap</th><th style="width:31%">Required Follow-up</th><th style="width:13%">Owner</th><th style="width:11%">Reassess</th></tr></thead><tbody>{res_html}</tbody></table>

    <h1>4. Remediation Plan &amp; Revision History (Q-104)</h1>
    <table><thead><tr><th style="width:8%">ID</th><th style="width:12%">Status</th><th style="width:14%">Owner</th><th style="width:26%">Action &amp; Scope</th><th style="width:10%">Due Date</th><th style="width:8%">Evid.</th><th style="width:22%">Residual Risk / Limit</th></tr></thead><tbody>{act_html}</tbody></table>
    {"<h2>Dossier Revision Log (Q-104)</h2><table><thead><tr><th style='width:8%'>ID</th><th style='width:10%'>Date</th><th style='width:18%'>Trigger</th><th style='width:20%'>Versions</th><th style='width:14%'>Status / Score</th><th style='width:20%'>Rationale</th><th style='width:10%'>Approver</th></tr></thead><tbody>" + rev_html + "</tbody></table>" if rev_html else ""}

    <div class="pb"></div>
    <h1>5. Admitted Evidence Register ({prog['admitted_evidences']} / {prog['total_evidences']})</h1>
    <table><thead><tr><th style="width:8%">ID</th><th style="width:17%">Issuer</th><th style="width:10%">Collected</th><th style="width:32%">What It Proves</th><th style="width:23%">What It Does Not Prove</th><th style="width:10%">Status</th></tr></thead><tbody>{ev_html}</tbody></table>

    <h1>6. AISVS Harmonization — 5-Axis AI-BOM, Vaults &amp; Typed Crosswalk (9 Frameworks)</h1>
    <table><thead><tr><th style="width:24%">AI-BOM Axis</th><th style="width:76%">Frozen Version / State (Annex A Evidence Freshness)</th></tr></thead><tbody>
      <tr><td><b>Model</b></td><td>{esc(data.get('ai_bom', {}).get('model'))}</td></tr>
      <tr class="alt"><td><b>Retrieval &amp; Memory</b></td><td>{esc(data.get('ai_bom', {}).get('data_memory'))}</td></tr>
      <tr><td><b>Prompts &amp; Policies</b></td><td>{esc(data.get('ai_bom', {}).get('prompts_policies'))}</td></tr>
      <tr class="alt"><td><b>Tools &amp; Extensions</b></td><td>{esc(data.get('ai_bom', {}).get('tools_extensions'))}</td></tr>
      <tr><td><b>Permissions &amp; IAM</b></td><td>{esc(data.get('ai_bom', {}).get('permissions_iam'))}</td></tr>
    </tbody></table>
    <table><thead><tr><th style="width:28%">Framework (AI Slice)</th><th style="width:18%">Total Links</th><th style="width:18%">Direct Obligation</th><th style="width:18%">Impl. Evidence</th><th style="width:18%">Supporting / Partial</th></tr></thead><tbody>{"".join(f"<tr{' class=\"alt\"' if i%2 else ''}><td><b>{esc(fw)}</b></td><td>{st.get('total', 0)}</td><td>{st.get('direct_obligation', 0)}</td><td>{st.get('implementation_evidence', 0)}</td><td>{st.get('supporting_or_partial', 0)}</td></tr>" for i, (fw, st) in enumerate(data.get('compliance_crosswalk_summary', {}).items()))}</tbody></table>

    <div class="callout"><b>Governance Disclaimer:</b> This report summarizes a documented human evaluation in the LIA Scan V0.7.0 workbook based on evidence admitted as of {esc(m.get('date_ref'))}. Crosswalk scope is restricted to the AI / agentic vulnerability slice intersecting the 9 listed frameworks. Not an automated scan, legal advice, or official OWASP certification.</div>
    </body></html>"""

    tmp_html, raw_pdf = out_pdf + ".tmp.html", out_pdf + ".raw.pdf"
    with open(tmp_html, "w", encoding="utf-8") as f:
        f.write(doc_html)
    chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    if not os.path.exists(chrome): chrome = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    res = subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-sandbox", "--no-pdf-header-footer", f"--print-to-pdf={os.path.abspath(raw_pdf)}", pathlib.Path(tmp_html).resolve().as_uri()], capture_output=True, text=True, timeout=60)
    assert os.path.exists(raw_pdf) and os.path.getsize(raw_pdf) > 5000, f"PDF failed: {res.stderr}"

    pdf_doc = fitz.open(raw_pdf)
    total = len(pdf_doc)
    font_file = r"C:\Windows\Fonts\segoeui.ttf"
    use_ttf = os.path.exists(font_file)
    for i in range(total):
        pg = pdf_doc[i]; w, h = pg.rect.width, pg.rect.height
        if i > 0:
            pg.insert_text(fitz.Point(40, 26), f"LIA SCAN — OWASP AIVSS v1.0 COMMITTEE REPORT · {m.get('organisation', '')} ({m.get('mission_id', '')})", fontsize=7.3, fontname="segoe" if use_ttf else "helv", fontfile=font_file if use_ttf else None, color=(0.32, 0.40, 0.46))
            pg.draw_line(fitz.Point(40, 32), fitz.Point(w - 40, 32), color=(0.82, 0.86, 0.90), width=0.5)
        pg.draw_line(fitz.Point(40, h - 32), fitz.Point(w - 40, h - 32), color=(0.82, 0.86, 0.90), width=0.5)
        pg.insert_text(fitz.Point(40, h - 20), f"Classification: {m.get('diffusion', 'Restricted Internal')} — Documented Human Evaluation (LIA Scan V0.7.0 EN)", fontsize=7.2, fontname="segoe" if use_ttf else "helv", fontfile=font_file if use_ttf else None, color=(0.35, 0.42, 0.48))
        pg.insert_text(fitz.Point(w - 84, h - 20), f"Page {i + 1} / {total}", fontsize=7.5, fontname="segoe" if use_ttf else "helv", fontfile=font_file if use_ttf else None, color=(0.10, 0.20, 0.30))
    pdf_doc.save(out_pdf, deflate=True); pdf_doc.close()
    for p in (tmp_html, raw_pdf):
        try: os.remove(p)
        except OSError: pass
    print(f"Generated English Client Report PDF ({total} pages) -> {out_pdf}")


def main():
    parser = argparse.ArgumentParser(description="Generate an English Client Audit Report PDF from a filled LIA Scan AIVSS v1.0 EN workbook.")
    parser.add_argument("workbook", help="Path to filled Excel workbook (.xlsx)")
    parser.add_argument("-o", "--output", help="Output PDF path")
    args = parser.parse_args()
    out_pdf = args.output or (os.path.splitext(args.workbook)[0] + "_Client-Report.pdf")
    build_report_pdf(args.workbook, out_pdf)


if __name__ == "__main__":
    main()
