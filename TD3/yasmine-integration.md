# Tableau comparatif et vérification — Yasmine Boukrouh

## État de cette première version

Les livrables sont `configuration-comparison.csv` et `check_td3.py`. La version actuelle est **provisoire et limitée au lot historique TD1/TD2**. Elle ne constitue pas le tableau final du TD3. Aucun appel aux modèles n'a été effectué et aucun fichier des autres membres n'a été modifié.

L'[énoncé final](https://storage.googleapis.com/docs.g.quanticfactory.io/ESILV/next-generation-ai/latest/students/kit-td1/enonce-td3-en.html), pack `2026-12-10-students-6`, exige les données distribuées le 11 décembre : prix actualisés de deux routes, traces d'un modèle supplémentaire, et cas modifié. Il demande notamment le modèle du jour seul et le quorum 120B/20B/modèle du jour, en plus du quorum TD2 et du routage. Le 3-sur-5 historique est facultatif. Ces données ne figurent pas encore dans les entrées disponibles : les six lignes actuelles correspondent aux cinq configurations de la répartition initiale, avec deux usages du routage.

Le tableau reprend les colonnes du [modèle officiel](https://storage.googleapis.com/docs.g.quanticfactory.io/ESILV/next-generation-ai/latest/students/templates/configuration-comparison-en.csv), puis ajoute retries, contrôles déterministes, couvertures et statut. Les tarifs du 5 octobre ne sont pas utilisés à la place des tarifs du jour.

## Commandes depuis la racine du dépôt

```powershell
python TD3/check_td3.py --write
python TD3/check_td3.py
python -m unittest discover -s TD3 -p test_check_td3.py
```

La première commande régénère uniquement le tableau de Yasmine. La deuxième recalcule et compare sans écrire : une divergence ou une entrée incohérente entraîne un code de sortie 1. `--require-complete` renvoie actuellement 2 : ce travail historique ne certifie pas les données officielles du TD3. Une réussite normale valide la cohérence du brouillon, pas sa complétude pour le rendu.

## Règles vérifiées

- Les 106 lignes TD1 sont des tentatives HTTP, pas 106 questions. L'identifiant de jointure est `(provider, model_requested, case_id, attempts)`. Un doublon est rejeté.
- Le dernier essai détermine la réponse, mais tous les essais sélectionnés comptent dans appels, tokens et coûts. L'audit distingue 100 cellules finales et 6 retries.
- Les détails de Mohamed sont rapprochés des références indépendantes. Les votes sont recomptés sans utiliser la référence pour choisir une valeur. Une abstention ne contient aucune valeur livrée.
- Les totaux des détails doivent rejoindre les synthèses : questions, appels, retries, bonnes réponses, erreurs, abstentions et contrôles déterministes. Les configurations sont des alternatives : ne pas additionner leurs consommations.
- `tokens_completion` inclut les reasoning tokens sur les routes Groq utilisées : `tokens_reasoning` n'est jamais ajouté une deuxième fois.
- Les colonnes de tokens sont des sommes de compteurs connus. La couverture et les compteurs manquants restent visibles : un compteur vide n'est pas une mesure de zéro.
- Un refus HTTP 401/403/404/429 sans compteurs est compté comme tentative et coût nul, avec son statut comme preuve. Une erreur réseau sans statut et sans compteurs reste N/A.
- Un total API n'existe que si toutes ses tentatives sont chiffrables. Sinon le total et le coût par question sont N/A et le sous-total connu est explicitement séparé. La couverture API est `costed_attempts / known_usage_attempts`.
- La dépense réelle utilise `cost_native` ou une preuve datée du plan gratuit. Aucun zéro n'est inventé à partir d'un coût natif absent. L'équivalent API n'est jamais additionné à la dépense réelle.
- `elapsed_seconds` est la somme des latences des tentatives, pas une mesure de durée murale pour des appels parallèles. Le coût du SQL déterministe, du temps humain et d'une infrastructure n'est pas mesuré ici.
- `nature=real` décrit la nature des traces sources. La table est une reconstruction hors ligne de ces anciennes consommations, pas des dépenses du 11 décembre.

## Entrées des autres membres

**Disponibles et intégrés :** les deux CSV de Mohamed (`configuration-outcomes.csv`, `configuration-outcomes-by-question.csv`), `token-audit.csv` de Maya, `cost-per-call.csv` et `cost-method.md` de Marc, les traces et références TD1, les décisions et la politique TD2. Entrées récupérées au commit `b4c0c66`. Contrôle complémentaire des résultats de Mohamed : `python TD3/configuration_outcomes.py`.

**Encore absents :** les données officielles du jour (nouveau modèle, nouveaux prix et cas modifié). Les équivalents API désormais chiffrés utilisent exclusivement les tarifs historiques du kit du **5 octobre 2026**, conformément à la colonne principale de Marc. Sa colonne de scénario du 1er décembre est explicitement non vérifiée et n'est pas utilisée dans le tableau principal.

Les formats publiés par Maya et Marc sont lus par des adaptateurs, sans modifier leurs fichiers. Les incohérences déclenchent une erreur explicite. L'interface canonique initiale ci-dessous reste également acceptée pour une future version des fichiers.

### Audit de Maya : une ligne par modèle

Le format publié utilise `Provider`, `Model (model_requested)`, `CSV Rows`, `Sum attempts`, `HTTP 200 (known_usage)`, `HTTP 429`, `tokens_prompt`, `tokens_completion`, avec une ligne Total et des espaces dans les nombres. Le script rapproche les cinq modèles et le total : **106 tentatives HTTP**, **100 réponses avec compteurs**, **6 refus HTTP 429**, **61 278 tokens d'entrée**, **19 043 tokens de sortie**. `Sum attempts = 112` additionne les indices 1 et 2 : ce n'est pas un nombre d'appels. Les reasoning tokens connus totalisent 6 621 mais ne s'ajoutent pas aux 19 043 tokens de sortie ; leur absence pour Qwen reste une absence de mesure.

Colonnes nécessaires : `model_requested,attempts,input_tokens,output_tokens`. `attempts` inclut les retries ; les tokens sont les sommes connues de tous les essais. Les cinq lignes doivent correspondre aux cinq modèles TD1. Des colonnes supplémentaires peuvent détailler manquants et reasoning. Le script compare ces trois totaux avec les traces.

### Coûts de Marc : une ligne par tentative

Le format publié contient `api_equiv_usd_kit_prices_2026-10-05`, `api_equiv_status`, `real_spend_usd` et `real_spend_basis`. L'adaptateur reprend les prix exacts du tableau de `cost-method.md` (120B 0.15/0.60, 20B 0.075/0.30, Qwen 0.80/4.00 USD HT/M tokens), date et source du kit comprises. Les **106 lignes** sont rapprochées des traces par clé, statut HTTP, date, verdict et tokens.

Marc arrondit chaque montant à **7 décimales**. Le contrôle reproduit cet arrondi pour comparer chaque ligne, puis agrège les montants recalculés **sans arrondi intermédiaire**. Exemple : le 20B totalise exactement 0.00262005 USD avant arrondi, contre 0.0026200 pour la somme de ses lignes arrondies. Les petits écarts de dernière décimale ne sont donc pas des appels oubliés.

Les dépenses réelles Groq restent N/A faute de preuve datée du plan, comme chez Marc. Pour les six refus, le script utilise le coût nul attesté par HTTP 429. Les coûts natifs OpenRouter valent bien zéro, mais cela ne fournit aucun tarif API équivalent pour ces modèles.

Colonnes nécessaires :

```text
provider,model_requested,case_id,attempts,input_price_usd_per_million,output_price_usd_per_million,api_equivalent_usd_ex_tax,actual_spend_usd_ex_tax,actual_spend_evidence,price_date,price_source
```

Les clés correspondent exactement aux traces. `attempts` est l'indice de l'essai, pas le total du modèle. Chaque prix est en USD HT par million de tokens pour le modèle exact ; les prix, date et source sont nécessaires pour chiffrer un essai. Les montants utilisent le point décimal ; les valeurs absentes sont vides ou N/A. La preuve de dépense doit identifier le plan/route et son justificatif daté. Le script recalcule chaque coût avec `Decimal` et vérifie le montant fourni (tolérance absolue 10^-12 USD, donc conserver la précision). Les essais non chiffrables restent N/A. Ne pas recopier le tarif d'un modèle au nom similaire.

## Suite à intégrer

1. **Fait :** fichiers Maya/Marc intégrés et rapprochés. Deux configurations ont un équivalent historique complet : modèle adapté par famille **0.003333600 USD pour 20 questions** et 120B seul **0.00502710 USD pour 20 questions**. Les autres restent N/A avec sous-total connu et couverture, car North/Dots n'ont pas de route payante exacte documentée.
2. Ajouter les traces du modèle du jour et les deux nouvelles configurations exigées ; adapter les choix de modèles aux tarifs du jour au lieu du classement historique.
3. Produire le tableau du cas modifié avec les hypothèses reçues. Le script actuel ne prétend pas simuler un cas qui n'a pas été fourni.
4. Transmettre à Alexandre les résultats vérifiés et les limites pour le rapport ; à Dorian et Raphaël les valeurs sourcées pour les slides et la décision. Les seuils de bascule et l'incertitude demandés par l'énoncé restent à répartir dans le groupe.

Préparation du script et de cette note avec assistance Codex. Les chiffres proviennent des traces et de calculs reproductibles ; aucune validation humaine d'un autre membre n'est présumée.

## Écarts à reporter pour la décision et les slides

La version actuelle de `decision.md` affirme une dépense réelle de zéro pour toutes les configurations, alors que Marc ne dispose pas de preuve du plan Groq : les totaux réels restent donc **N/A**. Elle affiche aussi des sous-totaux API incomplets divisés par 20 dans la colonne du coût de configuration : ces valeurs ne sont pas un coût total par question. Ne pas les utiliser comme tels pour une recommandation ou une projection. Cette note signale les écarts sans modifier le livrable de Raphaël ni les slides de Dorian.
