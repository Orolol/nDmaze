# Quête sur mondes générés — essais descriptifs `quest-smoke-v1`

Fixé le 2026-09-09 avant les appels. **Ce n'est pas un pilote confirmatoire** :
il n'y a ni critère principal, ni test statistique, ni verdict H1. L'objectif
est de vérifier que le runner de quête fonctionne sur des mondes générés, de
mesurer le coût d'un épisode et d'observer les premiers comportements
(complétion, rappel, homing, actions invalides, usage du scratchpad).

## Plan

- Mondes : les quatre premières seeds acceptées de
  [`results/seeds-v1.json`](../results/seeds-v1.json) : **1001, 1002, 1003, 1005**.
- Conditions : Full-24 et Global-up, odométrie exacte, **8 épisodes**.
- Runner : `h1 quest`, budget 80 actions, 4 dernières interactions,
  scratchpad 4000 caractères, aucune réinjection du raisonnement.
- Modèle `openai/gpt-5.6-luna` via OpenRouter, upstream OpenAI unique, effort
  **`medium`** (le v5 a montré que `low` mesure un plancher de budget),
  plafond combiné 4096 tokens, température omise, `--transport-retries 2`.
- Un premier épisode (seed 1001, Full-24) mesure le coût ; les sept autres ne
  sont lancés que si le total prévu reste sous **1,50 USD**. Sinon le plan est
  réduit et signalé.
- Ordre : les épisodes sont indépendants, exécutés jusqu'à quatre en parallèle.

## Ce qui est rapporté

Par épisode : issue, coffres ouverts, événements de rappel éligibles et
RecallSPL, HomingSPL, taux d'actions invalides, taille maximale du scratchpad,
tokens et coût. Toutes ces valeurs sont descriptives. Huit épisodes sur quatre
seeds ne permettent aucune comparaison Global-up / Full-24.

## Commandes

```sh
python -m maze_bench.h1 quest --backend openrouter --model openai/gpt-5.6-luna --reasoning-effort medium --seed 1001 --orientation full-24 --step-budget 80 --last-k 4 --scratchpad-chars 4000 --transport-retries 2 --output results/quest-smoke-v1-s1001-full-24
```

Même commande pour chaque seed et orientation ; un répertoire par épisode.
