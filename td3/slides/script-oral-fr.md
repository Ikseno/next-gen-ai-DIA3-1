# Script oral — TD1, TD2, TD3 · Groupe DIA3-1

**Six slides — objectif : 4 min 30 à 5 min.** Les quatre premières slides reprennent les travaux TD1/TD2 ; les deux dernières incorporent les données officielles et le cas modifié du 11 décembre 2026. Le contenu doit rester descriptif : les résultats TD3 sont des **rejeux de traces**, pas de nouveaux appels réseau.

## Slide 1 — Notre pipeline de test SQL (~40 s)

« Lors du premier TD, nous avons testé cinq modèles de langage sur vingt questions concernant les ventes d'une boutique en ligne. Chaque modèle recevait le même prompt et devait générer une requête SQL. Nous exécutions ensuite cette requête dans notre base SQLite, en lecture seule, puis comparions le chiffre obtenu à une référence calculée indépendamment. Enfin, nous enregistrions les traces, notamment le SQL, les tokens, la latence et les erreurs. Nous avons obtenu cent réponses finales à partir de cent six tentatives HTTP : six requêtes ont été temporairement refusées par les fournisseurs, puis relancées. »

## Slide 2 — Nos résultats et les erreurs d'âge (~40 s)

« Sur ces vingt questions, GPT-OSS 120B réussit les vingt, 20B dix-sept, Qwen et Dots quinze, et North douze. Mais le point important est la nature des erreurs : les cinq modèles réussissent toutes les questions simples portant uniquement sur une période ou des produits. Les difficultés viennent surtout des conditions sur l'âge, notamment l'âge révolu à une date précise. Nous avons aussi remarqué qu'une requête SQL peut retourner le bon chiffre par hasard tout en appliquant un mauvais filtre. Le score numérique ne suffit donc pas à lui seul. »

## Slide 3 — Notre vote k-of-n (~45 s)

« Au deuxième TD, nous avons implémenté la fonction `vote_k_sur_n`. Plusieurs modèles répondent à la même question, puis on accepte une valeur lorsqu'elle atteint une majorité stricte. Notre implémentation ignore les réponses invalides, interdit qu'un modèle vote deux fois et conserve les modèles indisponibles dans le panel. Nous avons comparé le vote deux sur trois et le vote trois sur cinq, uniquement à partir de nos traces du TD1. Le premier donne seize bonnes réponses, une mauvaise et trois abstentions. Le second donne dix-sept bonnes réponses, aucune mauvaise et trois abstentions. »

## Slide 4 — Notre faux consensus et le routage (~50 s)

« Le cas C09 montre une limite du quorum. Nous recherchions le chiffre d'affaires de clients ayant exactement vingt-cinq ans à une date donnée. Le bon résultat était 487 980 centimes, mais North et Qwen ont répondu zéro à cause de deux erreurs SQL différentes. Le vote deux sur trois a donc accepté la mauvaise réponse : c'est un faux consensus. Nous avons ensuite défini une règle de routage, `pairC-v2.2`, pour choisir les modèles selon la difficulté et vérifier davantage les questions sensibles. Les questions d'âge affichées à un client sont contrôlées par une requête SQL indépendante. »

## Slide 5 — TD3, nouvelles données et comparaison (~45 s)

« Au troisième TD, nous avons repris ces traces pour comparer les coûts et les résultats des différentes configurations, avec les tarifs actualisés et un sixième modèle fourni par l'enseignant, Ling. Ce modèle obtient dix-huit bonnes réponses sur vingt. Nous avons testé deux quorums : celui du TD2, qui donne seize bonnes réponses et une erreur, et le quorum du jour, composé du 120B, du 20B et de Ling, qui atteint vingt bonnes réponses sur vingt dans le rejeu. Mais plusieurs coûts API restent non disponibles : il manque un tarif payant du modèle exact pour certains fournisseurs. Un coût non disponible n'est pas un coût nul. »

## Slide 6 — Cas modifié et recommandation (~50 s)

« Dans le cas modifié, le fournisseur retire GPT-OSS 120B : chaque tentative est refusée par une erreur HTTP 404. Nous avons donc recalculé les mêmes configurations, sans relancer les modèles. Le quorum du jour passe de vingt à quinze bonnes réponses, avec cinq abstentions. Notre routage client passe de vingt à douze bonnes réponses, avec huit abstentions, mais aucune mauvaise valeur livrée. Pour notre cas d'usage, un chiffre affiché à un client, nous préférons conserver un routage qui bloque la réponse lorsqu'elle n'est pas vérifiée, et qui transfère les questions d'âge vers un contrôle SQL indépendant. Le coût total exact reste incomplet, et le nouveau modèle n'a pas d'endpoint disponible documenté. »

**Complément de décision (slides 5–6, environ 20 s).** « Entre les deux modèles seuls, le seuil est de 0,001245 dollar par erreur : au-dessus, le 120B devient moins coûteux, à fréquences observées fixes. Avec notre hypothèse de 200 dollars, on est très au-dessus. Mais zéro erreur sur vingt donne une borne haute de Wilson de 16,1 %, soit 32,23 dollars de pénalité par question, aussi bien pour le 120B que pour le routage. Nous gardons le contrôle SQL pour sécuriser les montants clients ; nous ne prétendons pas avoir prouvé que le routage est moins coûteux. »

## Questions probables

**Pourquoi les deux quorums ne sont-ils pas toujours plus fiables qu'un seul modèle ?** Parce que plusieurs modèles peuvent produire la même erreur, comme North et Qwen sur C09 ; un accord n'est pas une preuve de vérité.

**Pourquoi le coût du quorum est N/A ?** Parce qu'un ou plusieurs modèles du panel n'ont pas de tarif API payant documenté sur la route exacte, même si on connaît les tokens et le coût des autres membres.

**Pourquoi compte-t-on les 404 dans le coût et dans les appels ?** Ils comptent parmi les **tentatives et les échecs d'accès**, mais ils consomment zéro token, donc zéro frais API de génération ; l'abstention, elle, a un coût métier supposé.

**Qu'est-ce que le cas modifié exactement ?** La suppression complète de GPT-OSS 120B : aucun endpoint ne peut répondre à sa place sur la même identité de modèle. Il reste dans le panel du vote mais ne vote plus.

**Pourquoi garder le routage alors que le nouveau quorum n'a que 5 abstentions ?** Le quorum du jour contient Ling, qui n'a pas d'endpoint actif documenté, ainsi que le 120B désormais retiré. Son bon score de rejeu ne démontre pas qu'on puisse réellement le déployer. Le routage prévoit au contraire une abstention et un contrôle SQL externe, qui restent à chiffrer.
