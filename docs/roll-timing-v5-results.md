# V5 — résultat de la réplication à puissance fixée

Date : 2026-09-09. **L'effet de placement du roll n'est pas établi, et un effet
d'au moins 15 points dans le sens attendu est exclu par l'intervalle de
confiance.** Le contraste observé va dans le sens opposé, comme en v4, mais il
est petit et compatible avec zéro. Ce résultat ne valide ni ne réfute H1
Global-up / Full-24 ; il clôt la question du placement d'un roll unique pour
ce modèle à ce niveau de précision.

Le [protocole](roll-timing-v5-protocol.md) a été fixé avant les appels. Stimuli,
prompt, bras, critère et analyse sont ceux de v4 ; seul le nombre de seeds
change, d'après la simulation de puissance.

## Contraste principal, effort `low`

[Run de test](../results/roll-timing-v5-luna-test-001/report.md) : 100 seeds
nouvelles `50000..50099`, deux répétitions par bras, **600 réponses**, modèle
`openai/gpt-5.6-luna`, effort `low`, plafond combiné 4096 tokens.

| Condition | Pose complète | Orientation | Position | Réponses valides |
|---|---:|---:|---:|---:|
| Roll avant le premier coude | 118/200 = 59,0 % | 76,5 % | 60,0 % | 200/200 |
| Même roll après le dernier déplacement | 106/200 = 53,0 % | 71,0 % | 59,0 % | 199/200 |
| Aucun roll | 128/200 = 64,0 % | 79,0 % | 66,0 % | 199/200 |

Écart principal, pose complète, **roll-late − roll-early : −6,0 points**,
IC95 % bootstrap **[−16,0 ; +3,5] points**, p unilatéral = **0,901**, 100
seeds appariées : 26 écarts positifs, 37 négatifs, 37 nuls. Permutation
Monte Carlo (10 000 tirages), les différences non nulles dépassant 16.

La borne supérieure de l'IC (+3,5 points) est inférieure à l'effet minimal
d'intérêt fixé (15 points). Avec 89 % de puissance simulée pour cet effet, le
résultat nul est ici informatif : il n'y a pas d'effet de cette taille dans le
sens attendu pour ce modèle et ces sondes.

Secondaires exploratoires non corrigés, effort `low` :

| Contraste | Métrique | Écart, points | IC95 %, points | p unilatéral |
|---|---|---:|---|---:|
| Late − early | Orientation | −5,5 | [−14,0 ; +3,0] | 0,914 |
| Late − early | Position | −1,0 | [−10,5 ; +8,0] | 0,626 |
| Aucun roll − early | Pose complète | +5,0 | [−4,0 ; +14,5] | 0,178 |
| Aucun roll − late | Pose complète | +11,0 | [+1,0 ; +21,0] | 0,024 |

Le dernier contraste est le seul dont l'IC exclut zéro. Il est exploratoire,
non corrigé pour cinq comparaisons, et n'était pas le critère préenregistré ;
il suggère au plus qu'un roll en fin de parcours coûte quelques points par
rapport à l'absence de roll. Il n'autorise aucun verdict.

## Comparaison descriptive avec v4

| Run | Seeds | Late − early, pose | IC95 % |
|---|---:|---:|---|
| v4 | 16 | −18,75 | [−46,9 ; +9,4] |
| v5 | 100 | −6,0 | [−16,0 ; +3,5] |

L'estimation v4 se contracte vers zéro avec six fois plus de seeds, comme
attendu pour une estimation bruitée. Aucun test n'est fait entre les deux runs.

## Condition exploratoire : effort `medium`

[Run](../results/roll-timing-v5-luna-medium-test-001/report.md) sur les seeds
`50000..50049`, mêmes stimuli, effort `medium`, **300 réponses**.

| Condition | Pose complète `medium` | Pose complète `low`, mêmes 50 seeds |
|---|---:|---:|
| Roll avant le premier coude | 81,0 % | 61,0 % |
| Même roll après le dernier déplacement | 78,0 % | 57,0 % |
| Aucun roll | 84,0 % | 65,0 % |

Late − early à effort `medium` : −3,0 points, IC95 % [−15,0 ; +9,0],
p = 0,742, 50 seeds. Même absence de signal.

Passer de `low` à `medium` ajoute environ 20 points de pose exacte dans les
trois bras, à stimuli identiques, sans changer l'ordre des bras. Ce gain concerne
les sondes v5 seulement ; il ne permet pas de caractériser les limites du modèle
sur les autres tâches. Cette comparaison est descriptive :
les deux runs partagent les seeds mais aucun test croisé n'était préenregistré.

## Qualité d'exécution

- 900 réponses `completed` sur les deux runs, 900 identifiants uniques,
  **aucun retry réseau**, aucune sortie tronquée (maximum 2767 tokens à `low`,
  3901 à `medium` pour un plafond de 4096).
- Deux frames invalides à `low` (`s50053-l24-r0-no-roll`,
  `s50037-l24-r1-roll-late`), conservées comme erreurs ; aucune à `medium`.
- Audit en lecture seule des deux runs : reproduction du plan, 200 puis 100
  paires early/late appariées, poses de référence indépendantes, rapports
  recalculés identiques : **passé**.
- Contrôles mécaniques sur le plan de test à 100 seeds :
  [exact](../results/roll-timing-v5-exact-001/report.md) 600/600 ;
  [ignore-roll](../results/roll-timing-v5-ignore-roll-001/report.md) 100 %
  sans roll et 0 % avec roll dans les deux bras.
- 105 tests automatisés passent. Code identique avant et après les appels.

## Coût

| Run | Réponses | Tokens entrée | Tokens sortie | Dont raisonnement | Coût reçu USD |
|---|---:|---:|---:|---:|---:|
| Développement `low` | 6 | 3 646 | 6 805 | 6 617 | 0,0088952 |
| Développement `medium` | 6 | 3 646 | 9 848 | 9 630 | 0,0125468 |
| Test `low` | 600 | 365 208 | 724 746 | 703 279 | 0,9427368 |
| Test `medium` | 300 | 182 556 | 457 224 | 446 491 | 0,5851800 |
| Total v5 | 912 | | | | **1,5493588** |

Le plafond de 3 USD fixé par le protocole est respecté. Le test `low` a duré
environ 20 minutes, le `medium` environ 15 minutes.

```sh
python -m maze_bench.audit results/roll-timing-v5-luna-test-001
python -m maze_bench.audit results/roll-timing-v5-luna-medium-test-001
python -m maze_bench.h1 analyze --output results/roll-timing-v5-luna-test-001
```

## Décision

Sur ces sondes et ce modèle, l'IC exclut un avantage late − early de +15 points
dans le sens attendu. Il ne démontre pas l'équivalence à ±15 points : −15 reste
dans l'IC. Ce diagnostic ne tranche pas H1 Global-up / Full-24. Deux enseignements
orientent la suite :

1. L'effort de raisonnement modifie nettement la performance de v5
   (+20 points de `low` à `medium`). Toute comparaison future entre conditions
   doit fixer l'effort et le rapporter comme paramètre principal.
2. Les anciens pilotes doivent être interprétés avec leurs IC observés, pas
   seulement leur faible puissance prévue. Un nouveau test de H1 doit fixer
   son effet minimal d'intérêt et dimensionner son propre protocole ; les
   100 seeds de v5 ne constituent pas une règle transférable à toutes les tâches.

Le générateur procédural et le protocole de navigation à mémoire bornée ne
dépendent plus de H1 (voir [décisions](decisions.md)).
