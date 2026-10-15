# nDmaze

Benchmark de navigation pour modèles de langage dans des labyrinthes en **4
dimensions** (Z⁴, par défaut) ou en 3D. Le modèle joue un agent qui explore,
ouvre des coffres dans l'ordre puis revient déclarer son point de départ, un
appel par action, avec une mémoire bornée. Python **3.12+**, aucune dépendance
d'exécution (le SDK `anthropic` n'est requis que pour le backend Anthropic).

## Démarrage

```sh
python -m unittest discover -q                       # suite complète, sans réseau
python -m maze_bench.generate show --seed 7300 --size XL --layout stretched --landmarks none
python -m maze_bench baseline --seed 7300 --size XL --layout stretched   # agent de référence
python -m maze_bench play --seed 7 --odometry topology-only              # jouer soi-même
```

Faire jouer un modèle sur la condition du benchmark :

```sh
python -m maze_bench.h1 quest --backend anthropic --model claude-opus-5-5 --reasoning-effort high \
  --seed 7300 --size XL --layout stretched --landmarks none --odometry topology-only \
  --purpose-statement --max-calls 500 --output results/my-run
scripts/run_quests.sh 4 my-prefix "7300 7301 7302" -- <mêmes options, sans --seed ni --output>
```

`scripts/run_quests.sh` lance plusieurs épisodes en parallèle avec un plafond
de dépense ; `scripts/detach.sh` les rend indépendants de la session qui les
lance, et `h1 quest-resume` reprend un épisode interrompu sans le relancer de
zéro. Le [mode d'emploi](docs/usage.md) décrit toutes les commandes ; les
clés API sont lues dans `.env` et ne sont jamais journalisées.

## La tâche

Un monde est un graphe de **salles** reliées par des **couloirs** tracés sur le
réseau Z⁴. Le modèle voit la salle où il se trouve (description, sorties en
directions locales forward, left, up, ana et leurs opposés, coffres visibles)
et, selon le mode, un récit de la traversée. Il répond par une action (`move`,
`open`, `declare_home`) et par des **notes de navigation** qui lui sont
rendues au tour suivant ; seules ces notes et les 4 dernières interactions
persistent. Quête : Key 1, puis chaque coffre dans l'ordre, l'artefact, et le
retour au départ. Une mauvaise déclaration du départ termine l'épisode en
échec.

Tout ce qui est dit au modèle est vrai : chaque dégradation de l'information
est annoncée dans le prompt.

### Leviers de difficulté

| Levier | Valeurs | Effet |
|---|---|---|
| Dimension | 4D `full-192` (défaut), 3D `full-24` / `global-up` | 192 ou 24 orientations |
| Taille `--size` | XS (10 salles, 2 coffres) à XL (50 salles, 6 coffres) | graphe, budget d'actions et notes à l'échelle |
| Disposition `--layout` | `compact` (défaut), `stretched` | couloirs courts et sinueux, ou longs et droits |
| Repères `--landmarks` | `all`, `sparse`, `start-only`, `none` | de toutes les salles reconnaissables à aucune ; en `none`, les coffres ouverts disparaissent |
| Odométrie `--odometry` | `exact`, `qualitative`, `topology-only` | récit exact, distances en catégories (court / moyen / long), ou aucun récit |
| Quête `--quest` | `chain` (défaut), `scattered` | clés dans les coffres, ou posées loin de leurs coffres, ouverture dans n'importe quel ordre |
| Coffres `--chest-labels` | `numbered` (défaut), `unlabeled` | coffres numérotés, ou anonymes : la bonne clé se découvre en essayant |

Détails : [générateur](docs/generator.md), [décisions](docs/decisions.md).

## Condition de benchmark : XL sans repère ni odométrie

C'est la première condition qui met en échec les meilleurs modèles testés.
Labyrinthe XL `stretched` (50 salles, 6 coffres, 420 actions, notes de
20 000 caractères), aucun landmark, Topology-Only. Le classement envisagé
porte d'abord sur la réussite, puis sur le nombre d'actions rapporté à
l'optimum omniscient du monde.

| Modèle | Mondes | Résultat | Coût |
|---|---|---|---:|
| `claude-opus-5-5` `high` | 7300 | échec : 6 coffres sur 6, départ non reconnu (boucle de 3 salles non détectée dès l'action 8) | 20,54 USD |
| `gpt-6-luna` `xhigh` | 7300, 7301, 7302 | 3 échecs : 0, 6 et 1 coffres ; aucune carte dans les notes | 1,04 USD |

Un épisode Opus et trois épisodes luna : ces résultats décrivent des
comportements, ils ne forment pas encore un classement. Détails :
[Opus](docs/topo-none-xl-v1-opus-results.md), [luna](docs/topo-none-xl-v1-luna-results.md).

### Ce qui y mène

Chaque cran a été ajouté parce que le meilleur modèle réussissait le précédent
(un épisode par condition sauf mention, [index complet](docs/RESULTS.md)) :

| Condition (4D) | Résultat |
|---|---|
| XS, landmarks partout, odométrie exacte | `gpt-6.1-sol` 4/4, `gpt-6-luna` 6/28, `gpt-5.6-luna` 1/32 retours réussis |
| XS à XL, avec ou sans landmark hors départ | `gpt-6.1-sol` 16/16 |
| M, landmark de départ seul, Topology-Only | `gpt-6.1-sol` 2/2 |
| M, aucun repère, odométrie exacte | Opus 5.5 : succès en 53 actions (prompt v3) |
| M étiré, aucun repère, distances qualitatives | Opus 5.5 : succès en 64 actions |
| M étiré, aucun repère, Topology-Only | Opus 5.5 : succès en 57 actions, par reconnaissance de graphe |
| **XL étiré, aucun repère, Topology-Only** | **Opus 5.5 et `gpt-6-luna` échouent** |

Sans repère ni odométrie, la 4D n'intervient plus que par le nombre de
directions et la structure des sorties opposées : le meilleur modèle
reconnaît les salles par des invariants de graphe (nombre de sorties, paires
de sorties opposées, liaisons), et c'est la fermeture de boucle qui casse en
XL.

## Prompts et modèles

Le prompt de quête est versionné et enregistré dans chaque manifeste. La
version **v4** (défaut) envoie un contexte compact et des notes en entrées
nommées que le modèle met à jour incrémentalement, pour réduire le coût. Elle
reprend la version v3, qui nomme le champ de mémoire `navigation_notes` et le
décrit comme un bref résumé de faits de navigation, à la suite de la réponse
d'Anthropic à un [signalement](docs/anthropic-refusal-report.md) : avec un
« scratchpad » libre, Claude Opus 5.5 refusait de nombreux appels
(`reasoning_extraction`). Les versions v1 et v2 restent rejouables pour les
runs anciens. Backends : OpenRouter (modèles OpenAI), API OpenAI, API
Anthropic (`--backend anthropic`, SDK officiel), Codex CLI.

## Ce que contient le dépôt

- `maze_bench/` : géométrie 3D (rotations du cube) et n-D (`ndgeometry.py`,
  192 orientations en 4D), couloirs avec twists réversibles, générateur
  procédural avec sélection auditable des seeds, environnement de quête,
  mémoire bornée, runners LLM, rejeu et audit en lecture seule, protocoles de
  sondes v1 à v5 et de dimension.
- `tests/` : invariants géométriques, contrôle croisé n-D / 3D sur toutes les
  traversées générées, environnement, générateur, rejeu, backends sans réseau.
- `docs/` : protocoles fixés avant chaque run, résultats, [décisions](docs/decisions.md),
  [index des résultats](docs/RESULTS.md).
- `results/` : manifestes, réponses brutes et rapports. Aucun run n'est
  écrasé ; chaque épisode se rejoue et se vérifie à l'identique.

## Historique : les sondes de pose et H1

Le projet a commencé par une hypothèse sur le suivi d'orientation en 3D (H1 :
moins bon en rotations libres qu'avec un « haut » stabilisé). Les pilotes v1
à v5 ne l'ont pas établie ; le pilote v5 (100 seeds) exclut un effet d'au moins
15 points du placement d'un roll, sans tester H1 lui-même. Les
[sondes de dimension](docs/nd-pose-v1-results.md) excluent un effet de 15 points
du passage de Z³ à Z⁴ sur la composition de rotations. Les premières quêtes
ont montré que la mémoire du départ, plus que la géométrie, limitait les
modèles ([rappel du landmark initial](docs/homing-reminder-v1-results.md) : de
2/21 à 19/21 retours réussis). Détails dans l'[index des résultats](docs/RESULTS.md).

## Reste à faire

- Classement : plusieurs mondes XL par modèle, métrique fixée avant les runs
  (réussite, puis actions rapportées à l'optimum), plus de modèles.
- Tester les variantes `scattered` et `unlabeled`, qui retirent les coffres
  comme repères ; autres pistes : salles de signature locale identique,
  petites boucles nombreuses, mémoire plus serrée.
- Baseline à état de croyance capable de jouer sans odométrie exacte.
