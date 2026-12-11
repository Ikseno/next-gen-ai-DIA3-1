# Revue C — Vérification du point de bascule (par le binôme B)

**Statut : contre-calcul technique réalisé avec assistance IA, à relire et valider par les membres du binôme indiqué.** Les vérifications portent sur l'état du dépôt au commit `ffaf4fb2768ea273179cb003db69fc3eae63101c`. Aucun nouveau modèle n'a été appelé. Les noms et dates de la validation humaine ne sont pas préremplis.

- Binôme examiné : C (analyse économique et incertitude).
- Relecteurs humains effectifs / date : à renseigner après reproduction et validation.

## Recalcul indépendant

Sources : [`../results/configuration-comparison-jour.csv`](../results/configuration-comparison-jour.csv), lignes 1 et 2 ; [`../data/day-prices.csv`](../data/day-prices.csv) ; [`../analysis/analysis.md`](../analysis/analysis.md).

Coût supplémentaire du 120B pour vingt questions : `0,007902870 − 0,004169180 = 0,003733690 USD`. Il évite trois erreurs sur ce lot, sans différence d'abstention. En égalisant les coûts totaux du lot, `3E = 0,003733690`, donc **E* = 0,001244563333… USD/erreur**. La méthode par lot évite les effets de l'arrondi du coût par question.

- À E = 0 : 20B est moins cher (0,004169180 contre 0,007902870 USD/lot).
- À E = 200 : 20B coûte 600,004169180 USD/lot, contre 0,007902870 USD/lot pour 120B. Le 120B est donc préférable parmi ces deux modèles seuls, pour les fréquences observées.

Vérification complémentaire Wilson : pour 0/20 erreur, `z=1,96`, borne haute `3,8416/(20+3,8416) = 0,1611301255`. À 200 USD par erreur, la pénalité haute vaut **32,2260251 USD/question**. Pour 3/20, la borne haute est 36,0423 %, soit 72,08466 USD/question. Le 120B reste moins coûteux que le 20B lorsque chacun est stressé à sa borne haute, sans preuve de domination statistique.

## Constat et correction

La version antérieure ne calculait qu'une borne conditionnelle 120B/routage, car le coût complet du routage n'était pas documenté et les deux configurations avaient zéro erreur observée. Le coût d'une erreur ne départage pas ces deux taux observés. Ajout d'un seuil numérique 20B/120B avec tarifs complets et taux distincts ; conservation de la borne conditionnelle du routage comme analyse complémentaire. Ajout du stress Wilson chiffré et de son effet sur la recommandation, avec limites liées au banc d'essai non indépendant et aux références non disponibles en production.

## Validation humaine

À compléter par les relecteurs du binôme B : nom(s), date, confirmation du recalcul, éventuelles divergences et corrections supplémentaires.
