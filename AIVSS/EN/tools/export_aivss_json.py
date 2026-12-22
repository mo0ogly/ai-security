#!/usr/bin/env python3
"""
LIA Scan — OWASP AIVSS v1.0 Normative JSON Exporter (§9.1) — V0.7.0 EN
Reads a filled English LIA Scan AIVSS v1.0 Excel workbook (.xlsx) and exports
a structured JSON payload ready for LIA Scan, Jira, DefectDojo, or GRC ingestion.

Usage:
    python tools/export_aivss_json.py <workbook.xlsx> [-o output.json]
"""

import argparse
import datetime
import json
import os
import openpyxl


def fmt_val(v):
    if isinstance(v, datetime.datetime):
        if v.hour == 0 and v.minute == 0 and v.second == 0:
            return v.date().isoformat()
        return v.isoformat()
    if isinstance(v, datetime.date):
        return v.isoformat()
    if isinstance(v, str):
        s = v.strip()
        return s if s != "" else None
    return v


def read_kv_sheet(ws, start_row, end_row, key_col=7, val_col=4):
    data = {}
    for r in range(start_row, end_row + 1):
        k = ws.cell(r, key_col).value
        if k:
            data[str(k).strip()] = fmt_val(ws.cell(r, val_col).value)
    return data


def compute_independent_checks(metrics_dict, rapport):
    lc = metrics_dict.get("LC", {}).get("value")
    cp = metrics_dict.get("CP", {}).get("value")
    ap = metrics_dict.get("AP", {}).get("value")
    rh = metrics_dict.get("RH", {}).get("value")
    es = metrics_dict.get("ES", {}).get("value")

    def ladder_complete(a, b, c, d):
        if c == "L" or (a in ("D", "I") and b == "C") or (a in ("D", "I") and d == "D"):
            return "A2"
        if a in ("D", "I") or b in ("S", "C") or c == "C" or d == "D":
            return "A1"
        return "A0"

    def ladder_obs(a, b, c, d):
        if c == "L" or (a in ("D", "I") and b == "C") or (a in ("D", "I") and d == "D"):
            return "A2"
        if a in ("D", "I") or b in ("S", "C") or c == "C" or d == "D":
            return "A1"
        if "X" in (a, b, c, d):
            return "AX"
        return "A0"

    def table_u(cl, r_val, e_val):
        idx = {"N": 0, "M": 1, "W": 2}[e_val]
        if cl == "A0": return [0, 1, 2][idx]
        if cl == "A1": return [3, 5, 6][idx]
        if cl == "A2" and r_val != "D": return [7, 8, 9][idx]
        return [8, 9, 10][idx]

    def table_aivss(cvss, cl):
        if cvss == 0: return 0.0
        if cl == "A0": return round(float(cvss), 1)
        if cl == "A1":
            cell = 5.5 if cvss < 4.0 else (7.5 if cvss < 7.0 else (8.7 if cvss < 9.0 else 9.7))
            return round(max(float(cvss), cell), 1)
        cell = 7.1 if cvss < 4.0 else (8.9 if cvss < 7.0 else (9.5 if cvss < 9.0 else 10.0))
        return round(max(float(cvss), cell), 1)

    checks = {}
    if all(v for v in [lc, cp, ap, rh, es]):
        exp_obs = ladder_obs(lc, cp, ap, rh)
        exp_cmin = ladder_complete("N" if lc == "X" else lc, "N" if cp == "X" else cp, "N" if ap == "X" else ap, "N" if rh == "X" else rh)
        exp_cmax = ladder_complete("D" if lc == "X" else lc, "C" if cp == "X" else cp, "L" if ap == "X" else ap, "D" if rh == "X" else rh)
        exp_umin = table_u(exp_cmin, "N" if rh == "X" else rh, "N" if es == "X" else es)
        exp_umax = table_u(exp_cmax, "D" if rh == "X" else rh, "W" if es == "X" else es)

        checks["vector_matches_metrics"] = (
            rapport.get("aivss_vector") == f"AIVSS:1.0/LC:{lc}/CP:{cp}/AP:{ap}/RH:{rh}/ES:{es}"
        )
        checks["class_matches_6_6"] = (
            rapport.get("effect_class") == exp_obs
            and rapport.get("agentic_effect_class_min") == exp_cmin
            and rapport.get("agentic_effect_class_max") == exp_cmax
        )
        checks["u_matches_table_11"] = (
            rapport.get("u_min") == exp_umin and rapport.get("u_max") == exp_umax
        )
        checks["active_a1_factors"] = sum([
            1 if lc in ("D", "I") else 0,
            1 if cp in ("S", "C") else 0,
            1 if ap == "C" else 0,
            1 if rh == "D" else 0,
        ])
        cvss = rapport.get("cvss_score")
        if isinstance(cvss, (int, float)):
            exp_amin = table_aivss(cvss, exp_cmin)
            exp_amax = table_aivss(cvss, exp_cmax)
            checks["aivss_matches_table_12"] = (
                rapport.get("aivss_min") is not None
                and abs(float(rapport["aivss_min"]) - exp_amin) < 0.05
                and rapport.get("aivss_max") is not None
                and abs(float(rapport["aivss_max"]) - exp_amax) < 0.05
            )
            near_boundary = any(abs(float(cvss) - b) <= 0.20001 for b in (0.0, 4.0, 7.0, 9.0))
            checks["cvss_near_boundary"] = near_boundary
            checks["boundary_documented"] = (not near_boundary) or (rapport.get("boundary_adjacent_aivss") is not None)
    return checks


def extract_workbook(xlsx_path):
    wb = openpyxl.load_workbook(xlsx_path, data_only=False)

    mission = read_kv_sheet(wb["Mission"], 7, wb["Mission"].max_row)
    rapport = read_kv_sheet(wb["Finding Report"], 7, wb["Finding Report"].max_row)
    timelines = read_kv_sheet(wb["Timelines"], 7, wb["Timelines"].max_row)

    ws_met = wb["Agentic Metrics"]
    metrics = {}
    for r in range(7, 12):
        code = fmt_val(ws_met.cell(r, 2).value)
        if code:
            metrics[code] = {
                "name": fmt_val(ws_met.cell(r, 3).value),
                "value": fmt_val(ws_met.cell(r, 4).value),
                "evidence_id": fmt_val(ws_met.cell(r, 6).value),
                "rationale": fmt_val(ws_met.cell(r, 7).value),
                "uncertainty": fmt_val(ws_met.cell(r, 8).value),
                "assessor": fmt_val(ws_met.cell(r, 9).value),
                "review_date": fmt_val(ws_met.cell(r, 10).value),
            }

    ws_ev = wb["Evidence"]
    mission_date = wb["Mission"].cell(18, 4).value
    evidences = []
    admitted_ids = set()
    for r in range(7, ws_ev.max_row + 1):
        eid = fmt_val(ws_ev.cell(r, 2).value)
        if not eid:
            continue
        col_date = ws_ev.cell(r, 5).value
        exp_date = ws_ev.cell(r, 13).value
        dec = fmt_val(ws_ev.cell(r, 11).value)
        val_by = fmt_val(ws_ev.cell(r, 12).value)
        req_fields = [ws_ev.cell(r, c).value for c in (3, 4, 5, 6, 7, 8, 9, 10, 14)]
        complete = all(x not in (None, "") for x in req_fields)
        not_expired = (exp_date is None) or (mission_date is None) or (exp_date >= mission_date)
        contemp = (col_date is None) or (mission_date is None) or (col_date <= mission_date)
        retro_ok = all(ws_ev.cell(r, c).value not in (None, "") for c in (16, 17, 18, 19))
        admitted = complete and not_expired and dec == "Admitted" and bool(val_by) and (contemp or retro_ok)
        if admitted:
            admitted_ids.add(eid)
        evidences.append({
            "id": eid, "reference": fmt_val(ws_ev.cell(r, 3).value), "issuer": fmt_val(ws_ev.cell(r, 4).value),
            "collected_at": fmt_val(col_date), "version_hash": fmt_val(ws_ev.cell(r, 6).value),
            "scope": fmt_val(ws_ev.cell(r, 7).value), "proves": fmt_val(ws_ev.cell(r, 8).value),
            "does_not_prove": fmt_val(ws_ev.cell(r, 9).value), "access_level": fmt_val(ws_ev.cell(r, 10).value),
            "decision": dec, "validated_by": val_by, "expires_at": fmt_val(exp_date),
            "immutable_ref": fmt_val(ws_ev.cell(r, 14).value), "admitted_computed": admitted,
        })

    ws_act = wb["Actions"]
    actions = []
    for r in range(7, ws_act.max_row + 1):
        aid = fmt_val(ws_act.cell(r, 2).value)
        if not aid:
            continue
        actions.append({
            "id": aid, "path_id": fmt_val(ws_act.cell(r, 3).value), "owner": fmt_val(ws_act.cell(r, 4).value),
            "description": fmt_val(ws_act.cell(r, 5).value), "acceptance_criteria": fmt_val(ws_act.cell(r, 6).value),
            "due_date": fmt_val(ws_act.cell(r, 7).value), "status": fmt_val(ws_act.cell(r, 8).value),
            "evidence_id": fmt_val(ws_act.cell(r, 9).value), "approver": fmt_val(ws_act.cell(r, 10).value),
            "decision_date": fmt_val(ws_act.cell(r, 11).value), "residual_risk_limit": fmt_val(ws_act.cell(r, 12).value),
            "reassess_by": fmt_val(ws_act.cell(r, 13).value),
        })

    revisions = []
    if "Revision Log" in wb.sheetnames:
        ws_rev = wb["Revision Log"]
        for r in range(7, ws_rev.max_row + 1):
            rid = fmt_val(ws_rev.cell(r, 2).value)
            if not rid:
                continue
            revisions.append({
                "revision_id": rid, "date": fmt_val(ws_rev.cell(r, 3).value),
                "trigger_event": fmt_val(ws_rev.cell(r, 4).value), "versions": fmt_val(ws_rev.cell(r, 5).value),
                "cvss_score": fmt_val(ws_rev.cell(r, 6).value), "aivss_vector": fmt_val(ws_rev.cell(r, 7).value),
                "class_aivss": fmt_val(ws_rev.cell(r, 8).value), "rationale": fmt_val(ws_rev.cell(r, 9).value),
                "evidence_id": fmt_val(ws_rev.cell(r, 10).value), "approver": fmt_val(ws_rev.cell(r, 11).value),
            })

    ws_q = wb["Questions"]
    ws_log = wb["Audit Log"]
    responses = []
    for idx in range(106):
        qr = 7 + idx
        r0 = 8 + 14 * idx
        dec = fmt_val(ws_log.cell(r0 + 2, 3).value)
        ev_id = fmt_val(ws_log.cell(r0 + 3, 3).value)
        obs = fmt_val(ws_log.cell(r0 + 4, 3).value)
        owner = fmt_val(ws_log.cell(r0 + 5, 3).value)
        rev = fmt_val(ws_log.cell(r0 + 6, 3).value)
        dt = ws_log.cell(r0 + 7, 3).value
        fol = fmt_val(ws_log.cell(r0 + 8, 3).value)
        reex = ws_log.cell(r0 + 9, 3).value

        if not dec or dec == "To Assess":
            st = "To Assess"
        elif not all([obs, owner, rev, dt]):
            st = "Missing rationale/visa"
        elif dec == "Substantiated":
            st = "Substantiated" if (ev_id in admitted_ids) else "Evidence not admitted"
        elif dec == "Reserve":
            st = "Tracked Reserve" if (fol and reex and reex >= dt) else "Missing follow-up/date"
        elif dec == "Not Applicable":
            st = "Reasoned Exclusion"
        else:
            st = "Invalid decision"

        responses.append({
            "id": f"Q-{idx+1:03d}", "domain": fmt_val(ws_q.cell(qr, 3).value), "role": fmt_val(ws_q.cell(qr, 8).value),
            "profile": fmt_val(ws_q.cell(qr, 12).value), "priority": fmt_val(ws_q.cell(qr, 13).value),
            "question": fmt_val(ws_q.cell(qr, 4).value), "decision": dec or "To Assess", "status_computed": st,
            "evidence_id": ev_id, "observation": obs, "owner": owner, "reviewer": rev,
            "decision_date": fmt_val(dt), "follow_up": fol, "reassess_by": fmt_val(reex),
        })

    checks = compute_independent_checks(metrics, rapport)
    status_counts = {s: sum(1 for r in responses if r["status_computed"] == s)
                     for s in ("Substantiated", "Tracked Reserve", "Reasoned Exclusion", "To Assess")}
    bloq_total = sum(1 for r in responses if r["priority"] == "Blocking")
    bloq_done = sum(1 for r in responses if r["priority"] == "Blocking" and r["status_computed"] in ("Substantiated", "Tracked Reserve", "Reasoned Exclusion"))


    # V0.7.0 AISVS-harmonized additions: AI-BOM, Repositories, Evidence Type/Nature/Freshness, Evidence Links & Crosswalk
    ai_bom = {k: mission.get(k) for k in ("aibom_model", "aibom_retrieval", "aibom_prompts", "aibom_tools", "aibom_permissions")}
    repositories = []
    if "Repositories" in wb.sheetnames:
        ws_rp = wb["Repositories"]
        for r_i in range(7, ws_rp.max_row + 1):
            rid = fmt_val(ws_rp.cell(r_i, 2).value)
            if not rid: continue
            repositories.append({
                "id": rid, "name": fmt_val(ws_rp.cell(r_i, 3).value), "type": fmt_val(ws_rp.cell(r_i, 4).value),
                "location": fmt_val(ws_rp.cell(r_i, 5).value), "owner": fmt_val(ws_rp.cell(r_i, 6).value),
                "access_control": fmt_val(ws_rp.cell(r_i, 7).value), "retention": fmt_val(ws_rp.cell(r_i, 8).value),
                "last_review": fmt_val(ws_rp.cell(r_i, 9).value), "status": fmt_val(ws_rp.cell(r_i, 10).value),
            })

    ws_ev_v7 = wb["Evidence"]
    for ev_obj in evidences:
        for r_i in range(7, ws_ev_v7.max_row + 1):
            if fmt_val(ws_ev_v7.cell(r_i, 2).value) == ev_obj["id"]:
                ev_obj["evidence_type"] = fmt_val(ws_ev_v7.cell(r_i, 21).value) if ws_ev_v7.max_column >= 21 else None
                ev_obj["repository_id"] = fmt_val(ws_ev_v7.cell(r_i, 22).value) if ws_ev_v7.max_column >= 22 else None
                ev_obj["evidence_nature"] = fmt_val(ws_ev_v7.cell(r_i, 23).value) if ws_ev_v7.max_column >= 23 else None
                break

    evidence_links = []
    if "Evidence Links" in wb.sheetnames:
        ws_lk = wb["Evidence Links"]
        for r_i in range(7, ws_lk.max_row + 1):
            c2 = fmt_val(ws_lk.cell(r_i, 2).value)
            if not c2: continue
            if True:
                evidence_links.append({
                    "question_id": c2, "evidence_id": fmt_val(ws_lk.cell(r_i, 3).value),
                    "coverage_type": fmt_val(ws_lk.cell(r_i, 4).value), "validation_status": fmt_val(ws_lk.cell(r_i, 5).value),
                    "auditor": fmt_val(ws_lk.cell(r_i, 6).value), "validation_date": fmt_val(ws_lk.cell(r_i, 7).value),
                    "notes": fmt_val(ws_lk.cell(r_i, 10).value),
                })
            else:
                evidence_links.append({
                    "link_id": c2, "object_type": fmt_val(ws_lk.cell(r_i, 3).value),
                    "object_id": fmt_val(ws_lk.cell(r_i, 4).value), "evidence_id": fmt_val(ws_lk.cell(r_i, 5).value),
                    "rationale": fmt_val(ws_lk.cell(r_i, 6).value), "auditor": fmt_val(ws_lk.cell(r_i, 7).value),
                    "validation_date": fmt_val(ws_lk.cell(r_i, 8).value),
                    "coverage_type": fmt_val(ws_lk.cell(r_i, 10).value) if ws_lk.max_column >= 10 else None,
                    "validation_status": fmt_val(ws_lk.cell(r_i, 11).value) if ws_lk.max_column >= 11 else None,
                })

    crosswalk_frameworks = {}
    if "Crosswalk" in wb.sheetnames:
        ws_cw = wb["Crosswalk"]
        for r_i in range(7, ws_cw.max_row + 1):
            fw = fmt_val(ws_cw.cell(r_i, 4).value)
            rel = fmt_val(ws_cw.cell(r_i, 6).value)
            if fw:
                d = crosswalk_frameworks.setdefault(fw, {"total": 0, "direct_obligation": 0, "implementation_evidence": 0, "supporting_or_partial": 0})
                d["total"] += 1
                if rel == "direct_obligation": d["direct_obligation"] += 1
                elif rel == "implementation_evidence": d["implementation_evidence"] += 1
                else: d["supporting_or_partial"] += 1

    return {
        "schema": "lia-scan.aivss.v1.0",
        "language": "en",
        "exporter_version": "0.7.0",
        "exported_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "source_workbook": os.path.basename(xlsx_path),
        "mission": mission,
        "ai_bom": ai_bom,
        "repositories": repositories,
        "evidence_links": evidence_links,
        "compliance_crosswalk_summary": crosswalk_frameworks,
        "finding_report": rapport,
        "agentic_metrics": metrics,
        "level2_timelines": timelines,
        "coherence_checks": checks,
        "progress_summary": {
            "total_questions": len(responses),
            "status_counts": status_counts,
            "blocking_completed": bloq_done,
            "blocking_total": bloq_total,
            "admitted_evidences": len(admitted_ids),
            "total_evidences": len(evidences),
            "actions_count": len(actions),
        },
        "evidences": evidences,
        "actions": actions,
        "revision_history": revisions,
        "audit_responses": responses,
    }


def main():
    parser = argparse.ArgumentParser(description="Export a filled LIA Scan AIVSS v1.0 EN workbook (.xlsx) to normative §9.1 JSON.")
    parser.add_argument("workbook", help="Path to Excel workbook (.xlsx)")
    parser.add_argument("-o", "--output", help="Output JSON path (default: <name>_export.json)")
    args = parser.parse_args()
    out_path = args.output or (os.path.splitext(args.workbook)[0] + "_export.json")
    payload = extract_workbook(args.workbook)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    print(f"Exported JSON ({os.path.getsize(out_path):,} bytes) -> {out_path}")
    print("Independent checks:", json.dumps(payload["coherence_checks"]))


if __name__ == "__main__":
    main()
