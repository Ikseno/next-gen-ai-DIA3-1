# Revue B — Vérification de la décision (par le binôme A)

**Statut : contre-calcul technique réalisé avec assistance IA, à relire et valider par les membres du binôme indiqué.** Les vérifications portent sur l'état du dépôt au commit `ffaf4fb2768ea273179cb003db69fc3eae63101c`. Aucun nouveau modèle n'a été appelé. Les noms et dates de la validation humaine ne sont pas préremplis.

- Binôme examiné : B (résultats et décision économique).
- Relecteurs humains effectifs / date : à renseigner après reproduction et validation.

## Recalcul indépendant

Sources : [`../../td1/results/traces-td1.csv`](../../td1/results/traces-td1.csv), [`../../td1/reference-td1.csv`](../../td1/reference-td1.csv), [`../results/configuration-by-question-jour.csv`](../results/configuration-by-question-jour.csv), [`../results/modified-case-by-question.csv`](../results/modified-case-by-question.csv) et [`../analysis/decision.md`](../analysis/decision.md).

Le quorum TD2 est recompté sur les valeurs des dernières tentatives disponibles, sans utiliser la référence pour décider du vote. Seules deux valeurs identiques ou plus déclenchent un consensus. La référence sert ensuite à classer la décision. Pour C09 : 120B = 487980, North = 0, Qwen = 0. Le vote renvoie 0 (deux voix), alors que la référence vaut 487980 : faux consensus. Avant retrait, C10, C15 et C17 sont sans réponse. Après retrait, le seuil reste deux, C09 reste faux et huit questions deviennent ou restent sans réponse.

Le comptage des décisions du routage à partir de ses traces par question, comparées aux références, donne 20/0/0 avant et 12/0/8 après retrait du 120B. Les huit abstentions sont C02, C08, C09, C11, C15, C16, C17, C19. Ce contrôle vérifie les sorties du routage ; ce n'est pas un nouveau test de sa règle sur des questions inédites.

Avec 200 USD par erreur et 2 USD par abstention :

| Configuration | Avant (correctes/fausses/abstentions) | Pénalité avant / question | Après retrait | Pénalité après / question |
|---|---|---:|---|---:|
| 120B seul | 20/0/0 | 0 | 0/0/20 | 2,00 USD |
| Quorum TD2 | 16/1/3 | (200+6)/20 = 10,30 USD | 11/1/8 | (200+16)/20 = 10,80 USD |
| Quorum du jour | 20/0/0 | 0 | 15/0/5 | 10/20 = 0,50 USD |
| Routage client | 20/0/0 | 0 | 12/0/8 | 16/20 = 0,80 USD |

Les pénalités concordent avec les deux tableaux de synthèse. Après retrait, le routage économise 1,20 USD/question de pénalité par rapport au 120B seul, mais son coût complet de repli n'est pas documenté. Le quorum du jour présente une pénalité plus faible, mais Ling n'a pas d'endpoint documenté et 120B est retiré ; le rejeu ne constitue pas un déploiement possible.

## Constat et correction

La politique d'abstention et de contrôle SQL pour le montant client est cohérente avec le risque supposé. Le coût API total et le coût du repli SQL/humain restent N/A ; aucune domination économique complète n'est démontrée. Le contrôle indépendant est une condition avant affichage, pas une garantie mesurée. La relecture de la décision à la borne haute de Wilson est ajoutée dans l'analyse et résumée dans la décision ; aucun chiffre de résultats brut n'a été changé.

## Validation humaine

À compléter par les relecteurs du binôme A : nom(s), date, confirmation du recalcul, éventuelles divergences et corrections supplémentaires.
