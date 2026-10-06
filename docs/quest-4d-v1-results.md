# Quêtes complètes en 4D, avec témoin 3D — résultats `quest-4d-v1`

Date : 2026-10-06. **En navigation réelle, la 4D ne dégrade pas la quête : le
modèle obtient l'artefact dans 13 épisodes sur 16, en 4D comme en 3D.** Le
retour au départ échoue presque toujours dans les deux bras : 0 succès sur 16
en 4D, 1 sur 16 en 3D. Ce run est descriptif ([protocole](quest-4d-v1-protocol.md),
fixé avant les appels) ; il ne teste pas H1.

Taille de labyrinthe **XS** : 10 salles, 13 couloirs, 2 coffres, budget de 80
actions. `openai/gpt-5.6-luna`, effort `medium`, mémoire bornée (4 interactions,
scratchpad de 4 000 caractères). Bras d4 : seeds 4000–4015, Z⁴, `full-192`.
Bras d3 : seeds 5000–5015, Z³, `full-24`. Les 32 épisodes sont complets et se
rejouent à l'identique depuis leurs réponses brutes (`replay_quest`).

## Résultats par bras

| | d4 (Z⁴) | d3 (Z³) |
|---|---:|---:|
| Artefact acquis | **13/16** | **13/16** |
| Coffres ouverts | 27/32 | 26/32 |
| Succès (bonne déclaration du départ) | **0/16** | **1/16** |
| Mauvaise déclaration | 13 | 9 |
| Budget de 80 actions épuisé | 3 (aucun coffre ou un seul) | 6 (dont 3 avec l'artefact) |
| Repassé au vrai départ après l'artefact | 7 sur 13 | 8 sur 13 |
| Actions par épisode, moyenne | 57,6 | 60,9 |
| Actions invalides, moyenne | 2,5 % | 3,0 % |
| Événements de rappel / RecallSPL moyen | 21 / 0,64 | 19 / 0,64 |
| Réponses mal formées | 0 | 2 |
| Scratchpad maximal (sur 4 000) | 656 | 606 |
| Tokens de raisonnement par appel | 199 | 154 |
| Coût déclaré | 0,741 USD | 0,693 USD |

Contrastes exploratoires, non corrigés (d3 − d4, Fisher exact bilatéral) :
acquisition de l'artefact **0 point**, p = 1,000 ; succès **+6,2 points**,
p = 1,000. Avec 16 épisodes par bras, seule une différence d'environ 50 points
d'acquisition aurait été détectable (puissance 77 %) : il n'y en a aucune.

## Ce que l'on observe

**La navigation 4D tient.** Le modèle explore un monde où chaque salle peut
avoir 8 directions de sortie, y compris ana et kata, suit une odométrie de
rotations « sending your A toward your B » et ouvre les coffres aussi souvent
qu'en 3D. Le seul coût visible est un raisonnement un peu plus long par appel
(+29 %). Les mondes ne sont pas appariés et les langages de rotation diffèrent
entre bras ; le résultat dit seulement qu'aucun effondrement n'apparaît.

**Le retour reste le goulot, en 4D comme en 3D.** Sur 26 épisodes qui obtiennent
l'artefact, un seul déclare le départ au bon endroit. Sur les 25 autres, 14
repassent pourtant par la salle de départ après l'artefact sans la déclarer. C'est le schéma de [quest-smoke-v1](quest-smoke-v1-results.md),
répliqué ici sur 32 nouveaux mondes, et celui que le
[rappel du landmark initial](homing-reminder-v1-results.md) corrigeait en 3D
(de 2/21 à 19/21). Le landmark de départ n'apparaît plus dans les notes finales
que dans 3 épisodes d4 et 4 épisodes d3 ; le scratchpad n'est jamais utilisé à
plus de 16 %.

**Les échecs d'exploration diffèrent un peu.** En 4D, les trois budgets épuisés
sont des épisodes bloqués tôt (0 ou 1 coffre). En 3D, trois des six budgets
épuisés ont l'artefact et errent ensuite jusqu'à la fin du budget au lieu de
déclarer un mauvais départ. Sur 16 épisodes, ces écarts restent anecdotiques.

## Développement, coût et traçabilité

- [`quest-4d-v1-dev-s990-d4`](../results/quest-4d-v1-dev-s990-d4) : un épisode
  4D, 80 actions, deux coffres ouverts puis budget épuisé, 0,080 USD. Sous le
  seuil préenregistré de 0,09 USD : plan complet maintenu. Exclu de l'analyse.
- Coût déclaré total : **1,514 USD** pour 1 976 appels (dev compris), sous le
  plafond de 3,00 USD. Solde OpenRouter : 9,853 USD avant, 8,362 USD après,
  soit 1,492 USD de baisse.
- Épisodes : `results/quest-4d-v1-s{4000..4015}-d4` et
  `results/quest-4d-v1-s{5000..5015}-d3`, chacun avec manifeste, réponses
  brutes, rapport et journal d'erreurs du processus.

## Suite

Le format XS ne sépare pas la 4D de la 3D en navigation. Deux directions :
des labyrinthes plus grands (tailles S à XL), où la carte mentale et
l'exploration pèseront davantage, et le rappel du landmark initial en 4D, pour
mesurer la géométrie du retour une fois le goulot mémoire levé.
