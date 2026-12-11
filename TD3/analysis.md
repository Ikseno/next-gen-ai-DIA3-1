# TD3 — Analyse des coûts, incertitude et point de bascule

## Base du calcul

Le coût API équivalent complet (s'il est disponible) et la pénalité métier sont **deux composantes distinctes** :

`C_total(question) = C_API(question) + p_erreur × 200 USD + p_abstention × 2 USD + C_contrôles`.

Les probabilités empiriques `p` sont ici **les fréquences observées sur vingt questions**, **pas** des taux d'erreur futurs ni des probabilités indépendantes prouvées. Le coût des contrôles SQL et humains n'est **pas mesuré**. Pour North, Dots et Ling, le prix payant du modèle exact est non documenté, d'où les totaux `N/A` et les seules bornes inférieures par sous-total connu.

## Point de bascule : 120B seul vs routage client, avant retrait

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

## Effet de la suppression du 120B

Pour le routage client, les réponses vérifiées passent de **20 à 12** et les abstentions de **0 à 8**, sans nouvelle erreur délivrée. La **pénalité métier empirique** augmente de **0 à 0,80 USD / question**. Les appels refusés coûtent zéro en tokens/API, mais les demandes non servies restent coûteuses pour l'entreprise.

Le nouveau quorum `120B + 20B + Ling` donne 15 bonnes réponses, aucune erreur et cinq abstentions, soit **0,50 USD / question** de pénalité observée. Il ne faut toutefois pas le présenter comme une alternative opérationnelle immédiatement disponible : Ling n'a pas d'endpoint documenté et 120B a été retiré. Le total API et le coût complet de repli ne sont pas connus.

## Limites principales

1. Une seule série de vingt questions, principalement SQL-commerce et questions d'âge ; la généralisation à d'autres tâches n'est pas testée.
2. Rejeu des traces et cas d'indisponibilité **simulé** : pas de nouveau test réseau.
3. Modèle du jour à 18/20, mais aucun endpoint actif documenté ; on ne démontre pas qu'on puisse l'appeler en production.
4. Prix inconnus sur des modèles OpenRouter `:free` ; preuves de dépense réelle Groq manquantes ; pas d'addition des sous-totaux incomplets en guise de totaux.
5. Coûts SQL, main d'œuvre de vérification, infrastructure et frais de délai non mesurés.
6. Le routage a été ajusté en observant les mêmes 20 questions utilisées pour son évaluation : **risque de surajustement**.
