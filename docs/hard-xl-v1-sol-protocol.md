# XL, sans repère ni odométrie, quête dispersée, coffres anonymes, `gpt-6.1-sol` — `hard-xl-v1`

Fixé le 2026-10-13 avant l'appel. **Descriptif** : 1 épisode, aucun test.

## Question

Dans la condition XL sans repère ni odométrie, les coffres numérotés restaient
le seul ancrage fiable des modèles ([Opus](topo-none-xl-v1-opus-results.md),
[luna](topo-none-xl-v1-luna-results.md)). Avec des clés dispersées loin de
leurs coffres et des coffres anonymes, que fait `gpt-6.1-sol` ?

## Plan

- Monde **7300**, taille **XL** (50 salles, 6 coffres, 420 actions, notes de
  20 000 caractères), disposition `stretched`, landmarks `none`, odométrie
  `topology-only`, **`--quest scattered`**, **`--chest-labels unlabeled`**.
  Agent de référence (odométrie exacte) : 163 actions.
- `openai/gpt-6.1-sol` via OpenRouter, fournisseur OpenAI unique, effort
  `high` (comme les runs sol précédents), plafond combiné 16 000 tokens,
  prompt v3 avec énoncé d'objectif, `--transport-retries 2`, `--max-calls 500`.

## Budget

Environ 0,02 USD par appel (épisode sol XL précédent) ; 4 à 10 USD selon la
longueur. Lancé après recharge du crédit OpenRouter. Plafond : **10 USD** de
baisse du solde, relevé chaque minute. Répertoire `results/hard-xl-v1-sol-s7300`.

## Addendum du 2026-10-13 : relance après incident

Le premier épisode s'est arrêté à l'action 105 sur une réponse OpenRouter dont
le statut n'était ni `completed` ni `incomplete` (panne côté fournisseur, aucune
réponse du modèle). Ces statuts sont désormais rejouables par les retries de
transport, avec le statut journalisé. L'épisode est relancé de zéro, mêmes
réglages, dans `results/hard-xl-v1-sol-s7300-retry1` ; l'épisode interrompu
reste archivé et n'entre pas dans les résultats. Plafond de la relance : 10 USD.
