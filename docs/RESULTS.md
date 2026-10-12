# Index des pilotes et résultats

Tous les pilotes utilisent `openai/gpt-5.6-luna` via OpenRouter, fournisseur
OpenAI unique, plafond combiné raisonnement + sortie de 4096 tokens,
température omise, aucun outil. L'effort est `low`, sauf les conditions
explicitement marquées `medium`. Les sondes sont recalculables (`analyze`)
et auditables (`audit`) depuis leurs réponses brutes ; les quêtes disposent
également de traces permettant le rejeu des actions et du contexte.

| Pilote | Question | Plan | Critère principal | Résultat | IC95 % | p | Coût USD |
|---|---|---|---|---:|---|---:|---:|
| [v1](h1-luna-pilot.md) | Global-up vs Full-24, prompt générique | 12 seeds × 3 longueurs × 3 bras, 108 réponses | orientation exacte à 24 unités, GU − F24 | −25 pts | [−50 ; 0] | 1,000 | 0,203 |
| [v2](h1-disclosure-v2-results.md) | idem, règle d'orientation explicitée | 16 seeds × 2 rép. × 4 bras, 128 réponses | orientation, GU informé − F24 informé | −15,6 pts | [−40,6 ; +6,3] | 0,926 | 0,267 |
| [v3](h1-multiturn-v3-results.md) | suivi multi-tours, mémoire bornée K=4 | 8 seeds × 4 bras × 16 tours, 512 réponses | orientation moyenne tours 9–16, GU − F24 | +1,6 pt | [−53,1 ; +56,3] | 0,500 | 0,359 |
| [v4](roll-timing-v4-results.md) | placement d'un roll unique, Full-24 seul | 16 seeds × 2 rép. × 3 bras, 96 réponses | pose complète, late − early | −18,8 pts | [−46,9 ; +9,4] | 0,932 | 0,153 |
| [v5](roll-timing-v5-results.md) | réplication de v4 à puissance fixée | 100 seeds × 2 rép. × 3 bras, 600 réponses | pose complète, late − early | −6,0 pts | [−16,0 ; +3,5] | 0,901 | 0,943 |
| [v5 `medium`](roll-timing-v5-results.md#condition-exploratoire--effort-medium) | idem, effort `medium`, exploratoire | 50 seeds × 2 rép. × 3 bras, 300 réponses | pose complète, late − early | −3,0 pts | [−15,0 ; +9,0] | 0,742 | 0,585 |
| [quest-smoke-v1](quest-smoke-v1-results.md) | quête complète sur mondes générés, mémoire bornée, effort `medium` | 4 seeds × 2 orientations, 8 épisodes, 460 appels | descriptif, aucun critère | 1 succès, 5 mauvaises déclarations, 2 budgets épuisés | | | 0,332 |
| [homing-reminder-v1](homing-reminder-v1-results.md) | rappel du landmark initial après préfixe commun, Full-24, `medium` | 24 préfixes → 21 paires, 1693 appels | déclaration correcte, reminder − control | +80,95 pts | [+61,90 ; +95,24] | 0,00000763 | 1,279 |
| [nd-v1](nd-pose-v1-results.md) | même tâche de pose dans Z³ et Z⁴, langage de rotation uniforme, effort `medium` | 100 seeds × 2 rép. × 2 bras, 400 réponses | pose complète, d3 − d4 | −1,5 pt | [−11,5 ; +8,5] | 0,650 | 0,954 |
| [quest-4d-v1](quest-4d-v1-results.md) | quête complète en 4D (Z⁴, `full-192`) avec témoin 3D, taille XS, `medium` | 16 + 16 mondes générés, 32 épisodes, 1 896 appels | descriptif ; artefact acquis, d3 − d4 | 0 pt (13/16 et 13/16) ; succès 1/16 en 3D, 0/16 en 4D | | 1,000 | 1,434 |
| [quest-4d-v1 gpt-6-luna `high`](quest-4d-v1-gpt6-high-results.md) | mêmes 32 mondes XS, `openai/gpt-6-luna`, effort `high` | 15 + 13 épisodes complets (4 interrompus par le réseau), 1 915 appels | descriptif ; succès, apparié par monde avec gpt-5.6-luna | 6/28 contre 1/28 ; mondes discordants 6 / 1 | | 0,125 | 1,254 |
| [quest-4d-v1 gpt-6.1-sol `high`](quest-4d-v1-sol-high-results.md) | 4 mondes Z⁴ XS (4000–4003), `openai/gpt-6.1-sol`, effort `high` | 4 épisodes, 89 appels | descriptif, aucun critère | 4 succès sur 4, 19 à 25 actions (baseline 21 à 23) | | | 0,924 |
| [sizes-v1](sizes-v1-sol-results.md) | tailles XS à XL × landmarks partout / départ seul, Z⁴, `gpt-6.1-sol` `high` | 16 épisodes (2 mondes par taille, 1 en L et XL), 911 appels dont 3 épisodes interrompus relancés | descriptif, aucun critère | 16 succès sur 16, parcours proches de la baseline jusqu'en XL | | | 14,440 |
| [topology-m-v1](topology-m-v1-sol-results.md) | taille M en Topology-Only (aucune odométrie), landmarks partout / départ seul, Z⁴, `gpt-6.1-sol` `high` | 4 épisodes, 321 appels | descriptif, aucun critère | 4 succès sur 4, 65 à 91 actions (57 à 84 en odométrie exacte) | | | 5,708 |
| [none-m-v1](none-m-v1-opus-results.md) | taille M sans aucun repère (ni landmark ni coffre ouvert visible), odométrie exacte, `claude-opus-5-5` `high`, API Anthropic | 2 épisodes, 191 appels | descriptif, aucun critère | 1 succès (75 actions), 1 mauvais départ après 16 refus consécutifs ; 38 appels refusés sur 191. Addenda sur 7100 : prompt v2, 71 refus sur 138, échec ; **prompt v3, 0 refus sur 53, succès en 53 actions** | | | 14,787 (calculé) |
| [hard-m-v1](hard-m-v1-opus-results.md) | M étiré (couloirs longs et droits), sans repère, odométrie qualitative (distances court / moyen / long), `claude-opus-5-5` `high`, prompt v3 | 1 épisode, 64 appels | descriptif, aucun critère | succès en 64 actions (optimum 23, baseline exacte 47), 0 refus ; dérive détectée et compensée par la structure | | | 3,068 (calculé) |
| [topo-none-m-v1](topo-none-m-v1-opus-results.md) | même monde que hard-m-v1, mais Topology-Only (ni rotations ni distances), `claude-opus-5-5` `high` | 1 épisode, 57 appels | descriptif, aucun critère | succès en 57 actions, 0 refus ; reconnaissance de graphe par degré et paires de sorties opposées | | | 1,940 (calculé) |
| [topo-none-xl-v1](topo-none-xl-v1-opus-results.md) | XL étiré (50 salles), sans repère, Topology-Only, `claude-opus-5-5` `high` | 1 épisode, 420 appels | descriptif, aucun critère | **échec** : 6 coffres ouverts, budget épuisé ; boucle de 3 salles non détectée dès l'action 8, départ pris pour une autre salle ; passe 11 fois par le départ sans le déclarer | | | 20,536 (calculé ; plafond de 15 dépassé, garde-fou corrigé) |
| [topo-none-xl-v1 luna](topo-none-xl-v1-luna-results.md) | même condition XL, `openai/gpt-6-luna` effort `xhigh` | 3 épisodes (7300-7302), 1 260 appels | descriptif, aucun critère | 3 échecs : 0, 6 et 1 coffres ; 26 passages au départ sans déclaration (7301) ; notes sans carte | | | 1,040 |

Tous appels LLM archivés, y compris développement et runs incomplets conservés :
**9 923 réponses uniques, 29,1338453 USD** de coûts remontés par le fournisseur, et
923 réponses Anthropic (none-m-v1 et addenda, hard-m-v1, topo-none-m-v1, topo-none-xl-v1), 40,3318 USD calculés au prix catalogue.
Les réponses héritées des reprises sont dédupliquées par identifiant. Les sondes de
dimension nd-v1 (404 réponses, 0,9622020 USD) et quest-4d-v1 (1 976 réponses
dont 80 de développement, 1,5139987 USD) ses variantes gpt-6-luna (1 995
réponses, 1,2986822 USD) et gpt-6.1-sol (89 réponses, 0,924175 USD), ainsi que sizes-v1
(911 réponses, 14,43998 USD) et topology-m-v1 (321 réponses, 5,70787 USD), y sont incluses. Avant
homing-reminder v1, ce même périmètre comptait 2 439 réponses et 2,937748 USD ;
l'ancien total de 2 216 réponses / 2,86 USD n'incluait pas tous les appels techniques.

## Puissance des pilotes

Puissance simulée de la règle préenregistrée (IC95 % bootstrap > 0 et p
unilatéral ≤ 0,05), bras de référence à 75 % de réussite, sans corrélation
intra-seed. Reproduction : `python -m maze_bench.power --reference-rate 0.75`.

Ce sont des scénarios Bernoulli simplifiés, pas des estimations de la puissance
effective de chaque ancien pilote. En particulier, ils ne modélisent pas les
scores moyens multi-tours de v3 ni leur dépendance temporelle.

| Pilote | Seeds × répétitions | Effet 10 pts | 20 pts | 30 pts | 40 pts |
|---|---|---:|---:|---:|---:|
| v1 | 12 × 1 | 4 % | 10 % | 21 % | 42 % |
| v2, v4 | 16 × 2 | 13 % | 40 % | 67 % | 90 % |
| v3 | 8 × 1 | 1 % | 4 % | 10 % | 20 % |
| v5 | 100 × 2 | 49 % | ≈100 % | ≈100 % | ≈100 % |

La faible puissance simulée ne rend pas les résultats observés non informatifs.
Les IC publiés de v1, v2 et v4 excluent déjà +20 points dans le sens attendu ;
v3 reste très incertain. V5 précise le diagnostic de placement du roll : son IC
exclut +15 points dans le sens attendu, mais contient encore −15 points.
Ce n'est ni une équivalence à ±15 points, ni un test de H1 Global-up / Full-24.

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
- **Confusion du départ dans les notes.** Sur huit quêtes en
  mondes générés, sept ouvrent tous les coffres mais cinq déclarent le départ
  dans une mauvaise salle : le modèle a réécrit ses notes et perdu le landmark
  initial, en n'utilisant jamais plus de 16 % du scratchpad autorisé
  ([quest-smoke-v1](quest-smoke-v1-results.md)). Cela a motivé l'intervention
  contrôlée ci-dessous ; le suivi de pose n'est pas mesuré séparément dans ces quêtes.
- **Effet confirmé du rappel sur le retour.** Sur 21 préfixes communs nouveaux,
  le rappel garanti du landmark initial fait passer la déclaration correcte de
  2/21 à 19/21. Dix-sept témoins échouent après être pourtant passés au départ.
  Cette intervention valide un levier de mémoire pour cet agent, pas la maîtrise
  géométrique ni H1 ([homing-reminder-v1](homing-reminder-v1-results.md)).
- **Sensibilité à l'effort de raisonnement dans v5.** À stimuli identiques, passer de
  l'effort `low` à `medium` ajoute environ 20 points de pose exacte dans les
  trois bras de v5. Ce résultat descriptif ne démontre ni un effet identique
  sur v1 à v3, ni une domination générale sur les facteurs géométriques.
  Un seul modèle a été testé.
- **La quête complète tient en 4D ; le retour échoue comme en 3D.** Sur 16
  mondes XS par bras, l'artefact est acquis dans 13 épisodes en Z⁴ comme en Z³,
  mais un seul épisode sur 32 déclare le bon départ ; 14 des 25 autres
  porteurs d'artefact repassent par le départ sans le déclarer
  ([quest-4d-v1](quest-4d-v1-results.md)). Descriptif, mondes non appariés.
  Sur les mêmes mondes, `gpt-6-luna` à effort `high` réussit le retour dans
  6 épisodes complets sur 28 et note plus souvent le landmark de départ
  ([variante](quest-4d-v1-gpt6-high-results.md), exploratoire). `gpt-6.1-sol` à
  effort `high` réussit 4 quêtes sur 4 en 19 à 25 actions, avec une carte 4D
  explicite dans ses notes ([essai](quest-4d-v1-sol-high-results.md)), et
  réussit encore 16 quêtes sur 16 jusqu'à 50 salles, avec ou sans landmarks
  ([sizes-v1](sizes-v1-sol-results.md)). Sans aucune odométrie, il réussit
  encore 4 quêtes M sur 4 en identifiant les salles par des invariants de
  graphe ([topology-m-v1](topology-m-v1-sol-results.md)).
- **Pas d'effet de dimension mesurable sur les sondes de pose.** Sur 100 seeds
  appariées à effort `medium`, la même séquence d'une vingtaine de quarts de
  tour est suivie aussi bien dans Z⁴, où le quatrième axe n'est défini que par
  le prompt, que dans Z³ ; un effet ≥ 15 points est exclu. L'orientation finale
  est plus souvent exacte en 4D (exploratoire, non corrigé). Le bras 3D en
  langage générique avec 8 twists reste à 53,5 %, sous les 78 à 84 % de v5
  `medium` ; langage et charge de twists sont confondus
  ([nd-v1](nd-pose-v1-results.md)). Ces sondes sont en un appel, sans
  navigation.

## Runs de développement et contrôles

Les répertoires `*-dev-*`, `*-control-*`, `*-exact-*` et `*-ignore-roll-*`
sont des vérifications techniques ou mécaniques. Ils n'entrent dans aucune
inférence. Les répertoires `h1-luna-openrouter-001` et `002` sont les parents
incomplets du run v1 final `003` ; leurs réponses y sont héritées.
