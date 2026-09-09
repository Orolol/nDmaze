# Index des pilotes et résultats

Tous les pilotes utilisent `openai/gpt-5.6-luna` via OpenRouter, fournisseur
OpenAI unique, effort `low` sauf mention, plafond combiné raisonnement +
sortie de 4096 tokens, température omise, aucun outil. Chaque run est recalculable
(`analyze`) et auditable (`audit`) depuis ses réponses brutes.

| Pilote | Question | Plan | Critère principal | Résultat | IC95 % | p | Coût USD |
|---|---|---|---|---:|---|---:|---:|
| [v1](h1-luna-pilot.md) | Global-up vs Full-24, prompt générique | 12 seeds × 3 longueurs × 3 bras, 108 réponses | orientation exacte à 24 unités, GU − F24 | −25 pts | [−50 ; 0] | 1,000 | 0,203 |
| [v2](h1-disclosure-v2-results.md) | idem, règle d'orientation explicitée | 16 seeds × 2 rép. × 4 bras, 128 réponses | orientation, GU informé − F24 informé | −15,6 pts | [−40,6 ; +6,3] | 0,926 | 0,267 |
| [v3](h1-multiturn-v3-results.md) | suivi multi-tours, mémoire bornée K=4 | 8 seeds × 4 bras × 16 tours, 512 réponses | orientation moyenne tours 9–16, GU − F24 | +1,6 pt | [−53,1 ; +56,3] | 0,500 | 0,359 |
| [v4](roll-timing-v4-results.md) | placement d'un roll unique, Full-24 seul | 16 seeds × 2 rép. × 3 bras, 96 réponses | pose complète, late − early | −18,8 pts | [−46,9 ; +9,4] | 0,932 | 0,153 |
| [v5](roll-timing-v5-results.md) | réplication de v4 à puissance fixée | 100 seeds × 2 rép. × 3 bras, 600 réponses | pose complète, late − early | −6,0 pts | [−16,0 ; +3,5] | 0,901 | 0,943 |
| [v5 `medium`](roll-timing-v5-results.md#condition-exploratoire--effort-medium) | idem, effort `medium`, exploratoire | 50 seeds × 2 rép. × 3 bras, 300 réponses | pose complète, late − early | −3,0 pts | [−15,0 ; +9,0] | 0,742 | 0,585 |
| [quest-smoke-v1](quest-smoke-v1-results.md) | quête complète sur mondes générés, mémoire bornée, effort `medium` | 4 seeds × 2 orientations, 8 épisodes, 460 appels | descriptif, aucun critère | 1 succès, 5 mauvaises déclarations, 2 budgets épuisés | | | 0,332 |
| [nd-v1](nd-pose-v1-results.md) | même tâche de pose dans Z³ et Z⁴, langage de rotation uniforme, effort `medium` | 100 seeds × 2 rép. × 2 bras, 400 réponses | pose complète, d3 − d4 | −1,5 pt | [−11,5 ; +8,5] | 0,650 | 0,954 |

Coût cumulé v1 à v5, quêtes et sondes de dimension : environ 3,82 USD pour
2 620 réponses.

## Puissance des pilotes

Puissance simulée de la règle préenregistrée (IC95 % bootstrap > 0 et p
unilatéral ≤ 0,05), bras de référence à 75 % de réussite, sans corrélation
intra-seed. Reproduction : `python -m maze_bench.power --reference-rate 0.75`.

| Pilote | Seeds × répétitions | Effet 10 pts | 20 pts | 30 pts | 40 pts |
|---|---|---:|---:|---:|---:|
| v1 | 12 × 1 | 4 % | 10 % | 21 % | 42 % |
| v2, v4 | 16 × 2 | 13 % | 40 % | 67 % | 90 % |
| v3 | 8 × 1 | 1 % | 4 % | 10 % | 20 % |
| v5 | 100 × 2 | 49 % | ≈100 % | ≈100 % | ≈100 % |

Les quatre verdicts « non établie » de v1 à v4 sont compatibles avec un effet
réel de l'ordre de 20 points dans un sens ou dans l'autre. Ils ne sont
informatifs que contre des effets très grands. Le v5 est le premier résultat
nul informatif : il exclut un effet ≥ 15 points de placement du roll.

## Observations transversales

- **Sensibilité au format.** En v1, retirer tous les twists (transport-only)
  a fait chuter l'orientation exacte de 100 % à 41,7 % à 24 unités, 0 seed en
  faveur et 7 contre. En v2, expliciter la règle Global-up a coûté 28 points.
  Les deux effets sont plus grands que le contraste géométrique recherché.
  Voir la [note a posteriori du pilote v1](h1-luna-pilot.md#note-a-posteriori-sur-le-témoin-transport-only).
- **Erreurs persistantes.** En v3, les huit derniers tours d'un épisode sont
  presque toujours tous corrects ou tous faux ; 174 des 234 tours erronés sont
  compatibles avec la propagation d'une estimation déjà fausse
  ([revue de l'ablation](ablation-review.md)).
- **La mémoire des landmarks casse avant la géométrie.** Sur huit quêtes en
  mondes générés, sept ouvrent tous les coffres mais cinq déclarent le départ
  dans une mauvaise salle : le modèle a réécrit ses notes et perdu le landmark
  initial, en n'utilisant jamais plus de 16 % du scratchpad autorisé
  ([quest-smoke-v1](quest-smoke-v1-results.md)).
- **Le budget de raisonnement domine.** À stimuli identiques, passer de
  l'effort `low` à `medium` ajoute environ 20 points de pose exacte dans les
  trois bras de v5. Les niveaux observés à `low` dans v1 à v5 sont un plancher
  du budget, pas du modèle. Un seul modèle a été testé.
- **La dimension n'est pas le goulot.** Sur 100 seeds appariées, la même
  séquence d'une vingtaine de quarts de tour est suivie aussi bien dans Z⁴,
  où le modèle n'a aucune intuition et où le quatrième axe n'existe que par le
  prompt, que dans Z³ ; un effet ≥ 15 points est exclu, et l'orientation
  finale est même plus souvent exacte en 4D (exploratoire). Le bras 3D en
  langage générique avec 8 twists reste à 53,5 %, loin des 78 à 84 % de v5
  `medium` : la charge de twists ou le langage pèsent plus que la dimension
  ([nd-v1](nd-pose-v1-results.md)).

## Runs de développement et contrôles

Les répertoires `*-dev-*`, `*-control-*`, `*-exact-*` et `*-ignore-roll-*`
sont des vérifications techniques ou mécaniques. Ils n'entrent dans aucune
inférence. Les répertoires `h1-luna-openrouter-001` et `002` sont les parents
incomplets du run v1 final `003` ; leurs réponses y sont héritées.
