# V5 — réplication du diagnostic de placement du roll à puissance fixée

Fixé le 2026-09-09 avant tout appel de développement ou de test. Ce protocole
reprend **sans modification** les stimuli, prompts, bras, critère principal et
analyse du [diagnostic v4](roll-timing-v4-protocol.md). Il change uniquement
le nombre de seeds, choisi d'après une simulation de puissance, et ajoute une
condition exploratoire d'effort de raisonnement.

## Pourquoi une réplication

Les pilotes v1 à v4 utilisaient 8 à 16 seeds. La simulation de la règle de
décision préenregistrée (`python -m maze_bench.power`) montre qu'ils ne
pouvaient détecter qu'un effet très grand :

| Seeds × répétitions | Effet 10 pts | 15 pts | 20 pts | 25 pts |
|---|---:|---:|---:|---:|
| 16 × 2 (v4) | 13 % | 23 % | 39 % | 52 % |
| 50 × 2 | 27 % | 56 % | 80 % | 93 % |
| 100 × 2 | 49 % | 89 % | ≈100 % | ≈100 % |

Bras de référence à 65 % de réussite (niveau observé en v4 pour la pose
complète), 300 simulations par cellule, arms indépendants au sein d'une seed.
Le v4 observait −18,75 points dans le sens opposé à l'attente.

**Effet minimal d'intérêt : 15 points** de pose complète exacte. En dessous,
un effet de placement du roll ne changerait pas la conception du benchmark.
**100 seeds × 2 répétitions** donnent environ 89 % de puissance pour cet effet.

## Plan fixé

- Test : seeds **50000..50099**, deux répétitions par bras, trois bras
  (`roll-early`, `roll-late`, `no-roll`), **600 réponses**. Aucune seed de
  v1 à v4 n'est réutilisée. Générateur de géométrie, signe du roll par seed,
  prompt `POSE_PROMPT` v1, schéma et renderer inchangés (`roll-timing-v4`).
- Développement : seeds **302..303**, une répétition, **6 réponses**, pour
  vérifier la connexion, le format et le coût unitaire. Exclu de l'inférence.
- Contrôles mécaniques `exact` et `ignore-roll` sur le plan de test, sans réseau.
- Modèle `openai/gpt-5.6-luna` via OpenRouter, fournisseur OpenAI unique, effort
  `low`, plafond combiné 4096 tokens, température omise, timeout 120 s,
  `--transport-retries 2`, au plus 8 appels indépendants en vol.
- Ordre des blocs seed/répétition et des bras randomisé avec la seed d'ordre
  existante (90213). Aucun arrêt anticipé, aucune sélection de seeds.

## Critère et analyse

Identiques à v4 : critère principal **pose complète exacte à 24 unités**,
contraste **roll-late − roll-early**, répétitions moyennées par seed, bootstrap
percentile 95 % par seed (10 000 rééchantillonnages), permutation appariée des
signes, unilatéral positif. Signal uniquement si test complet, modèle unique,
au moins 16 seeds appariées, IC inférieur > 0 et p ≤ 0,05. Même positif :
`roll_timing_effect_supported_not_original_H1`, jamais une validation de H1.

Secondaires exploratoires non corrigés, comme en v4 : late − early sur
orientation et position ; no-roll − early et no-roll − late sur pose complète.

Ajout v5, descriptif : la comparaison avec v4 sur les mêmes bras est rapportée
sans test, les deux runs n'ayant pas la même taille ni les mêmes seeds.

## Condition exploratoire : effort `medium`

Si le coût unitaire mesuré en développement le permet dans un plafond total de
**3 USD** pour v5, un second run utilise les **mêmes stimuli** avec effort
`medium`, sur les seeds `50000..50049` (300 réponses) ou moins selon le coût.
Il répond à une question distincte : le niveau de performance observé est-il
un plancher du modèle à effort `low` ? Son contraste principal est le même,
analysé séparément, étiqueté exploratoire. Aucune inférence croisée entre les
deux efforts n'est préenregistrée. Si le plafond ne le permet pas, ce run est
omis et signalé comme tel dans les résultats.

## Traçabilité

Manifeste avant appels, journal append-only, audit en lecture seule
(`python -m maze_bench.audit`), reprise uniquement dans un nouveau répertoire
à code identique, réponses reçues jamais rejouées. Coût déclaré par le
fournisseur pour les réponses reçues, tentatives réseau journalisées.

```sh
python -m maze_bench.h1 run --protocol timing-v4 --backend exact --seed-start 50000 --seeds 100 --repeats 2 --max-calls 600 --output results/roll-timing-v5-exact-001
python -m maze_bench.h1 run --protocol timing-v4 --backend ignore-roll --seed-start 50000 --seeds 100 --repeats 2 --max-calls 600 --output results/roll-timing-v5-ignore-roll-001
python -m maze_bench.h1 run --protocol timing-v4 --backend openrouter --model openai/gpt-5.6-luna --split dev --seed-start 302 --seeds 2 --repeats 1 --concurrency 2 --transport-retries 2 --output results/roll-timing-v5-luna-dev-001
python -m maze_bench.h1 run --protocol timing-v4 --backend openrouter --model openai/gpt-5.6-luna --seed-start 50000 --seeds 100 --repeats 2 --max-calls 600 --concurrency 8 --transport-retries 2 --output results/roll-timing-v5-luna-test-001
python -m maze_bench.audit results/roll-timing-v5-luna-test-001
```

## Limites

Mêmes limites que v4 : un seul roll, un seul modèle, sondes en un appel sans
mémoire, pas de navigation. La puissance simulée suppose l'indépendance des
bras au sein d'une seed. À variances marginales fixées, une covariance positive
entre bras réduit la variance du contraste apparié ; la corrélation entre
répétitions d'un même bras est une question distincte. La simulation ne borne
donc pas la puissance réelle. L'exclusion d'un effet doit être fondée sur l'IC
observé et son sens, pas sur la puissance seule.

Correction documentaire après revue, sans changement du plan exécuté : le texte
initial inversait l'effet de la covariance entre bras et confondait puissance
prévue et exclusion d'un effet par les données.
