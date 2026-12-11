# Rapport TD3 — DIA3-1 (11 décembre 2026)

**Statut : rapport de séance, à finaliser avant le dimanche 13/12/2026, 23:59 (heure de Paris).** Index des fichiers, commande de reconstruction et calcul d'un appel à la main : [`td3/README.md`](../td3/README.md).

## Objectif

Comparer économiquement les configurations utilisées pour répondre à vingt questions sur les ventes d'une boutique : modèles seuls, quorum et routage ; choisir une configuration correspondant au risque d'un **montant affiché à un client** ; recalculer la décision lorsque le modèle GPT-OSS 120B devient indisponible.

## Travail effectivement effectué

1. **Données historiques :** 5 modèles × 20 questions, 106 tentatives HTTP pour 100 réponses finales, six erreurs temporaires HTTP 429 récupérées.
2. **Données du jour :** prix payants Groq du 02/12/2026 pour les routes 120B et 20B et traces de **Ling 3.0 Flash Sante** (20 cas, 18 réponses correctes, erreurs C18 et C19). Les traces Ling sont un rejeu fourni par l'enseignant (daté du 25/09), et **pas** 20 nouvelles requêtes effectuées pendant ce TD.
3. **Comparaison :** six configurations obligatoires recalculées dans [`td3/results/configuration-comparison-jour.csv`](../td3/results/configuration-comparison-jour.csv) ; vingt décisions par ligne dans [`td3/results/configuration-by-question-jour.csv`](../td3/results/configuration-by-question-jour.csv). Deux configurations supplémentaires (3-of-5 et routage dashboard) figurent en complément.
4. **Décision :** conserver le routage `pairC-v2.2` pour les montants clients, avec quorum sur les questions simples et contrôle SQL déterministe sur les questions d'âge. Hypothèses : 200 USD par erreur et 2 USD par abstention. Voir [`td3/analysis/decision.md`](../td3/analysis/decision.md) (version aux prix du jour, validée par Mohamed Diawara ; première version de Raphaël aux prix du kit : [`decision-historique-prix-kit.md`](../td3/archive/decision-historique-prix-kit.md)).
5. **Cas modifié :** retrait complet du 120B, tous ses appels refusés HTTP 404, sans tokens. Nouveau tableau [`td3/results/modified-case-comparison.csv`](../td3/results/modified-case-comparison.csv), analyse [`td3/analysis/modified-case.md`](../td3/analysis/modified-case.md).
6. **Analyse :** seuil chiffré de 0,0012445633 USD par erreur entre 20B et 120B ; borne conditionnelle conservée pour le routage (tarifs et contrôles incomplets). Pour 0 erreur sur 20, borne haute Wilson 95 % de 16,11 %, soit 32,2260 USD/question de pénalité à 200 USD par erreur. Le contrôle indépendant reste une condition de livraison, sans supériorité économique démontrée. Voir [`td3/analysis/analysis.md`](../td3/analysis/analysis.md).
7. **Traçabilité :** chiffres et équations liés aux traces et calculs dans [`td3/slides/slide3-sources.md`](../td3/slides/slide3-sources.md).

## Résultats principaux

| Configuration | Avant : correctes / fausses / sans réponse | Après retrait du 120B |
|---|---|---|
| 20B seul | 17 / 3 / 0 | 17 / 3 / 0 |
| 120B seul | 20 / 0 / 0 | 0 / 0 / 20 |
| Ling seul | 18 / 2 / 0 | 18 / 2 / 0 |
| Quorum TD2 | 16 / 1 / 3 | 11 / 1 / 8 |
| Quorum du jour | 20 / 0 / 0 | 15 / 0 / 5 |
| Routage client | 20 / 0 / 0 | 12 / 0 / 8 |

**C09 est un faux consensus** : North et Qwen s'accordent sur 0, mais la valeur indépendante est 487 980 centimes. Le retrait du 120B ne corrige pas cette erreur. Les huit abstentions supplémentaires de notre routage viennent des questions d'âge à une date spécifiée : la règle n'a plus de modèle de niveau 3, puis prévoit un transfert SQL/humain *hors simulateur*.

## Calcul des coûts et limites

Les frais API équivalents utilisent la formule `tokens_entrée × prix_entrée / 1e6 + tokens_sortie × prix_sortie / 1e6` avec les prix datés du jour. Le raisonnement inclus dans les tokens de sortie n'est pas ajouté une deuxième fois. Un refus HTTP 404 ou 429 avant génération compte comme tentative, mais pas comme consommation de tokens. Les coûts **N/A** restent N/A pour North, Dots et Ling en l'absence de tarif payant du modèle exact ; les sous-totaux payants connus sont publiés séparément. La dépense réelle Groq n'est pas démontrée en l'absence de preuve de forfait, même lorsque le tableau historique mentionne « Groq Free ».

L'échantillon de vingt questions ne permet pas de garantir un taux de fiabilité futur. La règle de routage a été ajustée à partir de ces mêmes traces ; il s'agit d'une observation *in-sample*. Le coût des contrôles SQL, de l'opérateur et de la latence en production n'est pas mesuré. **Ling n'a pas d'endpoint disponible documenté** : son résultat de rejeu ne démontre pas la faisabilité d'un déploiement.

## Contributions déjà déposées dans le dépôt initial

- **Maya Bourrey :** [`td3/results/token-audit.csv`](https://github.com/Ikseno/next-gen-ai-DIA3-1/blob/main/td3/results/token-audit.csv), audit des appels et tokens.
- **Marc Chen :** [`td3/results/cost-per-call.csv`](https://github.com/Ikseno/next-gen-ai-DIA3-1/blob/main/td3/results/cost-per-call.csv) et [`td3/analysis/cost-method.md`](https://github.com/Ikseno/next-gen-ai-DIA3-1/blob/main/td3/analysis/cost-method.md), coûts par appel et preuve des tarifs historiques.
- **Mohamed Diawara :** [`td3/results/configuration-outcomes.csv`](https://github.com/Ikseno/next-gen-ai-DIA3-1/blob/main/td3/results/configuration-outcomes.csv), résultats historiques par configuration ; validation de la décision aux prix du jour, [`td3/analysis/decision.md`](../td3/analysis/decision.md).
- **Yasmine Boukrouh :** [`td3/results/configuration-comparison.csv`](https://github.com/Ikseno/next-gen-ai-DIA3-1/blob/main/td3/results/configuration-comparison.csv) et vérificateur de cohérence, avant intégration du jour.
- **Raphaël Delavictoire :** [`td3/archive/decision-historique-prix-kit.md`](../td3/archive/decision-historique-prix-kit.md), cas d'usage et première recommandation (prix du kit).
- **Dorian Courcelle :** [`td3/slides/slides.pptx`](https://github.com/Ikseno/next-gen-ai-DIA3-1/blob/main/td3/slides/slides.pptx), diaporama du cours ; chiffres du jour à réconcilier avec les fichiers.
- **Alexandre Flavigny :** coordination de la synthèse, relecture finale et intégration du rapport (à confirmer par son auteur).

Les nouvelles tables, le scénario modifié et les documents joints ont été **recalculés avec assistance IA** à partir de la documentation du cours, de vos traces et de votre règle TD2 ; cela ne remplace ni la relecture humaine ni les revues croisées obligatoires.

## Prochaines étapes avant rendu

- Revue croisée : contre-calculs techniques dans [`review-A.md`](../td3/reviews/review-A.md), [`review-B.md`](../td3/reviews/review-B.md) et [`review-C.md`](../td3/reviews/review-C.md). Faire reproduire et valider chaque fichier par les binômes concernés, puis renseigner les relecteurs et dates effectifs.
- Vidéo de démonstration (un appel, le verdict, le vote) ajoutée au dépôt ou liée depuis `td3/README.md`.
- Vérifier le dépôt depuis un clone neuf (`python3 td3/scripts/build_td3_replay.py` ne doit modifier aucun fichier), puis reporter l'URL du dépôt, le **hash complet du commit** et le lien vers ce rapport dans Moodle avant le dimanche 13 décembre 2026, 23:59 heure de Paris.

## Sources externes des fichiers du jour

- Prix : https://github.com/BaptisteWEH/NextGenAI/blob/main/kit-td1/TD3/day-prices.csv
- Modèle du jour, CSV intégral tel que reçu : [`td3/data/traces-day-model.csv`](../td3/data/traces-day-model.csv) (projection utilisée par le script : `traces-day-model-compact.csv`) ; original : https://github.com/BaptisteWEH/NextGenAI/blob/main/kit-td1/TD3/traces-day-model.csv
- Cas modifié : [`td3/data/modified-case-en.md`](../td3/data/modified-case-en.md), copie du fichier officiel : https://github.com/BaptisteWEH/NextGenAI/blob/main/kit-td1/TD3/modified-case-en.md
- Consigne finale pack 2026-12-11-students-8 : https://github.com/BaptisteWEH/NextGenAI/blob/main/kit-td1/TD3/enonce-td3-en.md
