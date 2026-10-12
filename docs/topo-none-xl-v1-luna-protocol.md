# XL étiré, sans repère, Topology-Only, `gpt-6-luna` effort `xhigh` — `topo-none-xl-v1` (luna)

Fixé le 2026-10-12 avant les appels. **Descriptif** : 3 épisodes, aucun test.

## Question

Claude Opus 5.5 a échoué sur cette condition (monde 7300) faute d'avoir fermé
une boucle près du départ ([résultats](topo-none-xl-v1-opus-results.md)).
Qu'en est-il de `gpt-6-luna` à son effort de raisonnement maximal ?

## Plan

- Conditions identiques au run Opus : taille XL (50 salles, 6 coffres, budget
  de 420 actions, notes de 20 000 caractères), disposition `stretched`,
  landmarks `none`, odométrie `topology-only`, prompt v3 avec énoncé
  d'objectif.
- Mondes **7300, 7301, 7302** : les trois premiers de la plage, 7300 étant
  celui d'Opus. Baseline à carte exacte (odométrie exacte) : 68, 114 et 127
  actions.
- `openai/gpt-6-luna` via OpenRouter, fournisseur OpenAI unique, effort
  **`xhigh`**, le plus haut proposé (« max » n'existe pas pour ce modèle),
  plafond combiné raisonnement + sortie de **16 000** tokens (comme Opus ; 4 096
  risquerait de tronquer à cet effort), `--transport-retries 2`,
  `--max-calls 500`, 3 épisodes en parallèle.

Un appel de vérification hors protocole (monde 7300, état initial) a confirmé
que l'effort `xhigh` est accepté : 0,0003 USD, réponse au format attendu.

## Budget

Crédit OpenRouter au moment du protocole : **5,89 USD**. Estimation : environ
1 USD par épisode au plus. Plafond : **4 USD** de baisse du solde, relevé chaque
minute ; au-delà, les épisodes en cours sont interrompus (SIGINT, abort
journalisé). Répertoires `results/topo-none-xl-v1-luna-s7300` à `s7302`.
