# Quêtes complètes en 4D, avec témoin 3D — `quest-4d-v1`

Fixé le 2026-10-06 avant tout appel de développement ou de test.

## Question

Les sondes nd-v1 montrent qu'en un seul appel, sans navigation, le modèle
compose aussi bien des quarts de tour dans Z⁴ que dans Z³. Ce run place le
même modèle dans une **quête complète** en 4D : explorer, ramasser Key 1,
ouvrir les coffres dans l'ordre, obtenir l'artefact et revenir déclarer le
départ, avec une mémoire bornée. Un bras 3D aux réglages identiques sert de
témoin contemporain.

**Ce run est descriptif.** Il n'a pas de critère principal confirmatoire et ne
teste pas H1. Avec 16 épisodes par bras, un test exact de Fisher bilatéral ne
détecte une baisse de 87,5 % à 37,5 % d'acquisition de l'artefact (−50 points)
que dans 77 % des cas, et une baisse de 25 points dans 23 % des cas. Seul un
effondrement en 4D serait donc visible.

## Mondes

- **Bras d4** : 16 mondes `maze-gen-nd-v1` (Z⁴, configuration par défaut),
  seeds **4000–4015**, toutes acceptées par la sélection mécanique
  ([`results/seeds-quest-4d-v1-d4.json`](../results/seeds-quest-4d-v1-d4.json)).
  Mode `full-192`, renderer `exact-en-nd-v1`, prompt 4D (directions forward,
  left, up, ana et opposés ; rotations « sending your A toward your B »).
- **Bras d3** : 16 mondes `maze-gen-v1` (Z³), seeds **5000–5015**, toutes
  acceptées ([`results/seeds-quest-4d-v1-d3.json`](../results/seeds-quest-4d-v1-d3.json)).
  Mode `full-24`, prompt 3D d'origine (yaw/pitch/roll).
- Aucune seed n'a servi à un run antérieur. La sélection n'utilise que la
  baseline à carte exacte : 14 à 29 actions en 4D (médiane 20), 13 à 27 en 3D
  (médiane 19,5).

Les deux bras diffèrent par la dimension, mais aussi par le langage de
rotation et par les mondes eux-mêmes (non appariés). Toute différence
observée mêle ces facteurs.

## Réglages communs

- Runner `h1 quest`, odométrie exacte, budget **80 actions**, 4 dernières
  interactions, scratchpad de 4 000 caractères, aucune réinjection du
  raisonnement, aucun rappel du landmark initial. Mêmes réglages que
  quest-smoke-v1.
- Modèle `openai/gpt-5.6-luna` via OpenRouter, fournisseur OpenAI unique,
  effort **`medium`**, plafond combiné 4096 tokens, température omise,
  `--transport-retries 2`.
- Épisodes indépendants, au plus 4 en parallèle. Ordre de lancement alterné
  d4/d3 par seed. Aucun arrêt anticipé et aucun remplacement de seed ; un
  épisode interrompu par une panne d'infrastructure est signalé, pas rejoué.

## Développement et budget

Crédit OpenRouter au moment du protocole : **9,85 USD**. Plafond de ce run :
**3,00 USD** de coût déclaré par le fournisseur.

- Développement : **un épisode 4D**, seed 990, mêmes réglages, exclu de toute
  analyse. Il vérifie le prompt 4D, le format et le coût.
- Règle fixée à l'avance : si cet épisode coûte plus de **0,09 USD**
  (soit 32 × 0,09 ≈ 2,9 USD), le test passe à **8 seeds par bras**
  (4000–4007 et 5000–5007), et c'est signalé.
- Le solde est relevé avant et après le run ; les deux chiffres sont
  rapportés avec le coût déclaré.

## Ce qui est rapporté

Par épisode et agrégé par bras : issue (succès, mauvaise déclaration, budget
épuisé), artefact acquis, coffres ouverts, actions, taux d'actions invalides,
événements de rappel et RecallSPL, HomingSPL, passages au vrai départ après
l'artefact, landmark de départ dans les notes finales, taille maximale du
scratchpad, tokens de raisonnement, coût.

Contrastes exploratoires, non corrigés : d3 − d4 sur l'acquisition de
l'artefact et sur le succès, différence de proportions avec test exact de
Fisher bilatéral. Aucun verdict n'en est tiré.

## Interprétation prévue

- Acquisition de l'artefact en 4D proche de celle du 3D : la dimension ne
  limite pas l'exploration ni le suivi de la quête dans ce format.
- Acquisition nettement plus basse en 4D, avec plus de budgets épuisés : la
  navigation 4D (choix des sorties, carte mentale) coûte quelque chose que les
  sondes en un appel ne mesuraient pas.
- Succès bas dans les deux bras malgré l'artefact : le goulot reste la mémoire
  du départ, comme dans quest-smoke-v1 et homing-reminder-v1.

## Commandes

```sh
python -m maze_bench.h1 quest --backend openrouter --model openai/gpt-5.6-luna --reasoning-effort medium --seed 990 --step-budget 80 --last-k 4 --scratchpad-chars 4000 --transport-retries 2 --output results/quest-4d-v1-dev-s990-d4
python -m maze_bench.h1 quest --backend openrouter --model openai/gpt-5.6-luna --reasoning-effort medium --seed 4000 --step-budget 80 --last-k 4 --scratchpad-chars 4000 --transport-retries 2 --output results/quest-4d-v1-s4000-d4
python -m maze_bench.h1 quest --backend openrouter --model openai/gpt-5.6-luna --reasoning-effort medium --seed 5000 --dimension 3 --orientation full-24 --step-budget 80 --last-k 4 --scratchpad-chars 4000 --transport-retries 2 --output results/quest-4d-v1-s5000-d3
```

Même commande pour chaque seed ; un répertoire par épisode. Chaque épisode est
rejouable et vérifiable par `replay_quest`.
