# Tailles XS à XL, avec et sans landmarks, `gpt-6.1-sol` — résultats `sizes-v1`

Date : 2026-10-06. Descriptif ([protocole](sizes-v1-sol-protocol.md), fixé
avant les appels). Labyrinthes 4D (Z⁴, `full-192`), `gpt-6.1-sol` à effort
`high`.

**16 quêtes sur 16 réussies, de 10 à 50 salles, avec un landmark par salle ou
avec le seul départ reconnaissable.** Tous les coffres sont ouverts, le départ
est toujours déclaré au bon endroit, sans aucune action invalide ni réponse
tronquée. La longueur des parcours reste proche de celle de la baseline à
carte exacte, jusqu'en XL. Ni la taille ni l'absence de landmarks ne cassent ce
modèle dans les budgets fixés.

## Par épisode (actions jusqu'au succès)

| Taille | Seed | Baseline | Avec landmarks | Sans landmarks (départ seul) |
|---|---:|---:|---:|---:|
| XS | 4000 | 22 | 25 | 28 |
| XS | 4001 | 23 | 24 | 26 |
| S | 7000 | 36 | 38 | 39 |
| S | 7001 | 28 | 29 | 29 |
| M | 7100 | 46 | 57 | 84 (HomingSPL 0,06) |
| M | 7101 | 29 | 59 | 55 |
| L | 7200 | 71 | 82 (HomingSPL 0,50) | 76 |
| XL | 7300 | 111 | 108 | 127 |

Budgets d'actions : 80, 140, 200, 300 et 420 de XS à XL. Les épisodes XS avec
landmarks sont ceux de l'[essai sol](quest-4d-v1-sol-high-results.md). Pour L
et XL, un seul monde par taille (seed 7200 et 7300) a été joué, par décision
prise après la phase 1 pour tenir le budget.

HomingSPL vaut 1,0 dans 14 épisodes sur 16 ; RecallSPL vaut 1,0 sur tous les
événements de rappel éligibles sauf un (0,93). La baseline n'utilise pas les
landmarks et n'est pas une borne d'optimalité : le modèle fait parfois mieux
qu'elle (XL avec landmarks, 108 contre 111).

## Ce que l'on observe

**La carte est dans les notes.** Le scratchpad grandit avec le labyrinthe,
de 1 000 caractères en XS à 4 600 en XL, jamais plus de 35 % du plafond. Il
contient les salles connues avec leurs coordonnées 4D, les sorties explorées et
le repère courant, comme dans l'[essai XS](quest-4d-v1-sol-high-results.md).

**Retirer les landmarks coûte un peu de chemin, pas la réussite.** Sur les 8
mondes joués dans les deux modes, l'épisode sans landmarks est plus long dans
5 cas (de 1 à 27 actions de plus), égal dans 1, plus court dans 2. Le cas le plus
coûteux (M 7100, 84 actions contre 57) est un retour très détourné, mais
correct. Le modèle se localise par l'odométrie et sa carte, ce que les modèles
`luna` ne faisaient pas.

**Le raisonnement ne grandit presque pas.** 200 à 280 tokens de raisonnement
par appel quelle que soit la taille : le coût croît surtout avec le nombre
d'actions et la longueur du contexte, de 0,3 USD par épisode en XS à 2,5 USD
en XL.

## Incidents d'infrastructure

Pendant la phase 2, OpenRouter a renvoyé trois réponses au statut « failed »
sans contenu, en 1 à 3 secondes, que le runner traitait comme non rejouables.
Trois épisodes se sont arrêtés : L avec landmarks (9 actions), L sans
landmarks (58), XL sans landmarks (7). Ces échecs ne contiennent aucune
réponse du modèle : ils sont désormais rejoués comme une panne de transport
(`ResponseFailed`), et les trois épisodes ont été relancés de zéro dans des
répertoires `-retry1`, ceux reportés ci-dessus. Les épisodes interrompus sont
archivés et exclus. Plusieurs épisodes ont ensuite récupéré des pannes de ce
type ou de transport par les retries, visibles dans leurs `transport_attempts`.

## Coût

**14,440 USD** déclarés pour 911 appels, dont 0,962 USD pour les trois
épisodes interrompus. Solde OpenRouter : 26,113 USD avant la phase 1,
11,603 USD après la relance, soit 14,510 USD de baisse. Les plafonds par phase
(12, 14 et 10 USD) n'ont pas été atteints.

| Taille | Coût moyen par épisode |
|---|---:|
| XS (sans landmarks) | 0,30 |
| S | 0,40 |
| M | 0,99 |
| L | 1,25 |
| XL | 2,42 |

## Suite

Dans ces budgets, `gpt-6.1-sol` ne trouve pas de limite. Les leviers restants
sont la difficulté géométrique (aucun landmark, y compris au départ, ce qui
obligerait à déclarer le retour par l'odométrie seule), l'odométrie bruitée ou
Topology-Only, des budgets d'actions plus serrés, ou une mémoire plus courte
(scratchpad réduit). Avec deux épisodes par condition, ces résultats décrivent
un comportement ; ils ne mesurent pas un taux de réussite.
