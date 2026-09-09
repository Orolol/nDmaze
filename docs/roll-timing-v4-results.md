# V4 — résultat du diagnostic de placement du roll

**Le surcroît de difficulté attendu pour un roll avant les coudes n'est pas
établi.** Le contraste observé va dans l'autre sens, mais son intervalle de
confiance comprend zéro. Ce diagnostic ne valide ni ne réfute à lui seul H1
Global-up / Full-24 ; les conclusions v1/v2/v3 restent inchangées.

Le [protocole](roll-timing-v4-protocol.md) et le critère de pose complète ont été
fixés avant les appels. Le [test](../results/roll-timing-v4-luna-test-001/report.md)
est complet : 16 nouvelles seeds `40000..40015`, deux répétitions par bras,
**96 réponses**. Les [6 réponses de développement](../results/roll-timing-v4-luna-dev-001/report.md)
sur les seeds 300 et 301 sont exclues de l'inférence. Aucun réglage expérimental
n'a été changé entre développement et test.

## Contraste principal

Pose complète exacte à 24 unités, **roll-late − roll-early** :

| Condition | Pose complète | Orientation | Position | Réponses valides |
|---|---:|---:|---:|---:|
| Roll avant le premier coude | 21/32 = 65,625 % | 25/32 = 78,125 % | 22/32 = 68,750 % | 32/32 |
| Même roll après le dernier déplacement | 15/32 = 46,875 % | 21/32 = 65,625 % | 16/32 = 50,000 % | 32/32 |
| Aucun roll, sans stabilisation | 20/32 = 62,500 % | 25/32 = 78,125 % | 21/32 = 65,625 % | 30/32 |

Écart principal : **−18,750 points**, IC95 % bootstrap **[−46,875 ; +9,375] points**,
p unilatéral fixé = **0,931640625**, 16 seeds appariées. Moyennes des deux
répétitions par seed avant bootstrap/permutation. Écarts positifs sur 3 seeds,
négatifs sur 7, nuls sur 6.

Le test directionnel était fixé pour détecter une meilleure réussite lorsque
le roll est repoussé à la fin. On ne retourne pas ce test après coup pour
revendiquer l'effet opposé. Les données ne démontrent pas non plus que les
deux conditions sont équivalentes.

## Ce qui est effectivement apparié

L'audit des 32 paires early/late confirme :

- mêmes cellules, pose de départ et **pose finale complète attendue** ;
- même roll signé et même nombre de rotations : **20,0625** en moyenne ;
- mêmes nombres de primitives et même séquence de distances forward ;
- même prompt générique, même modèle et budgets ;
- **exactement le même nombre de tokens d'entrée dans chacune des 32 paires**,
  pas uniquement en moyenne : 605,25 tokens par requête en moyenne dans les deux bras.

Tous les bras utilisent le transport Full-24 sans stabilisation. Il n'y a donc
aucune rotation correctrice Global-up dans cette comparaison. Les formulations
yaw/pitch peuvent différer : l'égalité des tokens est une observation de ce run,
pas une promesse générale entre tokenizers ou renderers.

Le témoin sans roll a 19,0625 rotations et 592 tokens d'entrée en moyenne. Il
n'est pas apparié en longueur et reste secondaire. Ces sondes n'ont qu'un roll
et sont en un appel indépendant, sans accumulation de mémoire entre tours ;
leurs taux ne se comparent pas directement à ceux du multi-tours v3.

## Contrastes secondaires exploratoires

| Contraste | Métrique | Écart, points | IC95 %, points | p unilatéral |
|---|---|---:|---|---:|
| Late − early | Orientation | −12,500 | [−31,250 ; +6,250] | 0,9453125 |
| Late − early | Position | −18,750 | [−46,875 ; +9,375] | 0,931640625 |
| Aucun roll − early | Pose complète | −3,125 | [−25,000 ; +18,750] | 0,705078125 |
| Aucun roll − late | Pose complète | +15,625 | [−18,750 ; +46,875] | 0,232666016 |

Non corrigés pour comparaisons multiples. Aucun ne remplace le critère principal.
En particulier, le témoin sans roll ne domine pas systématiquement les autres.
On ne peut pas attribuer ces fluctuations à un mécanisme cognitif précis.

## Qualité d'exécution

Modèle `openai/gpt-5.6-luna`, upstream OpenAI via OpenRouter pour les 96 réponses,
sans fallback, transformation ou outil. Effort `low`, plafond combiné de 4096
tokens, température omise, API stateless. L'adaptateur a été conservé après
vérification avec OpenAI Docs, comme indiqué dans le protocole. L'identité
auditée reste le slug du routeur, sans garantie supplémentaire de snapshot
upstream immuable.

- 96 réponses `completed`, 96 identifiants uniques, **aucun retry réseau**.
- Maximum de sortie : 2470 tokens ; aucune réponse tronquée.
- Deux frames invalides dans le témoin no-roll, conservées comme erreurs :
  `s40015-l24-r0-no-roll` et `s40011-l24-r1-no-roll` (forward/up colinéaires).
- Audit : 96 poses de référence indépendantes, 32 paires appariées, reproduction
  du manifeste et des stimuli, requêtes et scores bruts, rapport recalculé :
  **tout passe**. Le code est resté identique depuis le manifeste avant appels.
- **103 tests passent**, y compris identité de transport du roll sur les 24
  frames d'entrée et dans les deux sens, critères séparés pose/orientation,
  protection contre une fausse validation H1, absence de fuite et reprise.
- Audits des artefacts historiques v1, v2 et v3 toujours réussis, sans modification
  de leurs résultats.

Le [contrôle exact](../results/roll-timing-v4-exact-001/report.md) obtient 96/96 poses
correctes. Le [contrôle ignore-roll](../results/roll-timing-v4-ignore-roll-001/report.md)
obtient 100 % sans roll et 0 % de pose complète dans les deux bras avec roll ;
la position reste correcte dans le bras terminal. C'est un contrôle de mécanique,
pas une mesure LLM ni une preuve pour le contraste principal.

## Coût et reproduction

| Run | Réponses | Tokens entrée | Tokens sortie | Dont raisonnement | Coût reçu USD |
|---|---:|---:|---:|---:|---:|
| Développement | 6 | 3 498 | 5 715 | 5 504 | 0,0075576 |
| Test | 96 | 57 680 | 111 735 | 108 301 | 0,1456180 |
| Total v4 | 102 | 61 178 | 117 450 | 113 805 | **0,1531756** |

Coûts déclarés par le fournisseur. Le test dure environ 4 min 49 s jusqu'à
sa dernière réponse. Aucun appel n'a été refait pour améliorer un résultat.

[Manifeste](../results/roll-timing-v4-luna-test-001/manifest.json),
[réponses brutes](../results/roll-timing-v4-luna-test-001/trials.jsonl),
[rapport JSON](../results/roll-timing-v4-luna-test-001/report.json).
Empreinte du manifeste :
`8ff9d0906db4441471053f2099f96fdfb638e45afed49e53e52d5dceaeda649c`.

```sh
python -m maze_bench.audit results/roll-timing-v4-luna-test-001
python -m maze_bench.ablation_diagnostics results/h1-v3-luna-test-001
```

## Décision

La [revue de v3](ablation-review.md) et le nouveau diagnostic fournissent
maintenant deux outils distincts : observer la compatibilité des erreurs avec
leur propagation, et tester un placement de roll sans le confondre avec le
nombre d'opérations ou les corrections Global-up. Aucun ne justifie de déclarer
H1 validée ou de passer son critère d'arrêt pour le générateur complet.

Recommandation : figer cette série de diagnostics et garder H1 ouverte. Ne pas
enchaîner d'autres variantes de prompt/longueur jusqu'à obtenir un résultat
positif. Si le benchmark continue, distinguer explicitement une évaluation de
mémoire prospective/navigation d'une nouvelle hypothèse de difficulté spécifique
aux rotations ; cette nouvelle étape demanderait son propre protocole.
