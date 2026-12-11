# TD3 — Étape 5 : cas modifié du 11 décembre 2026

**Source officielle :** [`../data/modified-case-en.md`](../data/modified-case-en.md). Le fournisseur **retire le modèle GPT-OSS 120B** : chaque appel devient un **HTTP 404**, sans réponse ni tokens, avec coût de l'appel refusé nul. **Aucune autre route n’expose le 120B**. Aucun nouvel appel réseau n'est effectué ici : tous les autres résultats sont rejoués à partir des traces TD1 et du fichier du modèle du jour.

Le script [`../scripts/build_td3_replay.py`](../scripts/build_td3_replay.py) recalcule les six lignes obligatoires, avec **le même panel et le même seuil de vote**, plus les configurations facultatives du groupe. Les appels refusés restent comptés dans `attempts`, `access_failures` et `http_404`, et ne sont **pas** comptés comme tokens consommés.

## Comparaison avant / après

| Configuration | Avant (correctes / fausses / sans réponse) | Après | Appels avant → après | Nouveaux HTTP 404 | Changement |
|---|---|---|---|---:|---|
| GPT-OSS 20B seul | 17 / 3 / 0 | **17 / 3 / 0** | 21 → 21 | 0 | Identique : n'utilise pas le 120B. |
| GPT-OSS 120B seul | 20 / 0 / 0 | **0 / 0 / 20** | 20 → 20 | 20 | Toutes les 20 tentatives sont refusées, 0 token et 0 coût API pour les appels refusés. |
| Ling seul | 18 / 2 / 0 | **18 / 2 / 0** | 20 → 20 | 0 | Identique : n'utilise pas le 120B. |
| Quorum TD2 (120B, North, Qwen) | 16 / 1 / 3 | **11 / 1 / 8** | 65 → 65 | 20 | Le 120B ne vote plus ; North et Qwen doivent être d'accord. Le faux consensus C09 subsiste. |
| Quorum du jour (120B, 20B, Ling) | 20 / 0 / 0 | **15 / 0 / 5** | 61 → 61 | 20 | Les deux votants restants doivent donner exactement la même valeur. |
| Routage client `pairC-v2.2` | 20 / 0 / 0 | **12 / 0 / 8** | 41 → 41 | 8 | Les 8 questions d'âge à date fixe n'ont plus de modèle de niveau 3. La règle s'abstient et passe éventuellement la main hors simulateur. |

**Chaque ligne respecte correctes + fausses + sans réponse = 20.** Les 404 font diminuer les tokens observés et les sous-totaux de coût connus, **mais pas le nombre de tentatives**. Les autres refus temporaires HTTP 429 historiques sont toujours comptés dans les appels.

## Coût du cas modifié (hypothèses de notre use case)

Pour notre cas d’usage « chiffre d'affaires affiché au client », une **erreur livrée coûte 200 USD** et une **abstention 2 USD**, selon les hypothèses initiales. Le coût de risque observé par question est `(fausses / 20) × 200 + (sans réponse / 20) × 2`.

| Configuration | Coût API / question (complet) | Pénalité métier / question | Coût API + pénalité / question |
|---|---:|---:|---:|
| GPT-OSS 20B seul | **0,000208459 USD** | 30,00 USD | **30,000208459 USD** |
| GPT-OSS 120B seul, retiré | **0 USD** | 2,00 USD | **2,00 USD** |
| Ling seul | **N/A** | 20,00 USD | **N/A** |
| Quorum TD2 | **N/A** | 10,80 USD | **N/A** |
| Quorum du jour | **N/A** | 0,50 USD | **N/A** |
| Routage client | **N/A** | 0,80 USD | **N/A** |

`N/A` signifie que certains modèles n’ont aucun **tarif payant documenté pour l'identifiant exact**, pas que leurs appels ne coûtent rien. Les colonnes `known_api_subtotal_usd`, `api_coverage` et `known_lower_bound_plus_risk_per_question_usd` du CSV donnent le sous-total connu **sans le travestir en coût complet**. Les coûts de l'opérateur, des vérifications SQL indépendantes et de l'infrastructure ne sont pas mesurés.

## Nouvelle décision et comparaison

La politique à privilégier pour un montant affiché au client reste **le routage avec contrôle SQL déterministe et abstention/handover pour les huit questions d'âge à date fixe**, plutôt qu'un chiffre non vérifié. Le **quorum du jour** affiche une meilleure pénalité observée (0,50 contre 0,80 USD par question), **mais il n'est pas déployable tel quel** : les données du jour ne documentent aucun endpoint actif pour Ling, et 120B vient d'être retiré. La différence de risque observée avec l'ancienne recommandation est de **+0,80 USD / question** ; la différence de **coût total complet** est **N/A**, faute de prix exact et du coût de la vérification humaine.

Pour un chiffre sensible, toute réponse de repli reste soumise au même contrôle SQL, sinon **on ne livre pas le chiffre**.

## Limites / vérification

- Les traces de Ling sont fournies en **rejeu**, datées du 25/09/2026 : il ne s'agit pas de l'exécution d'un nouveau modèle aujourd'hui.
- La partie « handover » (référence SQL ou opérateur) est décrite par la règle `pairC-v2.2` mais **hors de son simulateur** : les huit demandes sans modèle sont bien comptées « sans réponse », pas miraculeusement correctes.
- En cas d'absence de 120B, la référence SQL déterministe peut calculer un résultat dans un flux de secours distinct, **si** le template exact a été validé et son coût estimé ; ce n'est pas compté dans ces résultats.
- Les tableaux ont été recalculés automatiquement ; **relecture croisée humaine de l'équipe requise** avant de présenter la modification comme validée.
