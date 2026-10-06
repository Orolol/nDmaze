# Quêtes XS en 4D et 3D avec `gpt-6-luna`, effort `high`

Fixé le 2026-10-06 avant tout appel. Variante modèle du protocole
[quest-4d-v1](quest-4d-v1-protocol.md), dont tout est repris à l'identique
sauf le modèle et l'effort. **Descriptif**, sans test de H1.

## Ce qui change

- Modèle **`openai/gpt-6-luna`** via OpenRouter, fournisseur OpenAI unique,
  effort **`high`** (au lieu de `gpt-5.6-luna`, `medium`).
- Plafond combiné raisonnement + sortie : **4096 tokens**, inchangé, pour que
  seuls le modèle et l'effort diffèrent. Règle fixée à l'avance : si plus de
  **5 %** des réponses de l'épisode de développement sont tronquées
  (`incomplete`), le test passe à **16384 tokens** et c'est signalé.

## Ce qui ne change pas

Mêmes 32 mondes XS (seeds 4000–4015 en Z⁴ `full-192`, 5000–5015 en Z³
`full-24`), même runner, budget de 80 actions, 4 interactions, scratchpad de
4 000 caractères, odométrie exacte, `--transport-retries 2`, 4 épisodes en
parallèle, ordre alterné d4/d3, aucun remplacement de seed.

Les mondes étant identiques, chaque épisode est apparié par monde avec
l'épisode `gpt-5.6-luna` / `medium` correspondant. La comparaison de modèles
reste descriptive : le modèle et l'effort changent ensemble.

## Développement et budget

Crédit au moment du protocole : **8,36 USD**. Plafond : **3,00 USD** de coût
déclaré. Un épisode de développement 4D, seed 990, exclu de l'analyse ; si son
coût dépasse **0,09 USD**, le test passe à 8 seeds par bras.

## Ce qui est rapporté

Les mêmes mesures que quest-4d-v1, plus les réponses tronquées, et pour
chaque bras les paires de mondes où un seul des deux modèles obtient
l'artefact ou réussit le retour.

## Commandes

```sh
python -m maze_bench.h1 quest --backend openrouter --model openai/gpt-6-luna --reasoning-effort high --seed 990 --step-budget 80 --last-k 4 --scratchpad-chars 4000 --transport-retries 2 --output results/quest-4d-v1-g6high-dev-s990-d4
python -m maze_bench.h1 quest --backend openrouter --model openai/gpt-6-luna --reasoning-effort high --seed 4000 --step-budget 80 --last-k 4 --scratchpad-chars 4000 --transport-retries 2 --output results/quest-4d-v1-g6high-s4000-d4
```
