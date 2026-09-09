# Sondes de dimension — résultat : Z⁴ n'est pas plus dur que Z³

Date : 2026-09-09. **Un effet de dimension d'au moins 15 points sur la pose
complète est exclu.** Sur 100 seeds appariées, le modèle réussit aussi souvent
la même tâche de pose dans Z⁴ (192 orientations, 12 rotations élémentaires,
quatrième axe défini uniquement par le prompt) que dans Z³. L'orientation
finale est même plus souvent exacte en 4D, contraste exploratoire dans le sens
opposé à l'hypothèse D1. Ce résultat ne concerne pas H1 Global-up / Full-24.

Le [protocole](nd-pose-v1-protocol.md) a été fixé avant les appels ; le
[run de test](../results/nd-pose-v1-luna-test-001/report.md) est complet et
audité (`python -m maze_bench.audit results/nd-pose-v1-luna-test-001`).

## Contraste principal

Seeds `60000..60099`, deux répétitions par bras, **400 réponses**, modèle
`openai/gpt-5.6-luna` via OpenRouter, effort `medium`, plafond combiné 4096
tokens. Marches de 24 unités, 20,7 rotations en moyenne dont 8,3 twists,
identiques entre bras à un virage forcé près.

| Bras | Pose complète | Orientation | Position | Forward | Up | Valide |
|---|---:|---:|---:|---:|---:|---:|
| d3 (Z³) | 107/200 = 53,5 % | 62,0 % | 54,0 % | 65,5 % | 69,0 % | 96,5 % |
| d4 (Z⁴) | 110/200 = 55,0 % | 72,5 % | 55,5 % | 80,0 % | 82,5 % | 96,5 % |

Écart principal, pose complète, **d3 − d4 : −1,5 point**, IC95 % bootstrap
**[−11,5 ; +8,5]**, p unilatéral = **0,650**, 100 seeds appariées : 32 écarts
positifs, 34 négatifs, 34 nuls. Permutation Monte Carlo (10 000 tirages).
Conclusion préenregistrée : `dimension_effect_not_established`.

La borne supérieure de l'IC (+8,5 points) est sous l'effet minimal d'intérêt
(15 points), avec 91 % de puissance simulée pour cet effet. Le résultat nul est
informatif : à ce niveau de précision, passer de trois à quatre dimensions ne
coûte rien de mesurable au modèle.

Secondaires exploratoires non corrigés :

| Contraste | Métrique | Écart, points | IC95 %, points | p unilatéral | Seeds +/−/= |
|---|---|---:|---|---:|---|
| d3 − d4 | Orientation | −10,5 | [−20,5 ; −0,5] | 0,985 | 23 / 36 / 41 |
| d3 − d4 | Position | −1,5 | [−11,5 ; +8,5] | 0,652 | 32 / 34 / 34 |

L'orientation finale est plus souvent exacte en 4D qu'en 3D, et l'IC exclut
zéro dans ce sens. Ce contraste n'était pas le critère préenregistré et n'est
pas corrigé ; il n'autorise aucun verdict. Il suffit à écarter l'idée que la
4D dégrade le suivi de l'orientation.

## Lecture par rapport aux interprétations préenregistrées

Le protocole prévoyait la lecture « le modèle compose des rotations sans
intuition incarnée » à deux conditions : IC supérieur < 15 points, remplie,
et d3 ≥ 60 % de pose exacte, **non remplie** (53,5 %). Cette interprétation
reste donc conditionnelle. Les deux bras peuvent buter sur un facteur commun
qui masque un effet de dimension : la charge de twists (8,3 par marche, contre
au plus un roll dans v5), le langage générique, ou le budget de raisonnement.
Aucun des seuils d'alerte n'est atteint : d4 est loin d'un plancher (55 %),
et les réponses invalides sont à 3,5 % dans chaque bras (7 sur 200), sous le
seuil de 10 %.

Ce que le résultat établit néanmoins : le modèle n'a aucune intuition
spatiale de Z⁴, et il y compose des séquences de vingt quarts de tour aussi
bien qu'en Z³. La performance 3D à ce format ne doit donc pas grand-chose à
des priors incarnés ; elle est limitée par autre chose que la dimension.

## Descriptif

- **Tokens de raisonnement.** 1 725 par réponse en d3, 1 890 en d4 (+10 %),
  latence 14,0 s contre 18,9 s. Le modèle raisonne un peu plus en 4D, pas
  deux fois plus, alors que le groupe est huit fois plus grand.
- **Comparaison avec v5 à effort `medium`.** Les bras de v5 (langage
  yaw/pitch/roll, au plus un roll) atteignent 78 à 84 % de pose complète à 24
  unités ; le bras d3 ici, avec le langage générique et 8,3 twists, 53,5 %.
  Les deux différences sont confondues et les seeds diffèrent ; aucun test.
  Une version du protocole avec une probabilité de twist réduite séparerait
  l'effet du langage de celui de la charge de twists.
- **Coût.** 0,954 USD déclaré par le fournisseur pour les 400 réponses
  (0,0024 par réponse), plus 0,008 USD pour les 4 réponses de développement.
  Le solde OpenRouter est passé de 2,11 USD avant le run à 0,47 USD après,
  soit 1,64 USD : l'écart avec le coût déclaré n'est pas expliqué par ce run
  (une autre utilisation de la clé au même moment est possible). Le plafond
  fixé de 1,50 USD est respecté sur le coût déclaré, pas sur le solde.

## Contrôles et développement

- [`nd-pose-v1-exact-001`](../results/nd-pose-v1-exact-001/report.md) :
  intégrateur exact, 400/400 poses exactes dans les deux bras.
- [`nd-pose-v1-ignore-twist-001`](../results/nd-pose-v1-ignore-twist-001/report.md) :
  twists ignorés, 0 % de pose exacte, 7 % d'orientation exacte en d3 par
  coïncidence, 0 % en d4 : les twists comptent dans chaque stimulus.
- [`nd-pose-v1-luna-dev-001`](../results/nd-pose-v1-luna-dev-001/report.md) :
  seeds 300 et 301, 4 réponses, connexion et format à 4 axes vérifiés, coût
  unitaire 0,0020 USD, sous le seuil préenregistré de 0,00375 qui aurait
  réduit le plan à une répétition.

## Suite

Deux variantes séparent les facteurs confondus, chacune à 400 réponses
(environ 1 USD) : probabilité de twist ramenée à 0,1 pour rapprocher d3 des
niveaux de v5 et vérifier l'absence d'effet quand d3 dépasse 60 % ; noms
d'axes neutres (numérotés) dans les deux bras pour retirer tout mot familier.
Le crédit restant (0,47 USD) ne permet ni l'une ni l'autre pour l'instant.
