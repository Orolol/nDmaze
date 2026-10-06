# Quêtes XS avec `gpt-6-luna`, effort `high` — résultats

Date : 2026-10-06. Variante modèle de [quest-4d-v1](quest-4d-v1-results.md),
sur les **mêmes 32 mondes XS** ([protocole](quest-4d-v1-gpt6-high-protocol.md),
fixé avant les appels). Descriptif, sans test de H1. Le modèle et l'effort
changent ensemble par rapport à `gpt-5.6-luna` / `medium`.

**Ce qui change surtout, c'est le retour au départ.** L'artefact est obtenu
aussi souvent qu'avec `gpt-5.6-luna`, mais le départ est bien déclaré dans 6
épisodes complets sur 28, contre 1. Sur les mondes où un seul des deux modèles
réussit, c'est `gpt-6-luna` dans 6 cas sur 7 (signe exact bilatéral,
p = 0,125, exploratoire). La 4D ne pénalise toujours pas : 3 succès en Z⁴
comme en Z³.

## Incident d'infrastructure

À 14 h 07, une coupure réseau (`IncompleteRead` pendant la lecture d'une
réponse, erreur non couverte par les retries de transport) a interrompu les
quatre épisodes en vol : **d4 4008** (43 actions), **d3 5005** (74),
**d3 5007** (27) et **d3 5008** (8). Conformément au protocole, ils ne sont pas
rejoués : leurs réponses restent archivées et rejouables jusqu'à la coupure
(`abort.json`), mais ils sont exclus des comparaisons ci-dessous. Restent
**15 épisodes complets en d4 et 13 en d3**.

## Résultats, épisodes complets, appariés par monde

| | d4 : 5.6 `medium` | d4 : 6 `high` | d3 : 5.6 `medium` | d3 : 6 `high` |
|---|---:|---:|---:|---:|
| Épisodes complets | 15 | 15 | 13 | 13 |
| Artefact acquis | 12 | 12 | 12 | 10 |
| Succès (bon départ) | **0** | **3** | **1** | **3** |
| Mondes discordants, artefact (6 seul / 5.6 seul) | | 2 / 2 | | 1 / 3 |
| Mondes discordants, succès (6 seul / 5.6 seul) | | 3 / 0 | | 3 / 1 |

Sur les 16 épisodes de chaque bras, interrompus compris, `gpt-6-luna` donne en
d4 : 3 succès, 7 mauvaises déclarations, 5 budgets épuisés, 1 interrompu ; en
d3 : 3 succès, 4 mauvaises déclarations, 6 budgets épuisés, 3 interrompus.

## Ce que l'on observe

**Meilleur retour, mais pas une meilleure exploration.** L'acquisition de
l'artefact ne progresse pas (22/28 contre 24/28 avec `gpt-5.6-luna`). Ce qui
change, c'est la tenue du départ : le landmark de départ figure dans les notes finales de 16 épisodes sur
32 (6 en d4, 10 en d3), contre 7 sur 32 avec `gpt-5.6-luna`, et les notes sont
plus longues (jusqu'à 3 209 caractères, contre 656). Le modèle se sert davantage
du scratchpad, ce qui va dans le sens du goulot mémoire identifié en 3D.

**Le budget de 80 actions pèse autant que les mauvaises déclarations.** Sur
les 28 épisodes complets, 11 déclarent un mauvais départ et 11 errent jusqu'à
la fin du budget, dont plusieurs avec l'artefact en main. Un
modèle plus prudent à déclarer paie en actions.

**Raisonnement trois à quatre fois plus long, coût similaire.** 601 tokens de
raisonnement par appel en d4 et 641 en d3, contre 198 et 158 pour
`gpt-5.6-luna` / `medium`. Le prix unitaire plus bas compense : 0,63 USD par
bras. 25 réponses sur 1 915 (1,3 %) ont atteint le plafond de 4096 tokens et
compté comme actions invalides ; l'épisode de développement n'en avait aucune.

## Coût et traçabilité

- Développement : [`quest-4d-v1-g6high-dev-s990-d4`](../results/quest-4d-v1-g6high-dev-s990-d4),
  80 actions, un coffre, 0,045 USD, aucune troncature : plan complet avec le
  plafond de 4096 tokens.
- Coût déclaré total : **1,299 USD** pour 1 995 appels (dev compris), sous le
  plafond de 3,00 USD. Solde OpenRouter : 8,362 USD avant, 7,039 USD après,
  soit 1,323 USD de baisse.
- Épisodes : `results/quest-4d-v1-g6high-s{4000..4015}-d4` et
  `results/quest-4d-v1-g6high-s{5000..5015}-d3`.

## Suite

- Ajouter `IncompleteRead` aux erreurs de transport rejouables : la réponse
  n'a pas été reçue, la rejouer ne revient pas à rééchantillonner.
- Un budget d'actions plus large, ou les tailles S à XL avec des budgets
  proportionnés, pour séparer l'errance de l'échec de reconnaissance.
