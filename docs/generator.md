# Générateur procédural de mondes (`maze-gen-v1`)

Ajouté le 2026-09-09. Le générateur produit des mondes validés par le moteur
(`World`) à partir d'une seed et d'une configuration, sans dépendre de H1.
Il remplace les deux fixtures manuelles pour les expériences à plusieurs
mondes ; les fixtures restent utilisées par la démonstration et les tests.

```sh
python -m maze_bench.generate show --seed 7
python -m maze_bench.generate select --seed-start 1000 --count 16 --output results/seeds-v1.json
python -m maze_bench baseline --seed 7 --orientation global-up
python -m maze_bench play --seed 7 --orientation full-24
```

## Algorithme

Tout est tiré de `random.Random(f"maze-gen-v1:{seed}:{attempt}")`.

1. **Arbre de salles.** Départ `R0` en `(0,0,0)`. Tant que le nombre de
   salles est inférieur à `rooms`, choisir une salle source, tirer une
   longueur dans `[min_length, max_length]`, puis marcher sur le réseau Z³ en
   évitant les cellules occupées (salles, intérieurs de couloirs, cellules de
   la marche) et en restant dans `|x|,|y|,|z| ≤ extent`. La première direction
   ne peut pas être une sortie déjà utilisée par la source. La cellule finale
   devient une nouvelle salle.
2. **Boucles.** `loops` couloirs supplémentaires : marche depuis une salle qui
   s'arrête dès qu'elle peut entrer dans une autre salle par une direction de
   sortie libre. Deux salles ne sont jamais reliées par deux couloirs.
3. **Twists.** Chaque segment reçoit un twist de signe aléatoire avec
   probabilité `twist_probability` (0,30 par défaut, comme les sondes).
4. **Quête.** Key 1 dans la salle la plus éloignée du départ (distance en
   couloirs). Les coffres sur d'autres salles que le départ et la salle de
   clé ; Chest 1 est le plus éloigné du départ, le dernier coffre (artefact)
   le plus proche. C'est une heuristique pour rendre probables les rencontres
   anticipées de coffres ; l'éligibilité réelle des événements de rappel
   reste décidée par l'environnement.
5. **Landmarks.** Descriptions distinctes tirées sans remise parmi 1 920
   combinaisons adjectif × matériau × objet. Aliasing faible uniquement.
6. **Validation.** `World` vérifie salles distinctes, intérieurs disjoints,
   sorties non ambiguës, connexité et chaîne de coffres. Le générateur vérifie
   ensuite `max ≤ 12` et `mean ≤ 6` déplacements unitaires par couloir.

Une tentative qui échoue (marche coincée, boucles impossibles, bornes de
longueur) passe à `attempt + 1`, jusqu'à `max_attempts`. Le numéro de tentative
est enregistré dans le `record` du monde. Après épuisement, `generate_world`
lève une erreur explicite ; la seed n'est jamais changée silencieusement.

Sur les seeds 0 à 199 avec la configuration par défaut : aucune seed en échec,
14 seeds ont eu besoin d'une seconde tentative, longueur moyenne des couloirs
4,4, maximum 8, génération de 200 mondes en environ une seconde.

## Configuration par défaut

| Paramètre | Valeur | Rôle |
|---|---:|---|
| `rooms` | 10 | comme les fixtures |
| `chests` | 2 | Key 1 → Chest 1 → Key 2 → Chest 2 (artefact) |
| `loops` | 4 | 13 couloirs au total, contre 14 dans les fixtures |
| `min_length`, `max_length` | 1, 8 | longueur tirée uniformément |
| `max_corridor_length`, `max_mean_length` | 12, 6 | seuils de la spec, vérifiés |
| `twist_probability` | 0,30 | par segment |
| `extent` | 6 | boîte englobante |
| `max_attempts` | 20 | tentatives par seed |

## Sélection des seeds

`select_seeds` parcourt les seeds dans l'ordre à partir de `seed_start` et
accepte une seed si, et seulement si :

- la génération réussit ;
- l'agent de référence à carte exacte termine la quête sous Full-24 et sous
  Global-up (budget 400 actions) ;
- son parcours produit au moins `min_recall_events` événements de rappel
  (1 par défaut).

Aucun score de modèle de langage n'intervient. Toutes les seeds parcourues
sont listées, acceptées ou rejetées avec leur motif, dans le JSON produit. Sur
40 seeds testées, 3 n'ont produit aucun événement de rappel pour la baseline ;
la sélection sert donc surtout à écarter ces cas.

Le parcours de la baseline est identique sous Global-up et Full-24 pour tout
monde généré (égalités départagées dans le repère initial reconstruit), ce qui
préserve la propriété des fixtures utilisée par les comparaisons appariées.

## Mondes 4D (`maze-gen-nd-v1`, défaut depuis le 2026-10-06)

`GeneratorConfig(dimension=4)` est la configuration par défaut ; `dimension=3`
reproduit `maze-gen-v1` à l'identique (même flux aléatoire, mêmes mondes,
mêmes hashes ; seul le champ `dimension` s'ajoute à la configuration
enregistrée). Le générateur 4D suit le même algorithme, avec trois différences :

- flux aléatoire `random.Random(f"maze-gen-nd-v1:4:{seed}:{attempt}")`,
  départ en `(0,0,0,0)`, marches sur les 8 directions de Z⁴, boîte
  `|x|,|y|,|z|,|w| ≤ extent` ;
- un twist tire, après son signe, l'un des trois plans du monde orthogonaux à
  son segment. En 4D, l'espace orthogonal à forward contient trois plans : un
  signe local seul ne définit plus la rotation. Le twist est donc une rotation
  fixe du monde (« +a vers +b ») ; à l'aller le voyageur la subit, au retour il
  subit son inverse, au même rang dans l'ordre des événements qu'en 3D ;
- la sélection des seeds vérifie la baseline dans le seul mode `full-192`.

Le rendu de cette convention est vérifié contre le moteur 3D : convertis en
plans du monde, les rolls des couloirs 3D générés donnent, par le chemin n-D,
exactement les mêmes poses et la même odométrie que `geometry.py`, sur les 24
orientations de départ et dans les deux sens (`tests/test_nd_maze.py`).

Sur les seeds 0 à 99 en configuration par défaut : aucune seed en échec, 18
ont eu besoin d'une seconde ou troisième tentative, longueur moyenne des
couloirs 4,4, 17,7 twists par monde, quatrième axe utilisé dans les 100
mondes. La baseline termine les 100 quêtes ; 10 n'ont aucun événement de rappel.

## Tailles (`--size`)

| Taille | Salles | Coffres | Boucles | Budget de quête | Scratchpad | Baseline, médiane (p90) en 4D |
|---|---:|---:|---:|---:|---:|---|
| XS (défaut) | 10 | 2 | 4 | 80 | 4 000 | 21 (26) |
| S | 16 | 3 | 6 | 140 | 6 400 | 36,5 (45) |
| M | 24 | 4 | 10 | 200 | 9 600 | 54,5 (72) |
| L | 36 | 5 | 14 | 300 | 14 400 | 82,5 (99) |
| XL | 50 | 6 | 20 | 420 | 20 000 | 115,5 (132) |

XS est exactement la configuration par défaut. Les autres tailles gardent les
longueurs de couloir, les twists et l'étendue ; leur nom de monde prend le
suffixe `-S` à `-XL`. Le budget de quête vaut environ 3,7 fois la médiane de
la baseline (calibrée sur 30 mondes par taille, aucun échec de génération en
3D comme en 4D) et le scratchpad 400 caractères par salle. `h1 quest --size`
applique ces deux réglages sauf s'ils sont donnés explicitement ; au-delà de
400 actions, ajouter `--max-calls`.

## Disposition (`--layout`)

`compact` (défaut) est le générateur d'origine : la marche qui trace un couloir
choisit une direction au hasard à chaque case, d'où des couloirs courts et
sinueux (91 % des portions droites d'une case en M). `stretched` garde le même
nombre de salles mais trace des couloirs plus longs et plus droits :

| Paramètre | `compact` | `stretched` |
|---|---:|---:|
| Longueur tirée d'un couloir | 1 à 8 | 5 à 16 |
| Bornes vérifiées (max, moyenne) | 12, 6 | 28, 16 |
| Probabilité de continuer tout droit | 0 (marche aléatoire) | 0,8 |
| Twist par case | 0,30 | 0,10 |
| Boîte englobante | 6 | 12 |

Sur 20 mondes M : couloirs de 10,1 cases en moyenne (4,4 en `compact`), 3,2
rotations par couloir dont environ un twist (4,3 en `compact`), portions
droites courtes (1-2) / moyennes (3-4) / longues (5+) à 60 / 24 / 16 %, aucune
génération en échec, baseline médiane de 56 actions (55 en `compact`). Le nom
du monde prend le suffixe `-stretched`. `compact` est inchangé octet pour
octet ; seule M a été calibrée en `stretched`.

## Densité de landmarks (`--landmarks`)

| Mode | Salles avec landmark | Usage |
|---|---|---|
| `all` (défaut) | toutes, descriptions distinctes | aliasing faible ; reconnaître une salle suffit |
| `sparse` | départ + 20 % des autres salles (2 sur 10 en XS) | les autres salles sont indiscernables |
| `start-only` | départ seulement | se repérer exige l'odométrie et une carte |

Les salles sans landmark partagent toutes la même description, « A bare
chamber with no distinguishing feature. ». Le choix des salles marquées est
tiré **après** tout le reste du monde : pour une seed donnée, les trois modes
ont la même géométrie, les mêmes twists, la même quête et les mêmes landmarks
sur les salles marquées. Les comparaisons entre modes peuvent donc être
appariées par monde. Le mode `all` est inchangé octet pour octet ; les autres
ajoutent `-sparse` ou `-start-only` au nom du monde. Les coffres restent
visibles et numérotés dans toutes les salles qui en ont.

```sh
python -m maze_bench.generate show --seed 4000 --landmarks start-only
python -m maze_bench.h1 quest ... --seed 4000 --landmarks sparse --output results/...
```

## Variantes de quête (`--quest`, `--chest-labels`)

Ajoutées le 2026-10-13 pour retirer aux modèles les points d'ancrage que
fournissaient les coffres. Toutes deux sont décrites exactement dans le
prompt ; les valeurs par défaut (`chain`, `numbered`) laissent les mondes,
prompts et épisodes existants inchangés.

- **`--quest scattered`** : les clés ne sont plus dans les coffres. Chaque clé
  est posée dans une salle et ramassée en y entrant ; chaque coffre s'ouvre
  avec la clé de même numéro, dans n'importe quel ordre ; ouvrir le dernier
  coffre fermé donne l'artefact. Placement : coffres tirés dans la moitié du
  graphe la plus proche du départ, puis chaque clé sur la salle libre la plus
  éloignée de son coffre (ni le départ, ni une salle à coffre). Les coffres
  sont donc souvent rencontrés avant leurs clés, et les clés doivent être
  rapportées de loin.
- **`--chest-labels unlabeled`** : les coffres apparaissent comme « Chest »,
  sans numéro. Le modèle ne sait lequel c'est qu'en essayant ; sans la bonne
  clé, l'environnement répond « Invalid action: you do not hold the matching
  key. » et l'action est consommée. L'événement « You open Chest 3. » révèle
  le numéro après coup.

La géométrie ne change pas d'une variante à l'autre. L'agent de référence sait
jouer dans les quatre combinaisons (plusieurs clés portées, essais sur les
coffres anonymes mémorisés) ; sur 10 mondes M étirés sans repère, il réussit
toutes les variantes, de 29 à 63 actions en `chain` + `numbered` jusqu'à 42 à
97 en `scattered` + `unlabeled`, et en XL (6 mondes) de 128 à 187 actions
pour 420 autorisées dans la variante la plus dure.

## Ce que le générateur ne fait pas encore

- Pas d'odométrie bruitée ; l'aliasing fort se limite aux salles nues des modes `sparse` et `start-only`.
- Pas de contrôle de la difficulté au-delà des bornes de longueur : la
  distance du départ à la clé, le nombre de coudes ou de twists ne sont pas
  ciblés, seulement enregistrés.
- Pas de mode stabilisé (équivalent de Global-up) en 4D.
