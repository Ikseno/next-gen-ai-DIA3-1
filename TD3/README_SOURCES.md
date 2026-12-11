# Sources et limites

- **Traces propres à DIA3-1** : `../TD1/results/traces-td1.csv` (106 tentatives HTTP, 100 réponses finales, six erreurs HTTP 429 relancées).
- **Modèle du jour** : `traces-day-model.csv`, CSV officiel complet tel que reçu le 11/12/2026 (20 lignes, avec prompt et SQL) ; `traces-day-model-compact.csv` en est la projection des colonnes utilisées par `build_td3_replay.py`. Original : https://github.com/BaptisteWEH/NextGenAI/blob/main/kit-td1/TD3/traces-day-model.csv
- **Prix du jour** : `day-prices.csv`, valeurs reproduites du fichier officiel distribué le 11/12/2026 : https://github.com/BaptisteWEH/NextGenAI/blob/main/kit-td1/TD3/day-prices.csv
- **Cas modifié** : `modified-case-en.md`, copie du fichier officiel (retrait du 120B, refus HTTP 404) : https://github.com/BaptisteWEH/NextGenAI/blob/main/kit-td1/TD3/modified-case-en.md
- **Énoncé final** : https://github.com/BaptisteWEH/NextGenAI/blob/main/kit-td1/TD3/enonce-td3-en.md (pack 2026-12-11-students-8).
- **Règle DIA3-1** : https://github.com/Ikseno/next-gen-ai-DIA3-1/blob/main/TD2/pair-C/routing-rule-C.md (`pairC-v2.2`). Les décisions sont rejouées, et non de nouveaux appels réseau.
- **Données antérieures** : `TD3/configuration-comparison.csv` (Yasmine) repose sur les prix du kit du 05/10/2026 et reste le tableau historique ; le tableau du jour est `TD3/configuration-comparison-jour.csv`, aux prix du 02/12/2026.
