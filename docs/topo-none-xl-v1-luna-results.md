# XL étiré, sans repère, Topology-Only, `gpt-6-luna` effort `xhigh` — résultats

Date : 2026-10-12. Descriptif, 3 épisodes ([protocole](topo-none-xl-v1-luna-protocol.md),
fixé avant les appels). Mêmes conditions que le run [Opus 5.5](topo-none-xl-v1-opus-results.md) :
XL (50 salles, 6 coffres, 420 actions), disposition `stretched`, aucun
landmark, coffres invisibles une fois ouverts, aucun récit de traversée,
prompt v3 avec énoncé d'objectif.

**Trois échecs, budget épuisé dans les trois mondes.** Aucune action invalide,
aucune réponse tronquée, aucune interruption.

| Monde | Optimum | Coffres ouverts | Artefact | Passages au départ après l'artefact | Notes max | Raisonnement / appel |
|---:|---:|---:|---|---:|---:|---:|
| 7300 | 40 | **0 / 6** (Key 1 seulement à l'action 379) | non | – | 995 car. | 818 tokens |
| 7301 | 30 | **6 / 6** (artefact à l'action 185) | oui | 26, sans déclaration | 1 488 car. | 1 285 tokens |
| 7302 | 40 | **1 / 6** | non | – | 3 405 car. | 921 tokens |

Sur le monde 7300, Claude Opus 5.5 ouvrait les 6 coffres et échouait seulement
sur le retour.

## Ce que l'on observe

**Pas de carte.** Les notes restent très courtes (moins de 1 000 à 3 400
caractères sur 20 000 autorisés) et ne contiennent ni graphe ni chemin : « Chest
1 was seen at step 366 and Chest 5 at 401; routes are unmapped. Start and
route home unknown. » (7300). Le modèle garde surtout le dernier pas et la
sortie arrière à reprendre. Opus tenait au contraire un graphe complet des
salles avec leur nombre de sorties et leurs liaisons.

**Un retour par rebroussement, sans reconnaissance du départ.** Sur 7301, il
ouvre les 6 coffres en 185 actions, puis applique la consigne qu'il s'est
fixée : « Retrace the route via each chamber's back exit … declare home only
when certain. » Il passe 26 fois par la salle de départ sans jamais se sentir
assez sûr pour la déclarer, jusqu'à la fin du budget. La consigne de prudence
le protège d'une mauvaise déclaration, mais il n'a dans ses notes aucun
élément qui lui permettrait de reconnaître le départ.

**L'exploration elle-même échoue sur deux mondes sur trois.** Sans carte, il
retrouve mal les coffres déjà vus : sur 7300, il voit Chest 1 et Chest 5 mais
n'a toujours que Key 1 à l'action 419.

## Coût

**1,040 USD** déclarés pour 1 260 appels (0,28 à 0,38 USD par épisode). Solde
OpenRouter : 5,895 USD avant, 4,855 USD après, soit 1,040 USD. Plafond de 4 USD
non atteint.

## Lecture

Dans la condition la plus dure testée (XL, sans repère ni odométrie),
`gpt-6-luna` à effort maximal ne construit pas la représentation que la tâche
exige, alors qu'Opus 5.5 la construit mais la fausse sur une boucle. Les deux
échouent, à des niveaux très différents : luna sur l'exploration et la
mémoire, Opus sur la fermeture de boucle. Trois épisodes contre un : la
comparaison est descriptive.
