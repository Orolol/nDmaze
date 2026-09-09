# Index des pilotes et résultats

Tous les pilotes utilisent `openai/gpt-5.6-luna` via OpenRouter, fournisseur
OpenAI unique, effort `low`, plafond combiné raisonnement + sortie de 4096
tokens, température omise, aucun outil. Chaque run est recalculable
(`analyze`) et auditable (`audit`) depuis ses réponses brutes.

| Pilote | Question | Plan | Critère principal | Résultat | IC95 % | p | Coût USD |
|---|---|---|---|---:|---|---:|---:|
| [v1](h1-luna-pilot.md) | Global-up vs Full-24, prompt générique | 12 seeds × 3 longueurs × 3 bras, 108 réponses | orientation exacte à 24 unités, GU − F24 | −25 pts | [−50 ; 0] | 1,000 | 0,203 |
| [v2](h1-disclosure-v2-results.md) | idem, règle d'orientation explicitée | 16 seeds × 2 rép. × 4 bras, 128 réponses | orientation, GU informé − F24 informé | −15,6 pts | [−40,6 ; +6,3] | 0,926 | 0,267 |
| [v3](h1-multiturn-v3-results.md) | suivi multi-tours, mémoire bornée K=4 | 8 seeds × 4 bras × 16 tours, 512 réponses | orientation moyenne tours 9–16, GU − F24 | +1,6 pt | [−53,1 ; +56,3] | 0,500 | 0,359 |
| [v4](roll-timing-v4-results.md) | placement d'un roll unique, Full-24 seul | 16 seeds × 2 rép. × 3 bras, 96 réponses | pose complète, late − early | −18,8 pts | [−46,9 ; +9,4] | 0,932 | 0,153 |
| [v5](roll-timing-v5-protocol.md) | réplication de v4 à puissance fixée | 100 seeds × 2 rép. × 3 bras, 600 réponses | pose complète, late − early | en cours | | | |

Coût cumulé v1 à v4 : environ 0,98 USD pour 844 réponses de test et de
développement.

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

Les quatre verdicts « non établie » sont compatibles avec un effet réel de
l'ordre de 20 points dans un sens ou dans l'autre. Ils ne sont informatifs que
contre des effets très grands.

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
- **Un seul modèle, un seul effort.** Les niveaux observés (50 à 80 %
  d'orientation exacte à 24 unités) ne se généralisent ni à d'autres modèles
  ni à d'autres efforts de raisonnement.

## Runs de développement et contrôles

Les répertoires `*-dev-*`, `*-control-*`, `*-exact-*` et `*-ignore-roll-*`
sont des vérifications techniques ou mécaniques. Ils n'entrent dans aucune
inférence. Les répertoires `h1-luna-openrouter-001` et `002` sont les parents
incomplets du run v1 final `003` ; leurs réponses y sont héritées.
