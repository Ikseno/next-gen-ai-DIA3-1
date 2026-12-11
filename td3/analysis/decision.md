# TD3 — Cas d’usage et décision (données du jour)

**Groupe : DIA3-1.** Révision de la note de Raphaël à partir des traces de notre groupe, des prix officiels distribués le 11/12 et du cas modifié. **Version validée par Mohamed Diawara le 11/12/2026** ; elle remplace la note initiale de Raphaël aux prix du kit, conservée dans [`../archive/decision-historique-prix-kit.md`](../archive/decision-historique-prix-kit.md). Aucun appel LLM nouveau n’a été effectué.

## Cas d'usage et hypothèses

**Affichage à un client du chiffre d’affaires d’un groupe de clients dans un portail.** Une mauvaise valeur peut provoquer une réclamation et une perte de confiance ; une abstention diffère l’affichage en attendant une vérification.

- **Erreur livrée : 200 USD** (hypothèse de décision, non mesurée).
- **Abstention / réponse différée : 2 USD** (hypothèse).
- Vingt questions d’évaluation uniquement : les taux observés ne sont pas des taux d’erreur garantis sur un nouvel échantillon.

## Comparaison initiale — les six configurations obligatoires, données du jour

| Ligne | Configuration | Appels HTTP | Correctes | Fausses | Sans réponse | Coût API total, 20 questions | Sous-total API connu | Pénalité erreur + abstention / question |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | GPT-OSS 20B seul | 21 | 17 | 3 | 0 | **0,004169180 USD** | — | **30,00 USD** |
| 2 | GPT-OSS 120B seul | 20 | 20 | 0 | 0 | **0,007902870 USD** | — | 0 USD |
| 3 | Ling 3.0 Flash Sante (modèle du jour) | 20 | 18 | 2 | 0 | **N/A** | 0 USD (aucun tarif exact) | **20,00 USD** |
| 4 | Quorum TD2 : 120B + North + Qwen | 65 | 16 | 1 | 3 | **N/A** | 0,029025270 USD | **10,30 USD** |
| 5 | Quorum du jour : 120B + 20B + Ling | 61 | 20 | 0 | 0 | **N/A** | 0,012072050 USD | 0 USD |
| 6 | Routage client `pairC-v2.2` | 41 | 20 | 0 | 0 | **N/A** | 0,013404880 USD | 0 USD |

**N/A n’est jamais égal à 0 USD.** Un sous-total ne représente pas le coût complet de la configuration : North et Ling n’ont pas de prix payant documenté pour leur modèle exact, et les totaux de leurs configurations ne peuvent donc pas être chiffrés. Les coûts ci-dessus sont des **équivalents API**, séparés des dépenses réelles : seuls les refus avant réponse et les appels OpenRouter `:free` fournissent une preuve de coût réel nul ; pour les appels Groq acceptés, la preuve de forfait / dépense réelle manque (N/A). Les 20 réponses de Ling proviennent de traces **rejouées** fournies dans le kit, datées du 25/09/2026, et non de nouveaux appels effectués le 11/12.

La formule utilisée est `(tokens_entrée × prix_entrée + tokens_sortie × prix_sortie) / 1 000 000`, avec les prix Groq du **2 décembre 2026** : 120B **0,33 / 0,71**, 20B **0,17 / 0,36**, Qwen **0,80 / 4,00 USD / million de tokens** (entrée/sortie). Les refus HTTP 429 relancés comptent comme tentatives sans tokens, au coût nul pour ces tentatives refusées. Les tokens de raisonnement inclus dans les tokens de sortie ne sont pas comptés deux fois.

## Recommandation initiale (avant le cas modifié)

Nous privilégions **le routage client `pairC-v2.2`** pour ce cas d’usage :

- **Période et produits** : un quorum **2 sur 3** composé de trois familles différentes parmi Dots, North, Qwen et 20B.
- **Questions avec âge** : modèle approprié (120B pour âge à date fixe, 20B pour âge au moment de la commande), **puis vérification SQL déterministe indépendante**, avant livraison au client.
- En l’absence de vérification ou de résultat acceptable : **abstention et transfert à une vérification externe**.
- **Audit périodique par échantillonnage** des chiffres délivrés pour détecter les dérives, en plus des vérifications transactionnelles.

Sur l’échantillon historique, ce routage a répondu correctement aux 20 questions. Mais sa règle a été construite après observation de ces mêmes résultats : **20/20 n’est pas une garantie** de fiabilité future. La supériorité économique exacte du routage ne peut pas être démontrée tant que son coût API reste N/A et que les contrôles SQL / humains ne sont pas chiffrés.

Le modèle du jour et son quorum donnent aussi de bons résultats lors du rejeu, mais le fichier officiel des prix du jour indique qu'**aucun endpoint n’expose actuellement ce modèle exact**. On peut les comparer comme expériences, **pas les présenter comme configurations immédiatement déployables**.

## Sensibilité économique et incertitude

Le seuil 20B/120B est `0,0012445633 USD/erreur` à fréquences observées fixes et coûts API documentés. À 200 USD par erreur, le 120B est préférable au 20B seul. Pour le routage client, zéro erreur sur vingt donne une borne haute Wilson de 16,11 %, soit `32,2260 USD/question` de pénalité dans le scénario de stress. Le 120B et le routage partagent cette borne ; elle ne permet pas de démontrer que le routage est économiquement supérieur. Nous maintenons la vérification SQL et l'abstention avant livraison lorsque la vérification n'est pas possible, sous réserve de mesurer le coût et le taux d'erreur résiduel en conditions réelles. Voir les calculs dans [`analysis.md`](analysis.md).

## Cas modifié : retrait du 120B (HTTP 404)

Le fait modifié officiellement est le **retrait de `openai/gpt-oss-120b`**. Chaque tentative vers lui devient HTTP 404, sans réponse, sans tokens ni coût d’API. Il reste cependant dans les panels des quorums et ne vote plus.

| Configuration | Bonnes réponses | Erreurs livrées | Sans réponse | HTTP 404 | Pénalité métier / question |
|---|---:|---:|---:|---:|---:|
| 20B seul | 17 | 3 | 0 | 0 | **30,00 USD** |
| 120B seul | 0 | 0 | 20 | 20 | **2,00 USD** |
| Ling seul (rejeu) | 18 | 2 | 0 | 0 | **20,00 USD** |
| Quorum TD2 | 11 | **1** | 8 | 20 | **10,80 USD** |
| Quorum du jour | 15 | 0 | 5 | 20 | **0,50 USD** |
| Routage client | 12 | 0 | **8** | 8 | **0,80 USD** |

Les coûts API de Ling, du quorum TD2, du quorum du jour et du routage restent **N/A** ; ne pas présenter leurs sous-totaux connus comme des coûts totaux. La ligne 120B seule reste à 20 tentatives, mais celles-ci sont toutes refusées et coûtent 0 en appels ; le **coût économique des abstentions** est, lui, supposé égal à 2 USD par demande.

### Nouvelle décision proposée

**Conserver la politique de routage client avec blocage / vérification déterministe en cas d'indisponibilité du 120B.** Pour les huit questions de type âge à date fixe, notre règle TD2 ne dispose d’aucun autre modèle du niveau requis : elle **s’abstient** et indique un **transfert vers un modèle SQL de référence validé ou un opérateur** (hors simulateur). Le contrôle est une requête SQL déterministe indépendante ; l’absence de ce contrôle interdit de livrer un chiffre.

La politique du quorum du jour produit 15 réponses correctes et 5 abstentions, mais elle **n’est pas exploitable telle quelle** : Ling ne dispose pas d’un endpoint disponible selon les données du jour et 120B est retiré. On ne peut donc pas la recommander comme solution déployable au seul motif qu’elle affiche une pénalité théorique de 0,50 USD par question.

Avec notre routage, la pénalité métier **observée sur les vingt questions** augmente de **0 à 0,80 USD par question** dans le cas modifié, principalement à cause des huit abstentions de type âge à date fixe. Ce **n’est pas** la variation démontrée du coût total par question : celle-ci reste **N/A**, car les coûts d’API complets et les transferts SQL/humains ne sont pas mesurés. Pour la décision réelle, le coût de ce transfert doit être évalué.

## Risque de faux consensus et limites

- **C09**, vrai montant **487 980 centimes** : North et Qwen renvoient tous deux **0** malgré des erreurs SQL différentes. Le quorum TD2 fournit donc une réponse **fausse**, avant comme après le retrait du 120B (les deux votants restants donnent encore 0). Le vote ne prouve pas la vérité.
- Le contrôle SQL ne doit **pas** rejeter systématiquement les zéros : C06 et C14 ont une vraie réponse égale à zéro. Il doit vérifier le sens de la question, les filtres et la référence correcte.
- Une erreur sur 20 n’est pas un taux d’erreur futur. Même une configuration observée à 20/20 a une incertitude élevée ; borne supérieure de Wilson à 95 % pour **0 échec sur 20 : environ 16,1 %**, sous hypothèses binomiales simplifiées.
- Pas de projection annuelle chiffrée, ni de point de bascule exact pour le routage sans coût API complet et coût des contrôles. Un seuil numérique est calculé séparément pour les deux modèles seuls à coûts documentés.

## Où retrouver chaque résultat

- Calculs et données utilisées : [`../results/configuration-comparison-jour.csv`](../results/configuration-comparison-jour.csv), [`../results/configuration-by-question-jour.csv`](../results/configuration-by-question-jour.csv), [`../results/modified-case-comparison.csv`](../results/modified-case-comparison.csv), [`../results/modified-case-by-question.csv`](../results/modified-case-by-question.csv).
- Script reproductible : [`../scripts/build_td3_replay.py`](../scripts/build_td3_replay.py), à exécuter depuis la racine du dépôt (`python td3/scripts/build_td3_replay.py`).
- Preuves des prix et du cas du jour : [`../README_SOURCES.md`](../README_SOURCES.md), [`../data/day-prices.csv`](../data/day-prices.csv), [`../data/modified-case-en.md`](../data/modified-case-en.md).
- Rapport intégrateur de Yasmine : [`../archive/yasmine-integration.md`](../archive/yasmine-integration.md) (tableau historique aux prix du kit).

**Hypothèses assumées par le groupe :** coûts métier 200/2 USD (non mesurés), repli SQL/humain prévu hors simulateur, modèle du jour évalué en rejeu uniquement (aucun endpoint documenté).
