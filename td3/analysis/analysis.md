# TD3 — Analyse des coûts, incertitude et point de bascule

## Base du calcul

Le coût API équivalent complet (s'il est disponible) et la pénalité métier sont **deux composantes distinctes** :

`C_total(question) = C_API(question) + p_erreur × 200 USD + p_abstention × 2 USD + C_contrôles`.

Les probabilités empiriques `p` sont ici **les fréquences observées sur vingt questions**, **pas** des taux d'erreur futurs ni des probabilités indépendantes prouvées. Le coût des contrôles SQL et humains n'est **pas mesuré**. Pour North, Dots et Ling, le prix payant du modèle exact est non documenté, d'où les totaux `N/A` et les seules bornes inférieures par sous-total connu.

## Point de bascule chiffré : 20B seul contre 120B seul

Le paramètre variable est le coût métier `E` d'une réponse erronée (USD). Les fréquences d'erreur et d'abstention observées, les prix et les autres coûts sont maintenus constants. Cette comparaison porte sur les deux configurations dont les coûts API équivalents sont entièrement documentés, hors contrôles et frais non mesurés. Les deux configurations n'ont aucune abstention dans le rejeu initial.

| Configuration | Erreurs / 20 | Abstentions / 20 | API équivalent pour 20 questions | API par question |
|---|---:|---:|---:|---:|
| GPT-OSS 20B seul | 3 | 0 | 0,004169180 USD | 0,000208459 USD |
| GPT-OSS 120B seul | 0 | 0 | 0,007902870 USD | 0,0003951435 USD |

Source : [`../results/configuration-comparison-jour.csv`](../results/configuration-comparison-jour.csv), lignes 1 et 2 de données. Tarifs du 02/12/2026 : [`../data/day-prices.csv`](../data/day-prices.csv). Les montants exacts sont obtenus avant arrondi par question.

`C_20B(E) = 0,000208459 + (3/20) × E`

`C_120B(E) = 0,0003951435 + (0/20) × E`

Égalité : `0,000208459 + 0,15 × E = 0,0003951435`.

`E* = (0,0003951435 − 0,000208459) / 0,15 = 0,001244563333… USD/erreur` (environ 0,12446 centime de dollar).

En dessous de `E*`, le 20B est moins coûteux ; au-dessus, le 120B est moins coûteux ; au seuil, les deux coûts sont égaux, sous les hypothèses fixées. À `E = 200 USD`, le 20B coûte **30,000208459 USD/question** contre **0,0003951435 USD/question** pour le 120B sur l'échantillon. Le coût métier supposé est donc très supérieur au seuil.

Ce résultat favorise le 120B parmi ces deux modèles seuls, mais ne démontre ni sa supériorité future ni celle du routage. Pour un montant client, nous conservons la politique de contrôle SQL et de blocage en cas de doute. Le coût complet de cette politique reste inconnu.

## Analyse complémentaire : 120B seul vs routage client, avant retrait

**Sur les 20 questions observées** : 120B seul = 20/20, routage client = 20/20. Les coûts API connus sont :

- `C_120B = 0.007902870 / 20 = 0.0003951435 USD/question` (complet pour le modèle, hors contrôles).
- `C_routage ≥ 0.013404880 / 20 = 0.0006702440 USD/question` (seulement un **sous-total** ; prix North/Dots absents ; contrôle SQL non chiffré).

Si le routage pouvait éviter toutes les erreurs nouvelles du 120B sans introduire d'autres erreurs ni abstentions (hypothèse optimiste), et si le coût d'une erreur est 200 USD, le seuil formel serait

`p* = (C_routage − C_120B) / 200`.

Ici, on ne peut chiffrer **qu'une borne inférieure conditionnelle** :

`p* ≥ (0.0006702440 − 0.0003951435) / 200 = 0.0000013755025`

soit **≥ 0,00013755 %**, équivalent à une fréquence d'environ 1 erreur sur 727 000 questions. **Ce n'est pas un seuil exact**, puisque le vrai coût du routage, les coûts des contrôles et les taux d'erreur futurs sont inconnus. La formule change si le routage produit lui aussi des erreurs ou des abstentions.

## Incertitude statistique et biais d'évaluation

Pour `0` erreur observée sur `n=20` questions, l'intervalle de Wilson bilatéral à 95 % donne, pour la fréquence d'erreur sous hypothèses binomiales simplifiées, **[0 %, environ 16,1 %]**. L'intervalle décrit l'incertitude d'une petite série indépendante ; or nos modèles, questions et règles de routage peuvent être corrélés et choisis après inspection : **le résultat ne constitue pas un intervalle opérationnel garanti**. `20/20` ne signifie donc ni fiabilité parfaite, ni leadership permanent du modèle.

### Relecture de la décision à la borne haute (critère C3.2)

Pour un taux observé `p = k/20`, avec `z = 1,96` et `d = 1 + z²/20`, le centre de Wilson est `(p + z²/40)/d` et la demi-largeur est `z × sqrt(p(1−p)/20 + z²/1600)/d`. Pour zéro erreur, la borne haute vaut `z²/(20+z²) = 0,1611301255`.

| Configuration | Erreurs / 20 | IC Wilson à 95 % | Coût des erreurs à la borne haute (USD/question) |
|---|---:|---:|---:|
| 20B seul | 3 | 5,24 % – 36,04 % | 72,08466 |
| 120B seul | 0 | 0 % – 16,11 % | 32,22603 |
| Ling (rejeu) | 2 | 2,79 % – 30,10 % | 60,20764 |
| Quorum TD2 | 1 | 0,89 % – 23,61 % | 47,22718 |
| Quorum du jour | 0 | 0 % – 16,11 % | 32,22603 |
| Routage client | 0 | 0 % – 16,11 % | 32,22603 |

Calcul demandé pour la configuration recommandée : `200 × 0,1611301255 = 32,2260251 USD/question` (32,20 USD avec la borne arrondie du sujet). En maintenant l'abstention observée à zéro et le sous-total API connu du routage, le coût stressé est **au moins 32,2266953 USD/question**, hors tarifs manquants et contrôles. Ce n'est pas une estimation du coût réel, mais un scénario de sensibilité.

Pour les deux modèles seuls, en appliquant séparément leurs bornes hautes et en gardant les coûts d'appel fixes : 20B = **72,0848676 USD/question** ; 120B = **32,2264202 USD/question**. Le 120B reste préférable au 20B selon ce stress comparatif. Cela ne démontre pas une domination statistique : les intervalles se chevauchent et ces bornes marginales ne constituent pas une borne conjointe.

Pour le routage, au même taux haut que le 120B, aucun avantage économique ne peut être démontré : le sous-total d'appel est déjà supérieur. La recommandation de **contrôle indépendant avant affichage**, avec abstention si le contrôle échoue, reste pertinente face au risque métier ; en revanche, la supériorité économique du routage et un taux d'erreur faible ne sont pas établis. Avant déploiement, mesurer sur de nouvelles requêtes la fréquence d'erreurs résiduelles et le coût complet des contrôles. Si la vérification déterministe réduit effectivement les erreurs, le choix doit être réévalué avec ces mesures.

Après retrait du 120B, si l'on maintient les huit abstentions sur vingt, le même stress sur la fréquence d'erreurs par demande donne `32,2260251 + 0,80 = 33,0260251 USD/question` de risque métier, plus au moins `0,009275430/20 = 0,0004637715 USD/question` d'API connue. Les abstentions ne sont pas supposées indépendantes des erreurs ; il s'agit d'une sensibilité où le taux d'abstention est fixé, pas d'un intervalle de confiance conjoint.

## Effet de la suppression du 120B

Pour le routage client, les réponses vérifiées passent de **20 à 12** et les abstentions de **0 à 8**, sans nouvelle erreur délivrée. La **pénalité métier empirique** augmente de **0 à 0,80 USD / question**. Les appels refusés coûtent zéro en tokens/API, mais les demandes non servies restent coûteuses pour l'entreprise.

Le nouveau quorum `120B + 20B + Ling` donne 15 bonnes réponses, aucune erreur et cinq abstentions, soit **0,50 USD / question** de pénalité observée. Il ne faut toutefois pas le présenter comme une alternative opérationnelle immédiatement disponible : Ling n'a pas d'endpoint documenté et 120B a été retiré. Le total API et le coût complet de repli ne sont pas connus.

## Limites principales

1. Les vingt questions du banc d'essai ne sont ni indépendantes (familles et données communes) ni tirées d'un trafic réel ; la généralisation à d'autres tâches n'est pas testée.
2. Rejeu des traces et cas d'indisponibilité **simulé** : pas de nouveau test réseau.
3. Modèle du jour à 18/20, mais aucun endpoint actif documenté ; on ne démontre pas qu'on puisse l'appeler en production.
4. Prix inconnus sur des modèles OpenRouter `:free` ; preuves de dépense réelle Groq manquantes ; pas d'addition des sous-totaux incomplets en guise de totaux.
5. Coûts SQL, main d'œuvre de vérification, infrastructure et frais de délai non mesurés.
6. Le routage a été ajusté en observant les mêmes 20 questions utilisées pour son évaluation : **risque de surajustement**.
7. Les valeurs de référence existent sur ce banc d'essai seulement ; en production, une vérité terrain doit être construite et vérifiée indépendamment. Vingt cas ne donnent ni taux d'erreur général, ni classement permanent, ni garantie d'erreur par quorum.
