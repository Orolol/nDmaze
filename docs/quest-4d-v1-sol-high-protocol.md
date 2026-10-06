# Quêtes XS en 4D avec `gpt-6.1-sol`, effort `high`

Fixé le 2026-10-06 avant tout appel. Essai descriptif de 4 épisodes, sur les
mondes de [quest-4d-v1](quest-4d-v1-protocol.md) ; aucun test, aucun verdict.

## Plan

- Mondes : seeds **4000–4003** du bras d4 (Z⁴, `full-192`, taille XS,
  landmarks `all`), déjà joués par `gpt-5.6-luna` / `medium` et
  `gpt-6-luna` / `high` : chaque épisode est apparié par monde.
- Modèle `openai/gpt-6.1-sol` via OpenRouter, fournisseur OpenAI unique,
  effort **`high`**, plafond combiné 4096 tokens, `--transport-retries 2`
  (`IncompleteRead` désormais compris). Réglages de quête inchangés : 80
  actions, 4 interactions, scratchpad de 4 000 caractères.
- Pas d'épisode de développement séparé : le modèle est 20 fois plus cher par
  token que `gpt-6-luna`, et le format a été vérifié par les deux runs
  précédents. Les 4 épisodes tournent en parallèle.

## Budget

Crédit au moment du protocole : **7,04 USD**. Estimation à consommation de
tokens égale à `gpt-6-luna` / `high` : 0,65 à 0,77 USD par épisode, soit
environ 3 USD. Plafond : **4,50 USD** de baisse du solde OpenRouter, relevé
toutes les 60 secondes. S'il est dépassé, les épisodes en cours sont
interrompus et signalés comme tels ; leurs réponses restent archivées.

## Ce qui est rapporté

Par épisode : issue, artefact, coffres, actions, réponses tronquées,
raisonnement par appel, landmark de départ dans les notes finales, coût ; et
la comparaison avec les deux modèles précédents sur les mêmes mondes.
