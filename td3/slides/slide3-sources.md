# Sources vérifiables des chiffres affichés (slide de décision / oral)

| Chiffre | Provenance / méthode |
|---|---|
| `200 USD` / `2 USD` | Hypothèses métier du groupe : [`../analysis/decision.md`](../analysis/decision.md), § Cas d'usage. |
| 5 modèles historiques, 20 questions, 106 tentatives | [`../../td1/results/traces-td1.csv`](../../td1/results/traces-td1.csv) : 5 modèles × 20 questions, 6 tentatives HTTP 429 supplémentaires. |
| 120B 20/20, 20B 17/20 | [`../results/configuration-by-question-jour.csv`](../results/configuration-by-question-jour.csv), lignes `2_120b_seul` et `1_20b_seul`; ces colonnes proviennent des traces TD1. |
| Ling 18/20 (erreurs C18, C19) | [`../data/traces-day-model-compact.csv`](../data/traces-day-model-compact.csv), données fournies par les enseignants au format replay ; CSV officiel complet : https://github.com/BaptisteWEH/NextGenAI/blob/main/kit-td1/TD3/traces-day-model.csv |
| Quorum TD2 16/1/3 | [`../results/configuration-comparison-jour.csv`](../results/configuration-comparison-jour.csv), ligne `4_quorum_TD2_2_sur_3`; vote basé sur les trois valeurs dans [`../results/configuration-by-question-jour.csv`](../results/configuration-by-question-jour.csv). |
| Quorum jour 20/0/0 (61 appels) | [`../results/configuration-comparison-jour.csv`](../results/configuration-comparison-jour.csv), ligne `5_quorum_jour_2_sur_3` ; vérification par [`../scripts/build_td3_replay.py`](../scripts/build_td3_replay.py). |
| Routage client 20/0/0 (41 appels) | [`../results/configuration-comparison-jour.csv`](../results/configuration-comparison-jour.csv), ligne `6_routage_client` ; choix issus de `pairC-v2.2` et tests par cas. |
| C09 : `487980` contre deux votes `0` | [`../results/configuration-by-question-jour.csv`](../results/configuration-by-question-jour.csv), cas `C09`, quorum TD2 ; et fichier TD2 d'origine : https://github.com/Ikseno/next-gen-ai-DIA3-1/blob/main/td2/B-consensus/C09/part2-sql-cause-marc.md |
| Prix du jour 120B 0,33/0,71 et 20B 0,17/0,36 | [`../data/day-prices.csv`](../data/day-prices.csv), lignes Groq datées du 2026-12-02 ; original https://github.com/BaptisteWEH/NextGenAI/blob/main/kit-td1/TD3/day-prices.csv |
| Cas modifié 120B HTTP 404 | [`../data/modified-case-en.md`](../data/modified-case-en.md), résumé de la consigne officielle ; original https://github.com/BaptisteWEH/NextGenAI/blob/main/kit-td1/TD3/modified-case-en.md |
| Quorum jour modifié 15/0/5 | [`../results/modified-case-comparison.csv`](../results/modified-case-comparison.csv), ligne `5_quorum_jour_2_sur_3`, 20 HTTP 404. |
| Routage client modifié 12/0/8, huit HTTP 404 | [`../results/modified-case-comparison.csv`](../results/modified-case-comparison.csv), ligne `6_routage_client`; les huit C02,C08,C09,C11,C15,C16,C17,C19 sont des cas F2. |
| `0,80 USD / question` de pénalité supplémentaire | `8 abstentions × 2 USD / 20 questions = 0,80 USD`, source [`../results/modified-case-comparison.csv`](../results/modified-case-comparison.csv) ; coût total complet N/A. |
| Intervalle 95 % pour 0 échec sur 20 | Formule Wilson, détaillée dans [`../analysis/analysis.md`](../analysis/analysis.md), environ 16,1 % borne supérieure sous hypothèses binomiales. |

**Ne pas confondre :** le prix API documenté et la dépense réellement constatée ; le rejeu des traces et un nouvel appel ; le sous-total facturable connu et le coût total ; les réponses des modèles et les sorties d'un contrôle SQL/humain hors simulateur.

## Chiffres de la troisième slide (analyse de sensibilité)

| Chiffre | Provenance / calcul |
|---|---|
| Seuil 20B/120B : 0,0012445633 USD/erreur | [`../analysis/analysis.md`](../analysis/analysis.md) ; [`../results/configuration-comparison-jour.csv`](../results/configuration-comparison-jour.csv), lignes 1 et 2 : (0,007902870 − 0,004169180)/3 |
| Wilson : 0 à 16,11 % pour 0/20 | [`../analysis/analysis.md`](../analysis/analysis.md), z²/(20+z²) avec z=1,96 |
| Stress : 32,2260 USD/question | 200 × 0,1611301255, même analyse ; pénalité métier, hors API et contrôles |

Ces chiffres figurent sur la troisième slide anglaise : seuil 20B/120B et scénario de stress à 200 USD/erreur. La borne Wilson est commune au 120B et au routage ; la supériorité économique du routage n’est pas démontrée. La version française reprend le seuil (slide 5) et le stress (slide 6). Vérifier le rendu avant soumission.
