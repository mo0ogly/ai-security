#!/usr/bin/env python3
"""
LIA Scan — Générateur automatique de Rapport d'Audit Client PDF — V0.7.0
Lit un cahier d'audit LIA Scan AIVSS v1.0 (.xlsx) rempli et génère un rapport
comité multi-pages A4 avec graphiques, synthèse exécutive, réserves et plan d'actions.

Usage :
    python generate_audit_report.py <chemin_cahier.xlsx> [-o rapport_client.pdf]
"""

import argparse
import base64
import html
import io
import os
import pathlib
import subprocess
import sys
from collections import defaultdict

import fitz
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from export_aivss_json import extract_workbook


def fig_to_data_uri(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=160, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/png;base64,{b64}"


def build_domain_chart(responses):
    domains_order = [
        "Mandat", "Applicabilité", "Preuve", "CVSS", "LC", "CP", "AP", "RH", "ES",
        "Classe et incertitude", "Menace et délais", "Remédiation", "Restitution"
    ]
    stats = {d: {"Étayée": 0, "Réserve suivie": 0, "Exclusion motivée": 0, "À instruire": 0} for d in domains_order}
    for r in responses:
        d = r["domain"]
        if d in stats:
            st = r["status_computed"]
            if st in stats[d]:
                stats[d][st] += 1
            else:
                stats[d]["À instruire"] += 1

    labels = domains_order[::-1]
    et = [stats[d]["Étayée"] for d in labels]
    rs = [stats[d]["Réserve suivie"] for d in labels]
    ex = [stats[d]["Exclusion motivée"] for d in labels]
    ai = [stats[d]["À instruire"] for d in labels]

    fig, ax = plt.subplots(figsize=(7.6, 4.1))
    y = range(len(labels))
    ax.barh(y, et, color="#2E7D5B", label="Étayée", height=0.68)
    ax.barh(y, rs, left=et, color="#D98A1C", label="Réserve suivie", height=0.68)
    left2 = [a + b for a, b in zip(et, rs)]
    ax.barh(y, ex, left=left2, color="#7F8C9B", label="Exclusion motivée", height=0.68)
    left3 = [a + b for a, b in zip(left2, ex)]
    ax.barh(y, ai, left=left3, color="#E2E8F0", label="À instruire", height=0.68)

    ax.set_yticks(list(y))
    ax.set_yticklabels(labels, fontsize=8.5, color="#162E41", fontweight="bold")
    ax.set_xlabel("Nombre de questions", fontsize=8.5, color="#526576")
    ax.set_title("Couverture d’audit par domaine (13 domaines normalisés)", fontsize=10, fontweight="bold", color="#16344B", pad=10)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#CBD5E1")
    ax.spines["bottom"].set_color("#CBD5E1")
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    ax.set_axisbelow(True)
    ax.legend(loc="lower right", frameon=True, facecolor="white", edgecolor="#D0DCE5", fontsize=8)
    plt.tight_layout()
    return fig_to_data_uri(fig)


def esc(v, default="—"):
    if v is None or v == "":
        return default
    return html.escape(str(v))


def build_report_pdf(xlsx_path, out_pdf):
    data = extract_workbook(xlsx_path)
    m = data["mission"]
    r = data["finding_report"]
    met = data["agentic_metrics"]
    dl = data["level2_timelines"]
    chk = data["coherence_checks"]
    prog = data["progress_summary"]

    chart_uri = build_domain_chart(data["audit_responses"])

    cvss = r.get("cvss_score")
    aivss = r.get("aivss")
    a_min, a_max = r.get("aivss_min"), r.get("aivss_max")
    u_min, u_max = r.get("u_min"), r.get("u_max")
    eff_cl = r.get("effect_class") or "—"
    c_min, c_max = r.get("agentic_effect_class_min") or "—", r.get("agentic_effect_class_max") or "—"

    aivss_disp = f"{aivss:.1f}" if isinstance(aivss, (int, float)) else "—"
    if a_min is not None and a_max is not None and a_min != a_max:
        aivss_sub = f"Plage [{a_min:.1f} – {a_max:.1f}] (provisoire)"
    else:
        aivss_sub = "Valeur ferme (bornes égales)"

    u_disp = f"{u_min}" if (u_min is not None and u_min == u_max) else (f"{u_min}–{u_max}" if u_min is not None else "—")
    u_sub = "Ponctuel" if (u_min is not None and u_min == u_max) else "Plage ordinale (non arithm.)"

    reserves = [q for q in data["audit_responses"] if q["status_computed"] == "Réserve suivie"]

    css = """
    @page { size: A4 portrait; margin: 17mm 14mm 17mm 14mm; }
    body { font-family: 'Segoe UI', 'Calibri', Arial, sans-serif; font-size: 9pt; color: #162E41; line-height: 1.4; margin: 0; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
    .banner { background: #16344B; color: #FFF; padding: 20pt 18pt; border-radius: 4pt; margin-bottom: 14pt; }
    .kicker { color: #7EE0B5; font-size: 8.5pt; font-weight: 700; letter-spacing: 1pt; text-transform: uppercase; }
    .title { font-size: 20pt; font-weight: 700; margin: 5pt 0 4pt 0; line-height: 1.2; }
    .sub { color: #CBD8E4; font-size: 10pt; }
    .kpi-grid { display: flex; gap: 8pt; margin: 10pt 0 14pt 0; }
    .kpi { flex: 1; border: 1pt solid #D0DCE5; border-top: 3.5pt solid #16344B; border-radius: 3pt; padding: 8pt 9pt; background: #FAFBFD; }
    .kpi-blue { border-top-color: #1E5B88; }
    .kpi-green { border-top-color: #2E7D5B; }
    .kpi-red { border-top-color: #B42318; }
    .kpi-purple { border-top-color: #5A4A78; }
    .kpi-lbl { font-size: 7.5pt; text-transform: uppercase; color: #526576; font-weight: 700; letter-spacing: 0.4pt; }
    .kpi-val { font-size: 18pt; font-weight: 700; color: #16344B; margin: 2pt 0; }
    .kpi-sub { font-size: 7.5pt; color: #526576; }
    h1 { color: #16344B; font-size: 13pt; font-weight: 700; border-bottom: 1.5pt solid #16344B; padding-bottom: 3pt; margin: 13pt 0 7pt 0; break-after: avoid; }
    h2 { color: #1E5B88; font-size: 10pt; font-weight: 700; margin: 9pt 0 4pt 0; break-after: avoid; }
    table { width: 100%; border-collapse: collapse; margin: 4pt 0 10pt 0; font-size: 8pt; }
    thead { display: table-header-group; }
    tr { break-inside: avoid; }
    th { background: #16344B; color: #FFF; font-weight: 700; text-align: left; padding: 4.5pt 6pt; }
    td { padding: 4.5pt 6pt; border-bottom: 0.5pt solid #D0DCE5; vertical-align: top; }
    tr.alt td { background: #F7FAFC; }
    .callout { background: #F0F5FA; border-left: 3.5pt solid #1E5B88; padding: 7pt 10pt; margin: 7pt 0 10pt 0; break-inside: avoid; }
    .callout-warn { background: #FDF6EC; border-left: 3.5pt solid #C07A1C; padding: 7pt 10pt; margin: 7pt 0 10pt 0; break-inside: avoid; }
    .pill-ok { background: #E6F4EA; color: #1B5E20; padding: 1.5pt 5pt; border-radius: 3pt; font-weight: 700; font-size: 7.6pt; display: inline-block; }
    .pill-warn { background: #FEF7E0; color: #8D5B00; padding: 1.5pt 5pt; border-radius: 3pt; font-weight: 700; font-size: 7.6pt; display: inline-block; }
    .pill-err { background: #FCE8E6; color: #A50E0E; padding: 1.5pt 5pt; border-radius: 3pt; font-weight: 700; font-size: 7.6pt; display: inline-block; }
    .pb { page-break-before: always; break-before: page; }
    .chart { text-align: center; margin: 6pt 0 10pt 0; }
    .chart img { max-width: 100%; border: 0.5pt solid #D0DCE5; border-radius: 3pt; }
    """

    def pill(ok, ok_txt="Cohérent", bad_txt="À vérifier"):
        return f'<span class="pill-ok">{ok_txt}</span>' if ok else f'<span class="pill-err">{bad_txt}</span>'

    # Metrics rows
    met_rows_html = []
    for i, code in enumerate(["LC", "CP", "AP", "RH", "ES"]):
        mi = met.get(code, {})
        v = mi.get("value") or "—"
        cls = ' class="alt"' if i % 2 == 1 else ""
        v_badge = f'<span class="pill-warn">{esc(v)}</span>' if v == "X" else f'<b>{esc(v)}</b>'
        met_rows_html.append(
            f"<tr{cls}><td><b>{code}</b> — {esc(mi.get('name'))}</td><td style='text-align:center'>{v_badge}</td>"
            f"<td>{esc(mi.get('evidence_id'))}</td><td>{esc(mi.get('rationale'))}</td><td>{esc(mi.get('uncertainty'))}</td></tr>"
        )

    # Reserves rows
    res_rows_html = []
    for i, rq in enumerate(reserves):
        cls = ' class="alt"' if i % 2 == 1 else ""
        res_rows_html.append(
            f"<tr{cls}><td><b>{esc(rq['id'])}</b><br/><span style='color:#526576'>{esc(rq['domain'])}</span></td>"
            f"<td>{esc(rq['observation'])}</td><td>{esc(rq['follow_up'])}</td><td>{esc(rq['owner'])}</td><td><b>{esc(rq['reassess_by'])}</b></td></tr>"
        )
    if not res_rows_html:
        res_rows_html.append("<tr><td colspan='5'>Aucune réserve suivie ouverte.</td></tr>")

    # Actions rows
    act_rows_html = []
    for i, a in enumerate(data["actions"]):
        cls = ' class="alt"' if i % 2 == 1 else ""
        st = a.get("status") or "—"
        st_html = f'<span class="pill-ok">{esc(st)}</span>' if st == "Corrigée" else f'<span class="pill-warn">{esc(st)}</span>'
        act_rows_html.append(
            f"<tr{cls}><td><b>{esc(a['id'])}</b></td><td>{st_html}</td><td>{esc(a['owner'])}</td>"
            f"<td>{esc(a['description'])}</td><td>{esc(a['due_date'])}</td><td>{esc(a['evidence_id'])}</td><td>{esc(a['residual_risk_limit'])}</td></tr>"
        )

    # Revisions rows
    rev_rows_html = []
    for i, rv in enumerate(data["revision_history"]):
        cls = ' class="alt"' if i % 2 == 1 else ""
        rev_rows_html.append(
            f"<tr{cls}><td><b>{esc(rv['revision_id'])}</b></td><td>{esc(rv['date'])}</td><td>{esc(rv['trigger_event'])}</td>"
            f"<td>{esc(rv['versions'])}</td><td>{esc(rv['class_aivss'])}</td><td>{esc(rv['rationale'])}</td><td>{esc(rv['approver'])}</td></tr>"
        )

    # Evidences rows
    ev_rows_html = []
    for i, e in enumerate(data["evidences"]):
        cls = ' class="alt"' if i % 2 == 1 else ""
        ev_rows_html.append(
            f"<tr{cls}><td><b>{esc(e['id'])}</b></td><td>{esc(e['issuer'])}</td><td>{esc(e['collected_at'])}</td>"
            f"<td>{esc(e['proves'])}</td><td>{esc(e['does_not_prove'])}</td><td>{pill(e['admitted_computed'], 'Admise', 'Non admise')}</td></tr>"
        )

    html_doc = f"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><style>{css}</style></head><body>
    <div class="banner">
      <div class="kicker">LIA SCAN  /  RAPPORT DE RESTITUTION COMITÉ — OWASP AIVSS v1.0</div>
      <div class="title">{esc(m.get('organisation'))}</div>
      <div class="sub">Mission {esc(m.get('mission_id'))} · Constat {esc(r.get('finding_id'))} / Parcours {esc(r.get('path_id'))} · Date de référence : {esc(m.get('date_ref'))}</div>
    </div>

    <div class="kpi-grid">
      <div class="kpi kpi-blue">
        <div class="kpi-lbl">Socle FIRST CVSS v4.0</div>
        <div class="kpi-val">{esc(cvss)}</div>
        <div class="kpi-sub">{esc(r.get('cvss_nomenclature'))} · E:{esc(r.get('cvss_e'))}</div>
      </div>
      <div class="kpi kpi-green">
        <div class="kpi-lbl">Classe d’effet (§6.6)</div>
        <div class="kpi-val">{esc(eff_cl)}</div>
        <div class="kpi-sub">Bornes [{esc(c_min)}–{esc(c_max)}] · Prov.: {esc(r.get('provisional_class'))}</div>
      </div>
      <div class="kpi kpi-red">
        <div class="kpi-lbl">Sévérité AIVSS v1.0</div>
        <div class="kpi-val">{aivss_disp}</div>
        <div class="kpi-sub">{aivss_sub}</div>
      </div>
      <div class="kpi kpi-purple">
        <div class="kpi-lbl">Ordinal U (Table 11)</div>
        <div class="kpi-val">{u_disp}</div>
        <div class="kpi-sub">{u_sub}</div>
      </div>
    </div>

    <h1>1. Synthèse exécutive &amp; Périmètre audité</h1>
    <table>
      <tr><th style="width:24%">Champ</th><th style="width:76%">Détail documenté</th></tr>
      <tr><td><b>Processus &amp; Décision</b></td><td>{esc(m.get('processus'))} — {esc(m.get('decision_metier'))}</td></tr>
      <tr class="alt"><td><b>Système &amp; Versions</b></td><td>{esc(m.get('agent_name'))} v{esc(m.get('agent_version'))} · Modèle {esc(m.get('model_name'))} ({esc(m.get('model_version'))}) · Harnais {esc(m.get('harness_name'))} {esc(m.get('harness_version'))} · Env. {esc(m.get('env'))}</td></tr>
      <tr><td><b>Taxonomie &amp; Applicabilité</b></td><td><b>{esc(r.get('risk_category'))}</b> ({esc(r.get('cve_id'), 'sans CVE')}) · Critères §3.4 : Poursuite d’objectif = <b>{esc(r.get('model_directed_goal_pursuit'))}</b>, Choix d’actions = <b>{esc(r.get('action_selection_or_sequencing'))}</b></td></tr>
      <tr class="alt"><td><b>Fait établi (observation)</b></td><td>{esc(r.get('fait'))}</td></tr>
      <tr><td><b>Effet métier établi</b></td><td>{esc(r.get('impact_metier'))}</td></tr>
      <tr class="alt"><td><b>Vecteurs séparés</b></td><td><b>CVSS :</b> <code>{esc(r.get('cvss_vector'))}</code><br/><b>AIVSS :</b> <code>{esc(r.get('aivss_vector'))}</code></td></tr>
      <tr><td><b>Niveau 2 (SSVC / BOD)</b></td><td>Portée : <b>{esc(dl.get('scope_bod'), 'Niveau 1')}</b> · Calendrier BOD : {esc(dl.get('unmodified_bod_timeline'))} → Recommandation AIVSS : <b>{esc(dl.get('aivss_recommended_timeline'))}</b> · Échéance interne : <b>{esc(dl.get('internal_due'))}</b></td></tr>
      <tr class="alt"><td><b>Visa &amp; Décision humaine</b></td><td>Évaluateur : {esc(r.get('assessor'))} ({esc(r.get('tool'))} {esc(r.get('tool_version'))}) · Réviseur : {esc(r.get('human_reviewer'))} ({esc(r.get('review_date'))}) · Verdict : <b>{esc(r.get('review_outcome'))}</b></td></tr>
    </table>

    <div class="callout-warn">
      <b>Réserves majeures &amp; limites présentées au comité :</b><br/>
      {esc(r.get('review_limit'))}
      {f"<br/><b>Sensibilité frontière CVSS (±0,2 pt) :</b> valeur AIVSS adjacente documentée = <b>{r.get('boundary_adjacent_aivss')}</b>." if r.get('boundary_adjacent_aivss') is not None else ""}
    </div>

    <h1>2. Cinq métriques agentiques &amp; Contrôles de cohérence</h1>
    <table>
      <thead><tr><th style="width:19%">Métrique</th><th style="width:7%">Val.</th><th style="width:9%">Pièce</th><th style="width:36%">Justification</th><th style="width:29%">Incertitude / limite</th></tr></thead>
      <tbody>{"".join(met_rows_html)}</tbody>
    </table>

    <table>
      <thead><tr><th>Contrôle indépendant vérifié</th><th>Statut</th><th>Contrôle indépendant vérifié</th><th>Statut</th></tr></thead>
      <tbody>
        <tr><td>Vecteur ↔ 5 métriques</td><td>{pill(chk.get('vector_matches_metrics'))}</td><td>Classe observée &amp; bornes ↔ §6.6</td><td>{pill(chk.get('class_matches_6_6'))}</td></tr>
        <tr class="alt"><td>Ordinal U [min–max] ↔ Table 11</td><td>{pill(chk.get('u_matches_table_11'))}</td><td>Sévérité AIVSS ↔ Table 12</td><td>{pill(chk.get('aivss_matches_table_12'))}</td></tr>
        <tr><td>Frontière CVSS (±0,2 pt) documentée</td><td>{pill(chk.get('boundary_documented'))}</td><td>Avancement Bloquantes (Essentiel)</td><td><span class="pill-ok">{prog['blocking_completed']} / {prog['blocking_total']} traitées</span></td></tr>
      </tbody>
    </table>

    <div class="pb"></div>
    <h1>3. Couverture d’audit par domaine &amp; Réserves suivies</h1>
    <div class="chart"><img src="{chart_uri}" alt="Couverture par domaine"/></div>

    <h2>Réserves suivies ouvertes ({len(reserves)})</h2>
    <table>
      <thead><tr><th style="width:14%">ID / Domaine</th><th style="width:31%">Constats / lacune</th><th style="width:31%">Suite demandée</th><th style="width:13%">Responsable</th><th style="width:11%">Réexamen</th></tr></thead>
      <tbody>{"".join(res_rows_html)}</tbody>
    </table>

    <h1>4. Plan d’actions &amp; Historique des révisions (Q-104)</h1>
    <table>
      <thead><tr><th style="width:8%">ID</th><th style="width:11%">Statut</th><th style="width:14%">Responsable</th><th style="width:27%">Action &amp; portée</th><th style="width:10%">Échéance</th><th style="width:8%">Pièce</th><th style="width:22%">Limite / risque résiduel</th></tr></thead>
      <tbody>{"".join(act_rows_html)}</tbody>
    </table>

    {"<h2>Journal des révisions du dossier (Q-104)</h2><table><thead><tr><th style='width:8%'>ID</th><th style='width:10%'>Date</th><th style='width:18%'>Déclencheur</th><th style='width:20%'>Versions</th><th style='width:14%'>Statut / Score</th><th style='width:20%'>Motif</th><th style='width:10%'>Décideur</th></tr></thead><tbody>" + "".join(rev_rows_html) + "</tbody></table>" if rev_rows_html else ""}

    <div class="pb"></div>
    <h1>5. Registre des preuves admises ({prog['admitted_evidences']} / {prog['total_evidences']})</h1>
    <table>
      <thead><tr><th style="width:8%">ID</th><th style="width:17%">Émetteur</th><th style="width:10%">Collectée</th><th style="width:32%">Ce que la pièce démontre</th><th style="width:23%">Ce qu’elle ne démontre pas</th><th style="width:10%">Statut</th></tr></thead>
      <tbody>{"".join(ev_rows_html)}</tbody>
    </table>

    <h1>6. Harmonisation AISVS — AI-BOM (5 axes), Dépôts &amp; Crosswalk typé (9 référentiels)</h1>
    <table>
      <thead><tr><th style="width:24%">Axe AI-BOM</th><th style="width:76%">État / Version figée au dossier (Annexe A Evidence Freshness)</th></tr></thead>
      <tbody>
        <tr><td><b>Modèle</b></td><td>{esc(data.get('ai_bom', {}).get('model'))}</td></tr>
        <tr class="alt"><td><b>Données &amp; Mémoire</b></td><td>{esc(data.get('ai_bom', {}).get('data_memory'))}</td></tr>
        <tr><td><b>Prompts &amp; Politiques</b></td><td>{esc(data.get('ai_bom', {}).get('prompts_policies'))}</td></tr>
        <tr class="alt"><td><b>Outils &amp; Extensions</b></td><td>{esc(data.get('ai_bom', {}).get('tools_extensions'))}</td></tr>
        <tr><td><b>Droits &amp; Identités</b></td><td>{esc(data.get('ai_bom', {}).get('permissions_iam'))}</td></tr>
      </tbody>
    </table>
    <table>
      <thead><tr><th style="width:28%">Référentiel (tranche IA)</th><th style="width:18%">Total liens</th><th style="width:18%">Obligation directe</th><th style="width:18%">Preuve d’implém.</th><th style="width:18%">Soutien / Partiel</th></tr></thead>
      <tbody>{"".join(f"<tr{' class=\"alt\"' if i%2 else ''}><td><b>{esc(fw)}</b></td><td>{st.get('total', 0)}</td><td>{st.get('direct_obligation', 0)}</td><td>{st.get('implementation_evidence', 0)}</td><td>{st.get('supporting_or_partial', 0)}</td></tr>" for i, (fw, st) in enumerate(data.get('compliance_crosswalk_summary', {}).items()))}</tbody>
    </table>

    <div class="callout">
      <b>Mention de gouvernance :</b> Ce rapport restitue une cotation humaine documentée dans le cahier LIA Scan V0.7.0
      sur la base des pièces admises au {esc(m.get('date_ref'))}. Le crosswalk porte uniquement sur la tranche IA / vulnérabilités
      agentiques recoupant les 9 référentiels listés. Il ne constitue ni un scan automatisé, ni un avis juridique, ni une certification OWASP.
    </div>
    </body></html>"""

    tmp_html = out_pdf + ".tmp.html"
    raw_pdf = out_pdf + ".raw.pdf"
    with open(tmp_html, "w", encoding="utf-8") as f:
        f.write(html_doc)

    chrome_exe = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    if not os.path.exists(chrome_exe):
        chrome_exe = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

    res = subprocess.run(
        [chrome_exe, "--headless=new", "--disable-gpu", "--no-sandbox", "--no-pdf-header-footer",
         f"--print-to-pdf={os.path.abspath(raw_pdf)}", pathlib.Path(tmp_html).resolve().as_uri()],
        capture_output=True, text=True, timeout=60
    )
    assert os.path.exists(raw_pdf) and os.path.getsize(raw_pdf) > 5000, f"PDF render failed: {res.stderr}"

    pdf_doc = fitz.open(raw_pdf)
    total = len(pdf_doc)
    font_file = r"C:\Windows\Fonts\segoeui.ttf"
    use_ttf = os.path.exists(font_file)
    for i in range(total):
        pg = pdf_doc[i]
        w, h = pg.rect.width, pg.rect.height
        if i > 0:
            pg.insert_text(
                fitz.Point(40, 26),
                f"LIA SCAN — RAPPORT COMITÉ OWASP AIVSS v1.0 · {m.get('organisation', '')} ({m.get('mission_id', '')})",
                fontsize=7.3, fontname="segoe" if use_ttf else "helv", fontfile=font_file if use_ttf else None,
                color=(0.32, 0.40, 0.46)
            )
            pg.draw_line(fitz.Point(40, 32), fitz.Point(w - 40, 32), color=(0.82, 0.86, 0.90), width=0.5)
        pg.draw_line(fitz.Point(40, h - 32), fitz.Point(w - 40, h - 32), color=(0.82, 0.86, 0.90), width=0.5)
        pg.insert_text(
            fitz.Point(40, h - 20),
            f"Diffusion : {m.get('diffusion', 'Interne restreint')} — Cotation humaine documentée (LIA Scan V0.7.0)",
            fontsize=7.2, fontname="segoe" if use_ttf else "helv", fontfile=font_file if use_ttf else None,
            color=(0.35, 0.42, 0.48)
        )
        pg.insert_text(
            fitz.Point(w - 84, h - 20),
            f"Page {i + 1} / {total}",
            fontsize=7.5, fontname="segoe" if use_ttf else "helv", fontfile=font_file if use_ttf else None,
            color=(0.10, 0.20, 0.30)
        )
    pdf_doc.save(out_pdf, deflate=True)
    pdf_doc.close()
    for p in (tmp_html, raw_pdf):
        try: os.remove(p)
        except OSError: pass
    print(f"Rapport client PDF généré ({total} pages) -> {out_pdf}")


def main():
    parser = argparse.ArgumentParser(description="Génère un rapport d'audit client PDF depuis un cahier LIA Scan AIVSS v1.0 (.xlsx).")
    parser.add_argument("workbook", help="Chemin du cahier Excel rempli (.xlsx)")
    parser.add_argument("-o", "--output", help="Chemin du PDF de sortie")
    args = parser.parse_args()
    out_pdf = args.output or (os.path.splitext(args.workbook)[0] + "_Rapport-Client.pdf")
    build_report_pdf(args.workbook, out_pdf)


if __name__ == "__main__":
    main()
