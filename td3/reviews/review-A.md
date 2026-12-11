# Revue A — Vérification des coûts (par le binôme C)

**Statut : contre-calcul technique réalisé avec assistance IA, à relire et valider par les membres du binôme indiqué.** Les vérifications portent sur l'état du dépôt au commit `ffaf4fb2768ea273179cb003db69fc3eae63101c`. Aucun nouveau modèle n'a été appelé. Les noms et dates de la validation humaine ne sont pas préremplis.

- Binôme examiné : A (coûts, tokens et couverture).
- Relecteurs humains effectifs / date : à renseigner après reproduction et validation.

## Recalcul effectué

Sources : [`../../td1/results/traces-td1.csv`](../../td1/results/traces-td1.csv), cellule `groq:openai/gpt-oss-120b:C01`, 21/10/2026 12:46:20, HTTP 200 ; [`../data/day-prices.csv`](../data/day-prices.csv), route Groq Developer au 02/12/2026 ; [`../results/cost-per-call.csv`](../results/cost-per-call.csv), même cellule, tentative 1.

638 tokens d'entrée, 102 tokens de sortie, dont 20 de raisonnement. Coût = `(638 × 0,33 + 102 × 0,71)/10^6 = 0,00028296 USD`. Arrondi à sept décimales : `0,0002830`, identique au CSV. Le coût historique au tarif 0,15/0,60 est `0,0001569 USD` après arrondi.

Contrôle de la ligne 120B entière : 20 appels HTTP 200, 12 814 tokens d'entrée, 5 175 de sortie. `(12 814 × 0,33 + 5 175 × 0,71)/10^6 = 0,007902870 USD`, soit `0,0003951435 USD/question`. Couverture : 20/20. La ligne 2 du [tableau](../results/configuration-comparison-jour.csv) concorde (coût par question affiché à neuf décimales).

Contrôle supplémentaire 20B : 21 tentatives, 20 réponses HTTP 200 et un refus HTTP 429 sans tokens ; 12 814 tokens d'entrée, 5 530 de sortie. Coût `0,004169180 USD`, soit `0,000208459 USD/question`. La couverture payante des réponses avec usage est 20/20 ; ne pas confondre avec 20/21 tentatives.

## Constat et correction

- Aucun écart numérique sur les coûts vérifiés. Les 20 tokens de raisonnement sont inclus dans la sortie ; les ajouter une seconde fois surestimerait le coût de C01 de `0,00001420 USD`.
- La dépense réelle Groq n'est pas prouvée : N/A. Ne pas la remplacer par zéro ni l'ajouter au coût API équivalent.
- La précision de la ligne 120B par question est explicitée dans l'analyse de sensibilité ; aucune correction des données sources n'est justifiée.

## Validation humaine

À compléter par les relecteurs du binôme C : nom(s), date, confirmation du recalcul, éventuelles divergences et corrections supplémentaires.
