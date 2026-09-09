# Revue de l'ablation après v3

Analyse descriptive a posteriori des réponses déjà reçues, sans nouvel appel
LLM ni nouvelle inférence sur v3. Les conclusions des trois premiers pilotes
sont inchangées. La sortie est reproductible en lecture seule :

```sh
python -m maze_bench.ablation_diagnostics results/h1-v3-luna-test-001
```

## Deux facteurs à séparer

Global-up supprime les twists du couloir, mais ajoute les rotations de
stabilisation nécessaires pour imposer son up. Ce n'est donc pas simplement
Full-24 avec moins de rotations. Dans les stimuli v3 :

| Orientation | Quarts de tour / traversée | Dont rolls / traversée |
|---|---:|---:|
| Global-up | 1,9375 | 0,5625 |
| Full-24 | 1,78125 | 0,40625 |

Les cellules sont appariées, pas la longueur du calcul rotationnel. Le contraste
reste pertinent comme comparaison de deux tâches définies, mais ne permet pas
d'attribuer un éventuel effet aux twists seuls. Le no-twist en transport libre
du v1 est un témoin utile, mais une suppression de twists réduit elle aussi
le nombre d'opérations observées.

## Compatibilité des erreurs avec leur propagation

Pour chaque réponse v3 valide dont l'orientation est fausse, on intègre le
mouvement courant depuis la **dernière pose déclarée par le modèle**, puis on
compare l'orientation obtenue à sa nouvelle déclaration. Le premier tour part
de l'identité. Une réponse invalide ne fournit pas de pose de départ pour le
tour suivant. L'analyse est séparée des scores et ne fournit aucun feedback.

| Bras | Tours | Orientation correcte | Erreur compatible avec propagation | Erreur incompatible avec précédente estimation | Réponse invalide | Erreur non classable après invalide |
|---|---:|---:|---:|---:|---:|---:|
| Global-up borné | 128 | 81 | 33 | 12 | 1 | 1 |
| Global-up complet | 128 | 64 | 51 | 13 | 0 | 0 |
| Full-24 borné | 128 | 67 | 46 | 14 | 1 | 0 |
| Full-24 complet | 128 | 66 | 44 | 18 | 0 | 0 |
| Total | 512 | 278 | 174 | 57 | 2 | 1 |

Ainsi, 174 des 234 tours sans orientation exacte sont compatibles avec le simple
transport d'une estimation déjà fausse. **Compatible ne signifie pas démontré** :
le modèle a aussi ses notes et son historique ; on ne connaît pas l'état qu'il
a réellement utilisé. Cette analyse ne localise pas causalement une erreur de
mémoire ou de composition. Elle montre pourquoi le nombre de tours erronés ne
doit pas être assimilé à autant d'erreurs de calcul indépendantes.

## Nouvelle comparaison retenue

Le [diagnostic de placement du roll v4](roll-timing-v4-protocol.md) utilise trois
bras sans stabilisation Global-up : un roll avant le premier coude, le même
roll à la fin, et aucun roll. Early et late partagent cellules, pose finale
complète, signe du roll, distances forward et nombre de primitives. La pose
attendue identique élimine aussi une différence de difficulté entre cibles.

Le couloir est rendu à nouveau dans chaque référentiel, et non par déplacement
naïf d'une phrase. Le transport d'un roll le long des coudes explique l'identité
des poses finales ; les mots yaw/pitch peuvent changer. Les comptes de tokens
ne sont donc pas supposés identiques. Un seul roll évite d'ajouter un autre
facteur, l'annulation de plusieurs rolls adjacents dans le témoin terminal.

Retour à un appel indépendant par sonde pour isoler ce mécanisme. Le critère
pose complète et les seeds nouvelles sont fixés dans le protocole avant les
appels. **Ce n'est pas une quatrième réplication identique de H1**, et même un
résultat positif n'établirait pas Global-up > Full-24 en navigation à mémoire
bornée. Le générateur procédural reste hors périmètre de cette étape.

Le [diagnostic v4 terminé](roll-timing-v4-results.md) n'établit pas l'effet
attendu, même avec les comptes d'entrée effectivement identiques par paire.
Les diagnostics sont conservés comme résultats négatifs, pas comme motifs
pour déplacer de nouveau le critère de succès.
