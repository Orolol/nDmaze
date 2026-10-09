# M étiré, sans repère, odométrie qualitative, Claude Opus 5.5 — `hard-m-v1`

Fixé le 2026-10-09 avant l'appel. **Descriptif** : 1 épisode, aucun test.

## Question

Opus 5.5 a réussi la quête M sans aucun repère en odométrie exacte
([none-m-v1, addendum v3](none-m-v1-opus-results.md#addendum--essai-en-prompt-v3-monde-7100)),
en intégrant exactement chaque déplacement. Réussit-il encore quand les
distances ne sont plus connues qu'en catégories annoncées (court 1-2, moyen
3-4, long 5+), dans un labyrinthe aux couloirs longs et droits où ces
catégories cachent de vraies différences ?

## Plan

- Monde **7100**, taille **M** (24 salles, 4 coffres, budget de 200 actions,
  notes de 9 600 caractères), disposition **`stretched`**, Z⁴, `full-192`.
- Landmarks **`none`** : aucune salle reconnaissable, coffres invisibles une
  fois ouverts.
- Odométrie **`qualitative`** : rotations exactes, distances en catégories,
  règle annoncée dans le prompt.
- `claude-opus-5-5`, API Anthropic, effort `high`, `max_tokens` 16 000,
  prompt de quête **v3** avec énoncé d'objectif, aucun fallback.

La baseline à carte exacte résout ce monde en 47 actions avec l'odométrie
exacte ; il n'existe pas de baseline en odométrie qualitative.

## Budget

Plafond : **8 USD** de coût calculé. Répertoire `results/hard-m-v1-opus-s7100`.
