# Tailles XS à XL, avec et sans landmarks, `gpt-6.1-sol` — `sizes-v1`

Fixé le 2026-10-06 avant tout appel. **Descriptif** : 2 épisodes par
condition, aucun test, aucun verdict.

## Question

Le format XS avec un landmark par salle ne met plus `gpt-6.1-sol` en
difficulté (4 succès sur 4, [essai](quest-4d-v1-sol-high-results.md)). Où
casse-t-il quand le labyrinthe grandit, et quand le départ est la seule salle
reconnaissable ?

## Conditions

Labyrinthes 4D (`maze-gen-nd-v1`, Z⁴, `full-192`), 5 tailles × 2 modes de
landmarks × 2 mondes = **20 épisodes**.

| Taille | Salles | Coffres | Boucles | Budget d'actions | Scratchpad | Seeds |
|---|---:|---:|---:|---:|---:|---|
| XS | 10 | 2 | 4 | 80 | 4 000 | 4000, 4001 |
| S | 16 | 3 | 6 | 140 | 6 400 | 7000, 7001 |
| M | 24 | 4 | 10 | 200 | 9 600 | 7100, 7101 |
| L | 36 | 5 | 14 | 300 | 14 400 | 7200, 7201 |
| XL | 50 | 6 | 20 | 420 | 20 000 | 7300, 7301 |

Les budgets valent environ 3,7 fois la médiane de la baseline à carte exacte
sur 30 mondes de chaque taille, comme XS (80 pour 21) ; le scratchpad vaut 400
caractères par salle, comme XS. Les seeds S à XL sont les deux premières
acceptées de chaque plage (`results/seeds-sizes-v1-<taille>.json`, aucun
rejet).

- **`all`** : un landmark distinct par salle.
- **`start-only`** : le départ seul garde son landmark ; toutes les autres
  salles sont « A bare chamber with no distinguishing feature. ». Même
  géométrie et même quête que `all` pour une seed donnée : les deux modes sont
  appariés par monde.

Les épisodes XS `all` sont ceux de l'[essai sol](quest-4d-v1-sol-high-results.md)
(seeds 4000 et 4001, mêmes réglages) ; ils ne sont pas rejoués.

## Réglages

`openai/gpt-6.1-sol` via OpenRouter, fournisseur OpenAI unique, effort
`high`, plafond combiné 4096 tokens, `--transport-retries 2`, 4 interactions
retenues, odométrie exacte, `--max-calls 500`.

## Budget et ordre

Crédit au moment du protocole : **26,11 USD**. Estimation : 25 à 35 USD pour
les 18 nouveaux épisodes, dont environ 7 à 9 pour XS, S et M ; pire cas (tous
les budgets épuisés) bien au-delà du crédit.

- **Phase 1** : XS `start-only`, S et M dans les deux modes (10 épisodes), en
  parallèle. Plafond : **12 USD** de baisse du solde, relevé chaque minute ;
  au-delà, les épisodes en cours sont interrompus et signalés.
- **Phase 2** : L et XL (8 épisodes), seulement après décision explicite sur le
  budget au vu du coût réel de la phase 1.

## Ce qui est rapporté

Par épisode : issue, coffres ouverts, artefact, actions (et rapport à la
baseline), HomingSPL, RecallSPL, actions invalides, réponses tronquées, taille
maximale du scratchpad, tokens et coût. Par taille : `all` contre
`start-only` sur les mêmes mondes.
