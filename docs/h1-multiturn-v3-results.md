# H1 v3 — résultats du pilote Luna multi-tours

**H1 reste non établie.** Le suivi multi-tours est difficile dans les deux
orientations, sans dégradation spécifique à Full-24 démontrée par ce pilote.
L'intervalle de confiance est très large : ce n'est pas une preuve d'équivalence.

Le [protocole](h1-multiturn-v3-protocol.md) a été fixé avant les appels.
Le [run de test](../results/h1-v3-luna-test-001/report.md) contient 512 réponses,
32 épisodes complets, 8 seeds nouvelles × 4 bras × 16 traversées. Le
[développement](../results/h1-v3-luna-dev-001/report.md) contient 64 réponses sur
la seed 200, exclues de l'inférence. Aucun prompt, stimulus ou critère n'a changé
entre développement et test. Les résultats v1/v2 restent séparés et inchangés.

## Critère principal fixé

Orientation exacte moyenne aux tours **9 à 16**, Global-up borné − Full-24 borné.

| Orientation | Mémoire bornée, K=4 | Historique complet |
|---|---:|---:|
| Global-up | 37,500 % | 18,750 % |
| Full-24 | 35,938 % | 18,750 % |

Écart principal : **+1,5625 point**, IC95 % bootstrap **[−53,125 ; +56,250] points**,
test apparié unilatéral p = **0,500**. Sur les 8 seeds : 3 écarts positifs,
3 négatifs, 2 nuls. Les tours sont moyennés au sein de chaque épisode avant
l'inférence par seed ; ils ne constituent pas 128 réplications indépendantes.

| Seed | Global-up borné | Full-24 borné | Écart, points |
|---:|---:|---:|---:|
| 30000 | 0 % | 0 % | 0 |
| 30001 | 100 % | 0 % | +100 |
| 30002 | 0 % | 100 % | −100 |
| 30003 | 0 % | 62,5 % | −62,5 |
| 30004 | 0 % | 100 % | −100 |
| 30005 | 100 % | 25 % | +75 |
| 30006 | 0 % | 0 % | 0 |
| 30007 | 100 % | 0 % | +100 |

La variabilité entre épisodes est importante. Par exemple, les huit derniers
tours de chaque épisode Global-up borné sont soit tous corrects, soit tous
incorrects en orientation. Cette persistance des erreurs justifie de ne pas
traiter les tours comme indépendants ; elle n'identifie pas à elle seule leur cause.

## Mesures secondaires, exploratoires

| Condition | Orientation tous tours | Position tous tours | Pose tous tours | Orientation finale |
|---|---:|---:|---:|---:|
| Global-up borné | 63,28 % | 46,09 % | 44,53 % | 37,50 % |
| Global-up complet | 50,00 % | 47,66 % | 43,75 % | 25,00 % |
| Full-24 borné | 52,34 % | 46,09 % | 45,31 % | 37,50 % |
| Full-24 complet | 51,56 % | 34,38 % | 32,81 % | 12,50 % |

Contrastes sur l'orientation moyenne des tours 9–16 :

| Contraste | Écart, points | IC95 %, points | p unilatéral exploratoire |
|---|---:|---|---:|
| Global-up − Full-24, historique complet | 0,00 | [−32,81 ; +26,56] | 0,5625 |
| Complet − borné, Global-up | −18,75 | [−59,38 ; +18,75] | 0,84375 |
| Complet − borné, Full-24 | −17,19 | [−43,75 ; +1,56] | 0,9375 |
| Interaction des effets de contexte, Global-up − Full-24 | −1,56 | [−53,13 ; +53,13] | 0,53125 |

L'historique complet ne sauve pas le suivi dans cet échantillon. Les valeurs
moyennes sont inférieures, mais ces contrastes ne démontrent pas un effet négatif
du contexte complet : ils sont exploratoires, sans correction multiple, et les
tests unilatéraux fixés testent un gain, pas une dégradation choisie après coup.

## Exécution et audit

Modèle `openai/gpt-5.6-luna`, routeur OpenRouter, upstream unique OpenAI pour
les 512 réponses, aucun fallback ni outil. Effort `low`, plafond combiné
raisonnement/sortie 4096 tokens, température omise. Comme pour v1/v2, le slug du
routeur est audité ; aucun snapshot upstream immuable supplémentaire n'est garanti.

L'adaptateur stateless existant a été conservé après vérification avec OpenAI Docs,
voir la [référence Responses](https://developers.openai.com/api/reference/cli/resources/responses/methods/create).
Il ne lie pas les appels par conversation ou previous_response_id. Aucun
raisonnement interne n'est réinjecté ; le scratchpad reste une sortie visible.

- 512 réponses reçues, toutes `completed`, maximum 2329 tokens générés sur un tour.
- 2 frames invalides (forward/up colinéaires), soit 0,39 % des réponses :
  `s30006-full-24-bounded`, tour 6 ; `s30000-global-up-bounded`, tour 12.
  Elles sont comptées en erreur, anciennes notes conservées, sans nouvel essai.
- Aucun dépassement du scratchpad ; notes observées ≤ **95 caractères**, pour
  une limite de 4000. La capacité mémoire n'est donc pas saturée dans ce pilote.
- Historique effectivement transmis : au plus 4 interactions dans les bras
  bornés, jusqu'à 15 dans les bras complets. Les anciens scratchpads sont absents.
- 520 tentatives réseau pour 512 réponses : 8 `SSLEOFError`, chacune récupérée
  au premier retry autorisé. Aucun run interrompu, aucun tour reçu resamplé.
- 512 identifiants de réponse uniques ; audit indépendant des 512 poses de
  préfixe, reconstruction exacte des 512 contextes publics, rapport recalculé
  identique au rapport sauvegardé. Audit en lecture seule : **passé**.
- **94 tests passent** ; matrices de démonstration (8 conditions/scénarios) et
  baseline exacte (4) réussies. Audits des résultats historiques v1/v2 passés.

Le [contrôle exact](../results/h1-v3-exact-control-001/report.md) atteint 100 % de
pose correcte sur les 512 tours en utilisant uniquement mouvements publics et
ses propres notes. Le [contrôle qui ignore les rolls](../results/h1-v3-ignore-roll-control-001/report.md)
se dégrade fortement. Tous deux sont étiquetés mécaniques et ne fondent pas H1.

## Coûts et artefacts

| Run | Réponses | Tokens entrée | Tokens sortie | Dont raisonnement | Coût reçu USD |
|---|---:|---:|---:|---:|---:|
| Développement v3 | 64 | 64 645 | 18 347 | 14 194 | 0,03630705 |
| Test v3 | 512 | 528 356 | 170 202 | 135 986 | 0,32229285 |
| Total v3 | 576 | 593 001 | 188 549 | 150 180 | **0,35859990** |

Coûts remontés par le fournisseur pour les réponses reçues, sans estimation du
coût éventuel des tentatives sans réponse (3 en développement, 8 en test).
Durée du test jusqu'à la dernière réponse : environ 12 min 16 s.

Le [manifeste du test](../results/h1-v3-luna-test-001/manifest.json) précède les
appels ; il contient les paramètres, prompts, stimuli privés et hashes du code.
Empreinte : `a8fade94538ee3468812bfdc336c2f459a61988184135dafa8588f0b58534e03`.
Les requêtes et réponses brutes sont dans
[trials.jsonl](../results/h1-v3-luna-test-001/trials.jsonl), les détails par seed
et par tour dans [report.json](../results/h1-v3-luna-test-001/report.json).

```sh
python -m maze_bench.multiturn audit --output results/h1-v3-luna-test-001
```

## Décision

Le critère de dégradation robuste Full-24 demandé avant le générateur complet
n'est toujours pas satisfait. **Ne pas engager le générateur procédural sur la
base de ces résultats.** Le runner multi-tours est fonctionnel et auditable ;
l'hypothèse expérimentale n'est pas pour autant validée.

Avant un éventuel nouveau pilote, revoir l'ablation et ses facteurs confondus :
les deux bras ont la même géométrie, mais Global-up requiert ici en moyenne
1,9375 quarts de tour par traversée contre 1,78125 en Full-24, dont respectivement
0,5625 et 0,40625 rolls. Le nombre de rotations et la stabilisation canonique
ne sont donc pas contrôlés séparément. De plus, les seeds ne sont que des
variantes de rotation/twists d'une géométrie de dix salles et d'une route fixes.
Toute nouvelle comparaison doit avoir son protocole et de nouvelles seeds,
sans recycler ce test pour sélectionner une configuration donnant H1 positive.
