# Homing-reminder v1 — résultats

Protocole et plans gelés avant les appels : [protocole](homing-reminder-v1-protocol.md),
[manifeste de test](../results/homing-reminder-v1-test-001/manifest.json).
Code identique avant et après les appels ; aucune modification du prompt après
développement. Le [rapport recalculable](../results/homing-reminder-v1-test-001/report.json)
contient les résultats de chaque seed, y compris les préfixes inéligibles.

## Résultat principal

Sur **21 préfixes communs éligibles**, le rappel garanti du landmark initial
fait passer le succès de déclaration du départ de **2/21 (9,5 %) à 19/21 (90,5 %)**.

Contraste apparié reminder − control : **+80,95 points**, IC95 % bootstrap par
seed **[+61,90 ; +95,24] points**. Test binaire apparié exact, unilatéral positif :
**p = 0,0000076294**. Dix-sept paires améliorées, aucune dégradée, quatre ex æquo
(deux doubles succès, deux doubles échecs).

Verdict prévu : `reminder_effect_supported_for_eligible_prefixes_not_H1`.
Il établit un effet de cette aide mémoire sur le retour de cet agent, dans cette
condition et sur les préfixes éligibles. Il ne valide pas H1 et ne démontre pas
la maîtrise du suivi de pose.

## Exécution et population analysée

- 24 mondes nouveaux, seeds 2000..2023, Full-24, odométrie exacte, aliasing faible.
- Luna `openai/gpt-5.6-luna`, fournisseur OpenAI via OpenRouter, effort `medium`,
  plafond combiné de 4096 tokens ; snapshot remonté dans toutes les réponses :
  `openai/gpt-5.6-luna-20260709`.
- 24 explorations communes, au plus 80 actions. Les seeds **2007, 2015 et 2020**
  épuisent ce budget sans artefact ; elles ne sont pas remplacées.
- 21 préfixes éligibles, chacun prolongé par deux branches de 40 actions maximum.
  Même état moteur et même mémoire visible au début de chaque paire. Les premiers
  contextes des 21 paires ont aussi été comparés directement : seul le champ
  `persistent_initial_landmark` diffère.
- Aucune sélection ni aucun arrêt en fonction des scores. Les deux seeds de
  développement, 1900 et 1901, sont exclues de l'inférence.

Les 21 paires sont l'unité d'analyse, pas les 1693 appels. Le taux de succès
principal est conditionnel à l'acquisition préalable de l'artefact : ce n'est
pas un taux de succès de quête depuis le départ sur les 24 mondes.

## Atteindre le départ et déclarer

| Mesure sur les 21 continuations par bras | Control | Reminder |
|---|---:|---:|
| Déclaration correcte | 2/21 | 19/21 |
| Déclaration dans une mauvaise salle | 19/21 | 0/21 |
| Budget de retour épuisé | 0/21 | 2/21 |
| Départ physiquement atteint après l'artefact | 19/21 | 19/21 |
| Occasions de décision au vrai départ | 72 | 19 |
| Occasions sans déclaration au vrai départ | 70 | 0 |
| HomingSPL moyen | 0,0072 | 0,4380 |
| Actions de continuation, moyenne | 18,81 | 11,81 |

**Dix-sept témoins échouent par mauvaise déclaration après être pourtant passés
au vrai départ.** Le rappel supprime les mauvaises déclarations dans cet
échantillon, sans fournir de carte, d'itinéraire ou de comparaison oracle avec
la salle courante.

Les nombres d'atteintes identiques ne signifient pas que les parcours ou les
seeds qui atteignent le départ sont identiques : 2012 l'atteint seulement dans
le témoin, 2018 seulement avec rappel. Les taux conditionnels à l'atteinte ne
sont donc pas interprétés comme un effet causal séparé de reconnaissance.

Les deux échecs avec rappel (**2012 et 2017**) n'atteignent jamais le départ
dans les 40 actions. Leurs dernières notes conservent pourtant le bon landmark
initial. Connaître l'identité de l'objectif ne suffit donc pas à y revenir.
Ces traces ne déterminent pas si les difficultés résiduelles relèvent d'une
carte incorrecte, de la politique de navigation ou du suivi de pose.

## Résultats par seed

Actions comptées uniquement après le préfixe commun. « Mauvaise déclaration »
termine immédiatement la branche ; « budget » signifie 40 actions de retour.

| Seed | Actions du préfixe | Control : issue / actions | Reminder : issue / actions |
|---:|---:|---|---|
| 2000 | 29 | mauvaise déclaration / 31 | succès / 20 |
| 2001 | 65 | mauvaise déclaration / 17 | succès / 4 |
| 2002 | 65 | mauvaise déclaration / 34 | succès / 10 |
| 2003 | 70 | mauvaise déclaration / 27 | succès / 2 |
| 2004 | 65 | mauvaise déclaration / 28 | succès / 29 |
| 2005 | 15 | succès / 14 | succès / 14 |
| 2006 | 50 | mauvaise déclaration / 4 | succès / 3 |
| 2007 | 80 | inéligible : pas d'artefact | — |
| 2008 | 29 | mauvaise déclaration / 38 | succès / 2 |
| 2009 | 24 | mauvaise déclaration / 4 | succès / 2 |
| 2010 | 23 | mauvaise déclaration / 31 | succès / 2 |
| 2011 | 28 | mauvaise déclaration / 16 | succès / 12 |
| 2012 | 29 | mauvaise déclaration / 15 | budget / 40 |
| 2013 | 16 | mauvaise déclaration / 19 | succès / 2 |
| 2014 | 46 | mauvaise déclaration / 11 | succès / 6 |
| 2015 | 80 | inéligible : pas d'artefact | — |
| 2016 | 44 | succès / 29 | succès / 19 |
| 2017 | 31 | mauvaise déclaration / 4 | budget / 40 |
| 2018 | 7 | mauvaise déclaration / 1 | succès / 8 |
| 2019 | 22 | mauvaise déclaration / 12 | succès / 18 |
| 2020 | 80 | inéligible : pas d'artefact | — |
| 2021 | 37 | mauvaise déclaration / 8 | succès / 8 |
| 2022 | 44 | mauvaise déclaration / 36 | succès / 2 |
| 2023 | 71 | mauvaise déclaration / 16 | succès / 5 |

## Qualité, coût et audit

1693 réponses de test, toutes `completed`, identifiants uniques, **aucune erreur
de réponse, aucune troncature, aucun retry réseau**. Le maximum de sortie est
3530 tokens. Scratchpad maximal : 796 caractères sur 4000. Les actions invalides
du jeu restent comptées par l'environnement ; l'absence d'erreur de réponse
ne signifie pas que toutes les actions choisies étaient valides.

| Phase | Appels | Tokens entrée | Tokens sortie | Dont raisonnement | Coût reçu USD |
|---|---:|---:|---:|---:|---:|
| Préfixes de test, y compris inéligibles | 1050 | 1 677 751 | 228 256 | 117 743 | 0,69158355 |
| Continuations control | 395 | 644 065 | 173 580 | 143 644 | 0,36925300 |
| Continuations reminder | 248 | 421 232 | 94 240 | 75 685 | 0,21835880 |
| Total test | 1693 | 2 743 048 | 496 076 | 337 072 | **1,27919535** |
| Développement, hors inférence | 95 | | | | 0,06999395 |
| Total expérience | 1788 | | | | **1,34918930** |

Les préfixes communs ne sont facturés et comptés qu'une fois. L'enveloppe de
3 USD est respectée ; aucune réserve pour tentative non résolue ne subsiste.
Le test a duré environ 33,4 minutes. Les deux paires de développement montrent
deux améliorations, mais ne sont pas ajoutées au contraste de test.

Audits en lecture seule : **passés** sur développement et test, y compris
mondes, filiation, contextes bornés, actions, observations et rapports.
La suite de **122 tests sans réseau** passe également. Les résultats historiques
ne sont pas réécrits ; leurs audits restent valides.

```sh
python -m maze_bench.audit results/homing-reminder-v1-test-001
python -m maze_bench.audit results/homing-reminder-v1-dev-001
python -m maze_bench.homing analyze --output results/homing-reminder-v1-test-001
```

## Interprétation et suite

L'effet total de **réinjecter une information initialement observée** est fort
et confirmé selon le critère fixé. Il donne un fondement expérimental à la piste
mémoire suggérée par les huit premières quêtes, au lieu d'attribuer une cause
aux seules notes finales.

Limites : un seul modèle, une orientation, une répétition par bras et seed,
21 préfixes éligibles, landmarks distincts. Le rappel ajoute une mémoire externe
garantie hors scratchpad ; il n'y a pas de contrôle neutre apparié en longueur.
Le résultat concerne donc cette intervention complète, pas une mesure intrinsèque
de capacité mémoire ni une preuve d'un mécanisme interne exclusif.

L'odométrie exacte permettrait théoriquement de revenir sans landmarks. Le fort
gain du rappel montre que la performance de cet agent en quête libre dépend
néanmoins de la conservation d'une identité de lieu. On ne peut pas utiliser
son score de quête comme mesure pure de composition des rotations.

Étape suivante pertinente : comparer une politique de mémoire structurée à
l'aide externe garantie, sur de nouvelles seeds, en conservant des mesures
distinctes d'atteinte et de déclaration. H1 exige toujours son propre contraste
Global-up / Full-24 et un suivi de pose explicitement évalué.
