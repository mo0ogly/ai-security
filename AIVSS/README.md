# OWASP AIVSS v1.0 — Suite d’audit LIA Scan (V0.7.0 — Harmonisée AISVS)

> **English Edition available**: see [`EN/README.md`](EN/README.md) for the full native English **V0.7.0** suite aligned with `owasp_aisvs_1_0_1_workbook_v1.xlsx`.

[![Aperçu vidéo OWASP AIVSS v1.0 — 35s Full-HD](../media/preview_aivss_v1_0.gif)](../media/LIA-Scan_OWASP-AIVSS-v1.0_SwarmStyle-35s_16x9.mp4)

> **Vidéo de présentation (35 s, 1920×1080, 30 fps)** : [Ouvrir / télécharger le MP4 Full-HD](../media/LIA-Scan_OWASP-AIVSS-v1.0_SwarmStyle-35s_16x9.mp4) · [Vidéo plateforme LIA Scan](../media/LIA-Scan_Promo-35s_16x9_Loop.mp4)

Suite opérationnelle d’audit humain, de cotation et de remédiation fondée sur **OWASP AIVSS — Agentic AI Vulnerability Scoring System v1.0** et alignée sur l’architecture de gouvernance de preuves, de fraîcheur (`AI-BOM`) et de crosswalk typé du classeur **OWASP AISVS** de ce dépôt.

> **Cadre de gouvernance** : Cette suite documente et challenge une cotation humaine sur un constat agentique déjà établi. Elle ne détecte pas automatiquement de vulnérabilité, ne remplace pas le calculateur FIRST (CVSS v4.0) ni le calculateur externe AIVSS, ne constitue pas un avis juridique et n’implique aucune certification ni approbation officielle de l’OWASP Foundation.

---

## Nouveautés V0.7.0 (Harmonisation avec `owasp_aisvs_1_0_1_workbook_v1.xlsx`)

1. **Chaîne de preuves gouvernée en 3 étages** :
   - **`Dépôts de preuves`** (`RegDepots`, `RefsDepots`) : gouvernance des coffres (type, rétention, contrôle d’accès, dernière revue).
   - **`Preuves`** enrichi (`RegPreuves`) : typage `Type de preuve` (10 types AISVS), `ID dépôt`, distinction **`Observée` vs `Attestée`**, indicateur automatique de **`Fraîcheur`** (`Fraîche` / `À renouveler (≤30j)` / `Expirée`), et **`Score fraîcheur` progressif 0–100 % (Annexe A)** qui dégrade le niveau d’assurance avec l’âge de la preuve (consolidé dans `Pilotage` et `Synthèse Exécutive`).
   - **`Rattachements`** enrichi (`LiaisonsPreuves`) : **`Type de couverture`** (`Design`, `Implémentation`, `Efficacité opérationnelle`, `Support`) et **`Statut validation`**, permettant d’appliquer la règle des 2 artefacts distincts (design + exploitation).
2. **Enveloppe `AI-BOM` (5 axes)** dans `Mission` (`R34:R38`) : `Modèle`, `Données & Mémoire`, `Prompts & Politiques`, `Outils & Extensions`, `Droits & Identités` (reliée au `Journal des révisions Q-104`).
3. **`Crosswalk GRC` typé (jamais plat) + tableau de bord `Conformité GRC`** : 75 liens typés (`direct_obligation`, `implementation_evidence`, `supporting_measure`, `partial`) calculés à partir des réponses avec score de confiance et éléments couverts/non couverts sur **9 référentiels** — les **6 référentiels AISVS** (`ISO_27001_2022`, `NIST_CSF_2_0`, `NIS2_DIRECTIVE`, `EU_AI_ACT`, `HIPAA`, `ANSSI`) + **3 extensions IA & résilience financière** (`ISO_42001`, `NIST_AI_RMF`, `DORA`). *Ce n’est pas une conformité complète aux référentiels : le périmètre couvert est uniquement la tranche IA / vulnérabilités agentiques qui les recoupe.*
4. **Onglet `Listes` centralisé** : listes déroulantes centralisées sans aucune liste inline > 255 caractères (zéro avertissement de réparation Excel).

---

## Contenu du répertoire `AIVSS/` (Édition française V0.7.0)

| Fichier | Rôle |
| --- | --- |
| `LIA-Scan_AIVSS-v1.0_Cahier-audit_V0.7.0.xlsx` | **Cahier d’audit vierge** (43 onglets, 35 tables, 8 554 formules, 4 765 liens internes, feux tricolores). |
| `LIA-Scan_AIVSS-v1.0_Exemple-FICTIF_V0.7.0.xlsx` | **Dossier école complet** (`ASI06`, `CVSS 6.8`, `A2` ferme malgré `RH:X`, `U [8–9]`, `AIVSS 8.9`, 40/40 Bloquantes = 100 % Essentiel, AI-BOM 5 axes, 4 dépôts, 12 preuves, 10 rattachements Design/Op., 3 actions, Journal `Q-104`). |
| `LIA-Scan_AIVSS-v1.0_Guide-Auditeur_V0.7.0.pdf` & `.docx` | **Guide de l’auditeur** illustré (arbres de décision visuels, 5 métriques, tables 11 & 12, 10 fiches d’entretien pour les 106 questions, 3 mini-cas). |
| `LIA-Scan_AIVSS-v1.0_Rapport-Client-FICTIF_V0.7.0.pdf` | Exemple de **rapport comité PDF multi-pages** généré automatiquement (graphiques, réserves, plan d’actions, preuves admises). |
| `LIA-Scan_AIVSS-v1.0_Rapport-de-recette_V0.7.0.pdf` | **Rapport de recette** technique avec bilans structurels et empreintes SHA-256. |
| `outils/export_aivss_json.py` & `outils/generate_audit_report.py` | Scripts Python d’export **JSON normatif §9.1 + AI-BOM + Dépôts + Crosswalk** et de génération de **Rapport Client PDF**. |
| `LIA-Scan_AIVSS-v1.0_Exemple-FICTIF_V0.7.0_export.json` | Exemple d’export JSON généré depuis le dossier école. |

---

## Utilisation des scripts Python

```bash
python outils/export_aivss_json.py LIA-Scan_AIVSS-v1.0_Exemple-FICTIF_V0.7.0.xlsx
python outils/generate_audit_report.py LIA-Scan_AIVSS-v1.0_Exemple-FICTIF_V0.7.0.xlsx
```
