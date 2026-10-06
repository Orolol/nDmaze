# nDmaze

Moteur Python de navigation égocentrique dans des labyrinthes en Z⁴ (par
défaut) ou Z³ (spec v0.3 et sa revue géométrique), avec des protocoles de
sondes pour mesurer la composition de pose par des modèles de langage. Python **3.12+**, aucune dépendance d'exécution.

## Démarrage

```sh
python -m unittest discover -q          # suite complète, sans réseau
python -m maze_bench demo --matrix      # rejeu de vérification du moteur
python -m maze_bench baseline --matrix  # agent déterministe à carte exacte
python -m maze_bench play --orientation full-24 --odometry exact
python -m maze_bench.power              # puissance simulée de la règle de décision
python -m maze_bench.generate show --seed 7   # monde 4D procédural validé, avec baseline
python -m maze_bench play --seed 7            # quête 4D (--dimension 3 pour Z³)
```

Le [mode d'emploi](docs/usage.md) décrit toutes les commandes, l'API minimale,
les runners LLM, la reprise après panne et l'audit. Les appels LLM lisent une
seule clé depuis `.env` (voir `.env.example`) ; aucune clé n'est journalisée.

## Ce que contient le dépôt

- `maze_bench/` : rotations entières du cube, couloirs avec twists réversibles,
  Global-up avec stabilisation explicite, renderer anglais exact et parser
  strict, environnement de quête, métriques, mémoire bornée, runners LLM,
  protocoles de sondes v1 à v5, audit en lecture seule, simulation de puissance,
  [générateur procédural de mondes](docs/generator.md) avec sélection
  auditable des seeds, et géométrie à n dimensions (`ndgeometry.py`, repères en
  permutations signées, 192 orientations en 4D) avec les
  [sondes de dimension Z³ / Z⁴](docs/nd-pose-v1-protocol.md).
- `tests/` : invariants géométriques sur les 24 orientations, environnement,
  sondes, reprise, audit, garde-fous contre les fuites de vérité terrain.
- `docs/` : [décisions d'implémentation](docs/decisions.md), protocoles et
  résultats de chaque pilote, [index des résultats](docs/RESULTS.md).
- `results/` : manifestes, réponses brutes et rapports de chaque run. Aucun
  run n'est jamais écrasé ; chacun est recalculable et auditable.

## État de l'hypothèse H1

H1 prédit qu'un modèle suit moins bien son orientation en Full-24 (rotations
libres avec twists) qu'en Global-up (up stabilisé). Les pilotes v1 à v3 sur
`openai/gpt-5.6-luna` à effort `low` ne l'ont pas établie ; le détail, les
coûts et les limites sont dans l'[index des résultats](docs/RESULTS.md).

Ces pilotes étaient sous-puissants : avec 8 à 16 seeds, la règle de décision
préenregistrée détectait un effet réel de 20 points dans moins de 40 % des cas
(`python -m maze_bench.power`). Un résultat nul n'y démontre donc pas l'absence
d'un effet modéré. Le [pilote v5](docs/roll-timing-v5-results.md), 100 seeds à
puissance fixée, exclut +15 points dans le sens attendu du contraste de placement
d'un roll, pas un effet de cette amplitude dans les deux sens. Il ne teste pas
H1. Sur ses sondes, passer de `low` à `medium` ajoute environ 20 points ; cette
comparaison descriptive ne se généralise pas automatiquement aux autres tâches.

Huit [quêtes complètes](docs/quest-smoke-v1-results.md) sur mondes générés
montrent un autre goulot : le modèle ouvre les coffres mais déclare le départ
dans une mauvaise salle, avec une confusion du landmark initial dans ses
notes. Ces observations ont motivé l'intervention ci-dessous ; à elles seules,
elles ne suffisent pas à départager erreurs de mémoire et de géométrie.

L'[expérience contrôlée de retour](docs/homing-reminder-v1-results.md) prolonge
24 nouveaux parcours communs par deux branches, avec ou sans rappel garanti du
landmark initial. Sur les **21 paires éligibles**, le succès passe de **2/21 à
19/21** : +80,95 points, IC95 % [+61,90 ; +95,24], p exact = 0,00000763.
L'aide mémoire a donc un effet démontré dans cette condition ; cela ne prouve
pas que le modèle maîtrise le suivi de pose et ne tranche pas H1.

Les [sondes de dimension](docs/nd-pose-v1-results.md) posent la même tâche
dans Z³ et dans Z⁴ (192 orientations, quatrième axe défini uniquement par le
prompt) avec un langage de rotation uniforme : sur 100 seeds appariées à
effort `medium`, un effet de dimension d'au moins 15 points est exclu, et
l'orientation finale est même plus souvent exacte en 4D. La dimension n'est
pas ce qui limite le modèle sur ce format.

Les [quêtes complètes en 4D](docs/quest-4d-v1-results.md), sur 16 mondes
Z⁴ et 16 mondes Z³ de taille XS, donnent la même acquisition de l'artefact
(13/16 dans chaque bras) ; le retour au départ échoue presque toujours dans
les deux (0/16 et 1/16). La 4D est désormais le labyrinthe par défaut.

Le générateur procédural de labyrinthes n'est plus conditionné à H1 : un
benchmark de navigation à mémoire bornée garde son intérêt que l'écart
Global-up / Full-24 existe ou non (voir [décisions](docs/decisions.md)).

## Reste à faire

Évaluation générale de navigation LLM à mémoire bornée au-delà du diagnostic de
retour, odométrie bruitée, aliasing fort, baseline à état de croyance, second modèle.
Aucune conclusion sur H1 n'est tirée des contrôles
mécaniques ni des parcours de vérification.
