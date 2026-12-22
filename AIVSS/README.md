# OWASP AIVSS v1.0 — Suite d’audit LIA Scan (V0.6.0)

> **English Edition available**: see [`EN/README.md`](EN/README.md) for the full native English V0.6.0 suite (workbook, fictive example, Auditor Guide PDF/DOCX, Client Report PDF, Verification Report, and Python CLI tools).

Suite opérationnelle d’audit humain, de cotation et de remédiation fondée sur **OWASP AIVSS — Agentic AI Vulnerability Scoring System v1.0** (couverture documentaire des 483 blocs / 43 unités).

> **Cadre de gouvernance** : Cette suite documente et challenge une cotation humaine sur un constat agentique déjà établi. Elle ne détecte pas automatiquement de vulnérabilité, ne remplace pas le calculateur FIRST (CVSS v4.0) ni le calculateur externe AIVSS, ne constitue pas un avis juridique et n’implique aucune certification ni approbation officielle de l’OWASP Foundation.

---

## Contenu du répertoire `AIVSS/`

### 1. Classeurs Excel (39 onglets · 32 tables · 8 106 formules · 4 762 liens)

| Fichier | Rôle |
| --- | --- |
| `LIA-Scan_AIVSS-v1.0_Cahier-audit_V0.6.0.xlsx` | **Cahier d’audit vierge** prêt à l’emploi pour une mission réelle. |
| `LIA-Scan_AIVSS-v1.0_Exemple-FICTIF_V0.6.0.xlsx` | **Dossier école complet** (entièrement fictif) : constat `ASI06`, `CVSS 6.8` (frontière `7.0`), `AIVSS:1.0/LC:I/CP:C/AP:N/RH:X/ES:M` → classe `A2` ferme malgré `RH:X`, `U [8–9]`, `AIVSS 8.9`, 40/40 questions bloquantes traitées (`100 %` Parcours Essentiel), 12 pièces admises, 3 actions et Journal des révisions `Q-104`. |

### 2. Guide de l’auditeur & Rapports

| Fichier | Rôle |
| --- | --- |
| `LIA-Scan_AIVSS-v1.0_Guide-Auditeur_V0.6.0.pdf` | **Guide de l’auditeur** (14 pages A4) : arbres de décision visuels, 7 règles d’or, guide terrain des 5 métriques (`LC/CP/AP/RH/ES`), tables 11 & 12, recevabilité des preuves, 10 fiches d’entretien par rôle (106 questions) et 3 mini-cas commentés. |
| `LIA-Scan_AIVSS-v1.0_Guide-Auditeur_V0.6.0.docx` | Version Word éditable du Guide de l’auditeur. |
| `LIA-Scan_AIVSS-v1.0_Rapport-Client-FICTIF_V0.6.0.pdf` | Exemple de **rapport comité multi-pages** généré automatiquement depuis le dossier fictif (cartes KPI, graphique de couverture par domaine, réserves suivies, plan d’actions, journal `Q-104` et registre des preuves admises). |
| `LIA-Scan_AIVSS-v1.0_Rapport-de-recette_V0.6.0.pdf` | **Rapport de recette** technique : bilans structurels, preuve exhaustive des 1 280 combinaisons de vecteurs (`§6.6` + Table 11) et empreintes SHA-256 des livrables. |

### 3. Outils compagnons & Export JSON normatif (§9.1)

| Fichier | Rôle |
| --- | --- |
| `outils/export_aivss_json.py` | Extrait un cahier `.xlsx` rempli vers un **JSON structuré §9.1** (mission, constat, 5 métriques, contrôles indépendants, preuves, actions, journal `Q-104`, 106 réponses) prêt pour LIA Scan, Jira, DefectDojo ou un outil GRC. |
| `outils/generate_audit_report.py` | Génère en une commande un **rapport d’audit client PDF** multi-pages avec graphiques à partir de n’importe quel cahier `.xlsx` rempli. |
| `LIA-Scan_AIVSS-v1.0_Exemple-FICTIF_V0.6.0_export.json` | Exemple d’export JSON généré à partir du dossier école. |

---

## Architecture du cahier V0.6.0

Les **39 onglets** sont ordonnés et colorés en **3 zones** :

- **Zone verte — Saisie & Pilotage (17 onglets)** : `Accueil`, `Synthèse Exécutive` (1 page A4), `Pilotage` (mode d’audit dynamique + matrices Domaine/Rôle), `Mission`, `Rapport`, `Métriques`, `Preuves`, `Rattachements`, `Préparateur d’entretien`, `Parcours rapide`, `Carnet de saisie`, `Réponses`, `Délais`, `Actions`, `Parcours liés`, `Journal des révisions` (`Q-104`), `Contrôles` (21 contrôles dont cohérence non-prescriptive `§6.6`, Table 11, Table 12 et frontière CVSS `±0,2 pt`, avec feux tricolores).
- **Zone bleue — Guide, Conformité & Référentiel (11 onglets)** : `Questions` (106 questions, 13 domaines normalisés, 10 rôles d’entretien, sous-thèmes, profils et priorités), `Mapping Conformité` (EU AI Act, ISO/IEC 42001, NIST AI RMF 1.0), `Cas métier`, `Dossier école`, `Pièces fictives`, `Schémas d’assurance`, `Apports métier`, `Codes AIVSS`, `Vocabulaires`, `Barèmes`, `Champs du rapport`.
- **Zone grise — Traçabilité documentaire & Recette (11 onglets)** : couverture intégrale des 483 blocs textuels de référence, synthèses françaises et index des figures.

### Modes d’audit disponibles (`Mission!D33`)

- **Parcours Essentiel (40 questions)** : les 40 questions `Bloquante` indispensables pour cadrer, qualifier, coter et remédier un constat.
- **Parcours Niveau 2 (53 questions)** : ajoute le volet SSVC / CISA BOD 26-04 (obligation ou analogie sans CVE) et veille EPSS / KEV.
- **Parcours Complet (106 questions)** : ajoute la revue indépendante de 2e ligne (`Revue Qualité`) et l’industrialisation (`Gouvernance & Outillage`).

---

## Utilisation des scripts Python

Prérequis : Python 3.10+, `openpyxl`, `matplotlib`, `pymupdf` (et Chrome ou Edge installé pour le rendu PDF).

```bash
# 1. Exporter un cahier rempli en JSON normatif (§9.1)
python outils/export_aivss_json.py LIA-Scan_AIVSS-v1.0_Exemple-FICTIF_V0.6.0.xlsx

# 2. Générer le rapport comité PDF multi-pages
python outils/generate_audit_report.py LIA-Scan_AIVSS-v1.0_Exemple-FICTIF_V0.6.0.xlsx
```

---

## Attribution & Licence

- Les concepts et définitions normatives d’**OWASP AIVSS v1.0** relèvent du projet OWASP AIVSS.
- Les 106 questions d’audit, les critères de preuve, les synthèses françaises, le mapping EU AI Act / ISO 42001 / NIST, le Guide de l’auditeur et les scripts compagnons constituent la couche d’audit et d’outillage **LIA Scan** publiée dans ce dépôt selon la licence à la racine (`LICENSE`).
