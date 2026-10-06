# Quêtes XS en 4D avec `gpt-6.1-sol`, effort `high` — résultats

Date : 2026-10-06. Essai descriptif de 4 épisodes
([protocole](quest-4d-v1-sol-high-protocol.md), fixé avant les appels) sur les
mondes Z⁴ 4000–4003 de [quest-4d-v1](quest-4d-v1-results.md). Aucun test.

**4 succès sur 4, presque au chemin optimal.** Le modèle ouvre les deux
coffres, revient au départ et le déclare correctement dans chaque monde, en 19
à 25 actions, quand la baseline à carte exacte en met 21 à 23. Aucune action
invalide, aucune réponse tronquée, aucune interruption.

## Par monde, comparé aux deux modèles précédents

| Seed | Baseline | `gpt-5.6-luna` `medium` | `gpt-6-luna` `high` | **`gpt-6.1-sol` `high`** |
|---:|---:|---|---|---|
| 4000 | 22 | budget épuisé (1 coffre) | succès, 59 actions | **succès, 25 actions** |
| 4001 | 23 | mauvais départ, 51 | budget épuisé (1 coffre) | **succès, 24 actions** |
| 4002 | 21 | mauvais départ, 76 | mauvais départ, 57 | **succès, 19 actions** |
| 4003 | 22 | mauvais départ, 62 | mauvais départ, 46 | **succès, 21 actions** |

HomingSPL : 1,0 ; 1,0 ; 0,4 ; 1,0. RecallSPL de 1,0 sur les 5 événements de
rappel éligibles. Raisonnement : 176 à 243 tokens par appel, moins que
`gpt-6-luna` à effort `high` (environ 600).

La baseline n'utilise pas les landmarks et explore systématiquement ; le
modèle, qui les lit, peut faire mieux qu'elle. Ce n'est pas une borne
d'optimalité.

## Ce que l'on observe

**Le modèle maintient une carte 4D explicite.** Ses notes finales nomment le
départ par son landmark et par sa position, et donnent son repère courant en
coordonnées du repère initial. Par exemple (seed 4002) : « HOME is rusted
copper mask at (0,0,0,0), verified by integrating all traversal rotations and
distances […] Final basis [F,L,U,A]=[-w,+x,+y,+z]. » Il fait ce que le
protocole demande et que les deux modèles `luna` ne faisaient pas : intégrer
l'odométrie dans un repère fixe et garder le landmark de départ dans les
notes.

**Le goulot mémoire du retour disparaît avec ce modèle.** Sur ces quatre
mondes, les deux modèles `luna` ne réussissent qu'un retour sur huit
épisodes. Avec quatre épisodes, c'est une observation, pas une estimation :
le format XS avec landmarks partout ne différencie plus ce modèle de la
baseline. Les modes `sparse` et `start-only` et les tailles S à XL sont les
prochains leviers de difficulté.

## Coût

**0,924 USD** déclaré pour 89 appels, soit 0,18 à 0,27 USD par épisode : sous
l'estimation (0,65 à 0,77) parce que les épisodes sont courts. Solde
OpenRouter : 7,037 USD avant, 6,113 USD après, soit 0,924 USD. Le plafond de
4,50 USD n'a pas été approché.

Épisodes : `results/quest-4d-v1-sol-high-s{4000..4003}-d4`.
