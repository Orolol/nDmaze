# Sondes de dimension — la même tâche de pose dans Z³ et dans Z⁴

Fixé le 2026-09-09 avant tout appel de développement ou de test.

## Question

Les pilotes v1 à v5 mesurent la composition de rotations dans Z³ avec un
vocabulaire humain (yaw, pitch, roll). On ne sait pas si le modèle compose
réellement des rotations ou s'il recycle des régularités linguistiques sur la
navigation à trois dimensions, très présentes dans son corpus. Dans Z⁴, aucun
corpus d'expérience incarnée n'existe : le quatrième axe (ana/kata, d'après
Hinton) n'est défini que par le prompt.

**Hypothèse D1.** À nombre de rotations égal, la pose complète exacte est plus
basse dans Z⁴ que dans Z³. L'écart mesure ce que la performance 3D doit aux
priors plutôt qu'à la composition algébrique. Un écart nul, à puissance
suffisante, indiquerait que le modèle compose des rotations dont il n'a aucune
intuition, ce qui serait le résultat le plus intéressant.

Ce diagnostic ne teste pas H1 Global-up / Full-24. Aucun verdict H1 n'en est
tiré, quel que soit son résultat.

## Stimuli

Générateur `nd-pose-v1` (`maze_bench/ndprobes.py`), marche auto-évitante sur
Z^n engendrée dans le repère local :

- **Calendrier partagé.** Pour une seed donnée, les pas où la marche tourne
  (probabilité 0,5) et ceux où elle subit un twist (rotation n'impliquant pas
  forward, probabilité 0,3) sont tirés d'un flux aléatoire qui ne dépend que
  de la seed. Les deux bras d'une seed ont donc les mêmes pas de rotation ;
  seuls l'axe choisi à chaque virage et le plan de chaque twist dépendent de
  la dimension. Un twist précède toujours le premier pas, un virage le second.
- **Virage forcé.** Si la case droit devant est déjà visitée, un virage est
  imposé et compté dans `forced_bends`. Sur les 100 seeds de test à 24 unités,
  89 ont exactement le même nombre de rotations en d3 et d4 (7 virages forcés
  en d3, 5 en d4, au total). Une marche piégée échoue explicitement.
- **Bras.** `d3` : Z³, 24 orientations, 6 rotations élémentaires. `d4` : Z⁴,
  192 orientations, 12 rotations élémentaires. Même longueur, 24 unités.
- **Langage uniforme.** Une seule formulation pour toute rotation :
  « You rotate by a quarter-turn, sending your A toward your B. » Le prompt
  définit : après une telle rotation, A pointe là où pointait B, B pointe là
  où pointait l'opposé de A, tout le reste est inchangé. Le bras d3 utilise ce
  même langage, pas yaw/pitch/roll : il est comparable au bras d4, et
  seulement descriptivement aux pilotes v1 à v5.
- **Réponse.** JSON avec `position` et tous les axes locaux (`forward`,
  `left`, `up`, plus `ana` en d4) en coordonnées du repère initial. Une réponse
  est valide si c'est une base orthonormée signée ; une réflexion est valide
  mais fausse.
- **Équivalence vérifiée.** Le bras d3, réintégré par le moteur 3D existant
  via la correspondance yaw/pitch/roll ↔ plans (forward,left), (forward,up),
  (left,up), donne la même pose sur les 100 seeds de test (test unitaire).
  L'audit recalcule chaque pose attendue avec un intégrateur indépendant.

## Plan fixé

- Test : seeds **60000..60099**, deux répétitions par bras, deux bras,
  **400 réponses**. Aucune seed de v1 à v5 n'est réutilisée. Ordre des blocs
  seed/répétition et des bras randomisé (seed d'ordre 90214). Aucun arrêt
  anticipé, aucune sélection de seeds.
- Développement : seeds **300..301**, une répétition, **4 réponses**, pour
  vérifier la connexion, le format JSON à 4 axes et le coût unitaire.
  Exclu de l'inférence.
- Contrôles mécaniques `exact` et `ignore-roll` (ici : ignore les twists)
  sur le plan de test, sans réseau.
- Modèle `openai/gpt-5.6-luna` via OpenRouter, fournisseur OpenAI unique,
  effort **`medium`** (le v5 montre que `low` est un plancher de budget ;
  un effet plancher en d4 rendrait le contraste ininterprétable), plafond
  combiné 4096 tokens, température omise, timeout 120 s,
  `--transport-retries 2`, au plus 8 appels indépendants en vol.

## Budget

Crédit OpenRouter au moment du protocole : **2,11 USD**. Plafond pour ce
pilote : **1,50 USD**. Le v5 à effort `medium` coûtait 0,00195 USD par réponse
sur des sondes 3D à 24 unités. Règle fixée à l'avance : si le coût moyen par
réponse mesuré en développement dépasse **0,00375 USD** (soit 1,50 USD pour
400 réponses), le test passe à **une répétition** (200 réponses, puissance
réduite, signalée dans les résultats). Sinon, 400 réponses.

## Critère et analyse

Critère principal : **pose complète exacte à 24 unités**, contraste
**d3 − d4**, répétitions moyennées par seed, bootstrap percentile 95 % par
seed (10 000 rééchantillonnages), permutation appariée des signes, unilatéral
positif. Signal uniquement si test complet, modèle unique, au moins 16 seeds
appariées, IC inférieur > 0 et p ≤ 0,05. Étiquettes :
`dimension_effect_supported_not_original_H1` ou
`dimension_effect_not_established`.

**Effet minimal d'intérêt : 15 points.** Puissance simulée de la règle
(`python -m maze_bench.power --reference-rate 0.80 --seeds 50,100 --repeats 2`),
bras de référence à 80 % (niveau v5 à effort `medium`) :

| Seeds × répétitions | Effet 10 pts | 15 pts | 20 pts | 30 pts |
|---|---:|---:|---:|---:|
| 50 × 2 | 36 % | 62 % | 88 % | 99 % |
| 100 × 2 | 59 % | 91 % | 99 % | 100 % |

Secondaires exploratoires non corrigés : d3 − d4 sur orientation exacte et
sur position exacte. Descriptif, sans test : validité des réponses, nombre
moyen de rotations et de twists par bras, tokens de raisonnement par bras,
comparaison du bras d3 avec les bras de v5 `medium` (langage différent, seeds
différentes).

## Interprétation préenregistrée

- Écart ≥ 15 points établi : la performance 3D dépend en partie de priors
  spatiaux humains ; le benchmark 4D isole la composition algébrique.
- Écart exclu (IC supérieur < 15 points) avec d3 ≥ 60 % : le modèle compose
  des rotations sans intuition incarnée ; la dimension n'est pas le goulot.
- d4 sous 20 % de pose exacte : effet plancher, contraste peu interprétable
  au-delà du signe ; une longueur plus courte serait à tester ensuite.
- Réponses invalides > 10 % dans un bras : problème de format, pas de
  géométrie ; signalé avant tout autre commentaire.

## Traçabilité

Manifeste avant appels, journal append-only, audit en lecture seule
(`python -m maze_bench.audit`), reprise uniquement dans un nouveau répertoire
à code identique, réponses reçues jamais rejouées.

```sh
python -m maze_bench.h1 run --protocol nd-v1 --backend exact --output results/nd-pose-v1-exact-001
python -m maze_bench.h1 run --protocol nd-v1 --backend ignore-roll --output results/nd-pose-v1-ignore-twist-001
python -m maze_bench.h1 run --protocol nd-v1 --backend openrouter --model openai/gpt-5.6-luna --reasoning-effort medium --split dev --seed-start 300 --seeds 2 --repeats 1 --concurrency 2 --transport-retries 2 --output results/nd-pose-v1-luna-dev-001
python -m maze_bench.h1 run --protocol nd-v1 --backend openrouter --model openai/gpt-5.6-luna --reasoning-effort medium --concurrency 8 --transport-retries 2 --output results/nd-pose-v1-luna-test-001
python -m maze_bench.audit results/nd-pose-v1-luna-test-001
```

## Limites

Un seul modèle, un seul effort, sondes en un appel sans mémoire, pas de
navigation. Les bras partagent les pas de rotation mais pas les axes ; le bras
d4 a deux fois plus de types de rotation, ce qui fait partie de l'effet
mesuré. Les noms ana/kata ne sont définis que par le prompt : un échec en d4
peut mêler difficulté géométrique et suivi d'une définition nouvelle. Une
variante à noms neutres (axes numérotés) dans les deux bras séparerait ces
deux facteurs ; elle n'est pas dans ce pilote.
