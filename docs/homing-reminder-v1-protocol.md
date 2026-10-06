# Homing-reminder v1 — restauration contrôlée du landmark initial

Plan fixé avant les appels de développement et de test. Les manifestes incluent
ce texte, les empreintes de tous les fichiers Python et les mondes prévus.
Les résultats historiques et leurs traces ne sont pas modifiés.

## Question et portée

Rappeler durablement le landmark observé au départ améliore-t-il la déclaration
correcte du départ après acquisition de l'artefact ? L'intervention teste l'effet
total de cette information sur le retour et l'arrêt. Elle ne mesure pas
directement une croyance interne et ne départage pas, à elle seule, reconnaissance,
stratégie d'exploration et suivi de pose. Ce n'est pas H1 Global-up / Full-24.

## Préfixe commun, continuations appariées

- Test : 24 nouveaux mondes `maze-gen-v1`, seeds **2000..2023**, configuration
  par défaut. Pas de filtrage sur un score LLM ni de remplacement de seed.
  La baseline mécanique doit résoudre chaque monde avant gel du plan.
- Développement : seeds **1900..1901**, exclues de l'inférence. Vérification
  technique seulement ; pas d'optimisation du prompt après lecture des réponses.
- Une seule orientation : **Full-24**, odométrie exacte, aliasing faible.
- Luna `openai/gpt-5.6-luna` via OpenRouter, fournisseur OpenAI unique, effort
  **medium**, plafond combiné **4096 tokens**, température omise, aucun outil,
  timeout 120 s, deux retries transitoires au maximum. Même configuration pour
  les préfixes et les continuations. Aucun raisonnement interne réinjecté.
- Préfixe : quête inchangée, au plus **80 actions**, arrêt juste après acquisition
  de l'artefact. S'il n'est pas acquis avant expiration, la seed est inéligible
  aux continuations ; son résultat et son coût restent publiés.
- Chaque préfixe éligible donne exactement deux continuations, **40 nouvelles
  actions chacune**, initialisées avec le même état moteur, inventaire, observation,
  historique `K=4` et scratchpad de **4000 caractères**. Une répétition par bras.
- **Control** : contexte du runner de quête habituel, sans ajout.
- **Reminder** : même contexte et même prompt système, plus le champ
  `persistent_initial_landmark` contenant exactement le landmark observé au
  step zéro. Il est réinjecté à chaque appel de cette continuation, hors budget
  du scratchpad. Aucun autre souvenir, carte, coordonnées, orientation absolue,
  identité interne de salle ou indicateur « vous êtes au départ » n'est fourni.
- Ordre des mondes et ordre des deux bras dans chaque monde randomisés avec
  la seed **72931**, enregistrés avant appels. Au plus **4 mondes** en parallèle ;
  les deux branches d'un monde sont exécutées dans leur ordre gelé.
- Le préfixe n'est jamais rejoué par le modèle : seul le moteur et la mémoire
  visible sont reconstruits depuis les réponses déjà reçues. Chaque branche
  conserve l'empreinte de son préfixe, sans copier ses appels dans son journal.

L'éligibilité est déterminée avant toute intervention et commune aux deux bras.
L'estimand porte sur les préfixes où cet agent obtient l'artefact avant 80 actions,
pas sur tous les mondes ni sur le succès de quête depuis zéro. Le nombre de seeds
éligibles peut donc être inférieur à 24 ; elles ne sont jamais remplacées.

## Mesures et règle de décision

Critère principal : différence appariée **reminder − control** du succès
`declare_home` au bon endroit dans les 40 actions de continuation.

Test exact unilatéral sur les paires discordantes (binomial de paramètre 1/2,
équivalent au test de McNemar exact unilatéral), seuil **0,05**. IC95 % bootstrap
par seed, 10 000 rééchantillonnages, rapporté séparément ; il n'est pas ajouté
comme deuxième filtre de décision. Une conclusion positive exige le test complet,
au moins **16 seeds appariées**, et un seul modèle résolu. Arrêt d'infrastructure,
de coût ou paire manquante : descriptif seulement, sans inférence confirmatoire.
Le test de développement reste descriptif, quel que soit son résultat.

Secondaires descriptifs, sans verdict séparé :

- présence réelle au départ au moins une fois après l'artefact ;
- déclarations dans une mauvaise salle ;
- steps où le vrai départ est observé ;
- occasions de décider au vrai départ, et occasions sans `declare_home` ;
- HomingSPL, nombre d'actions, erreurs, mémoire utilisée et coût.

La présence au départ lors de la dernière action du budget est comptée comme
atteinte, mais pas comme une occasion de décision suivante. Ces mesures sont
calculées uniquement par l'évaluateur et ne figurent jamais dans le contexte LLM.
Le taux de déclaration conditionnel à l'atteinte serait sujet à une sélection
post-intervention : il ne fonde aucun effet causal séparé de « reconnaissance ».

## Taille et puissance conditionnelle

Effet minimal d'intérêt pour ce pilote : **+40 points** de succès. Il s'agit
d'un test d'un mécanisme potentiellement dominant, pas d'un test sensible aux
petites améliorations. Un nul n'exclura pas un bénéfice modéré.

Énumération exacte de la puissance du test binaire apparié (`binary_power` dans
`maze_bench.homing`), contrôle à 20 %, rappel à 60 %. Trois scénarios pour la
probabilité de double succès : 0, 0,12 (indépendance), 0,20.

| Seeds éligibles | Double succès 0 | Indépendance | Double succès 0,20 |
|---:|---:|---:|---:|
| 16 | 47,8 % | 60,2 % | 83,3 % |
| 20 | 58,1 % | 73,4 % | 94,9 % |
| 24 | 66,6 % | 83,0 % | 98,7 % |

À 24 seeds et sous indépendance, la puissance n'est que 31,4 % pour +20 points
(20 % → 40 %). Les scénarios détaillés sont gelés dans le manifeste. Ce ne sont
pas des garanties de puissance : les taux et la dépendance réels sont inconnus.

## Coût et arrêts

Enveloppe totale **3 USD** : au plus 0,30 pour le développement et 2,70 pour le
test. Estimation préalable fondée sur les quêtes historiques : environ 1–2 USD,
variable selon le nombre d'actions. Maximum 3840 appels de test et 320 de dev.

Garde partagé entre threads : réserve conservatrice de **0,06 USD par appel**,
incluant au plus trois tentatives, et borne d'entrée à **50 000 octets UTF-8**
(prompt, contexte et schéma). Coût reçu comptabilisé après chaque réponse.
Les tentatives en erreur dont la facturation est inconnue conservent une réserve.
Une réponse reçue reste journalisée, même si le coût manque ; dans ce cas les
appels suivants sont bloqués. C'est un garde sur coûts connus et réservés, pas
une garantie de facturation externe. Aucun arrêt sur les scores intermédiaires.

Après une panne, aucune réponse reçue n'est rééchantillonnée. Pas de reprise
automatique de cette expérience : toute éventuelle récupération exige une
procédure explicite de conservation des traces. Les runs existants ne sont
jamais écrasés.

## Reproduction

```sh
python -m maze_bench.homing prepare --split dev --seed-start 1900 --seeds 2 --output results/homing-reminder-v1-dev-001
python -m maze_bench.homing prepare --output results/homing-reminder-v1-test-001
python -m maze_bench.homing run --output results/homing-reminder-v1-dev-001
python -m maze_bench.homing run --output results/homing-reminder-v1-test-001
python -m maze_bench.homing analyze --output results/homing-reminder-v1-test-001
python -m maze_bench.audit results/homing-reminder-v1-test-001
```

Réglage `medium` vérifié dans la [documentation officielle Luna](https://developers.openai.com/api/docs/models/gpt-5.6-luna).
L'adaptateur existant est conservé sans modification.
