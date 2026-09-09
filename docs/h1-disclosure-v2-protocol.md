# H1 v2 — ablation de la règle d'orientation explicitée

Version `orientation-disclosure-v2`, fixée le 2026-09-08 avant les appels de
développement et de test. Ce pilote suit le résultat négatif du
[pilote v1](h1-luna-pilot.md) ; il ne remplace ni ses données ni son verdict.

## Question et intervention

La sonde v1 utilisait un prompt générique identique dans toutes les conditions.
Le modèle n'était pas informé de la contrainte Global-up, pourtant décrite dans
le runner de quête. V2 sépare deux facteurs :

| Orientation | Prompt générique v1 | Règle explicitée |
|---|---|---|
| Global-up | `global-up-generic` | `global-up-informed` |
| Full-24 | `full-24-generic` | `full-24-informed` |

La divulgation modifie seulement le prompt système, sans toucher au texte de
traversée, à la géométrie ni à la réponse attendue. Les cellules sont identiques
dans les quatre bras. Les deux variantes génériques réemploient exactement le
prompt v1, sur des seeds nouvelles. La version informée Global-up décrit l'up
initial conservé à l'horizontale et l'héritage vertical ; la version Full-24
décrit le transport libre, les twists et l'absence de stabilisation. Les règles
sont vraies pour l'environnement, sans information propre à la seed ni réponse
attendue. Le renderer signale toujours toutes les rotations effectives.

Les libellés informés et leurs règles constituent l'intervention expérimentale.
Les textes n'ont pas la même longueur : V2 n'est pas un contrôle placebo de
longueur de prompt. Global-up inclut toujours des rolls correctifs. Ni le
contraste principal ni un éventuel effet positif ne suffirait à attribuer le
résultat exclusivement aux twists ou à la seule information ajoutée.

## Plan fixé et budgets

- Développement : seeds 100–103, longueur 24, une répétition, quatre bras,
  **16 appels**. Vérification de connexion, fidélité des prompts et format.
- Test : seeds 20000–20015, longueur 24, deux répétitions, quatre bras,
  **128 appels**. Aucune seed du pilote v1 n'est réutilisée.
- Le générateur de trajectoires v1 reste inchangé. Chaque bloc seed/répétition
  est mélangé, puis les quatre bras sont mélangés, avec seed d'ordre 90211.
- `openai/gpt-5.6-luna` via OpenRouter, fournisseur OpenAI exclusivement,
  effort `low`, `max_output_tokens=4096`, température omise, aucun outil.
  Le plafond inclut raisonnement et sortie, conformément à la
  [documentation Responses](https://developers.openai.com/api/reference/cli/resources/responses/methods/create).
  La [fiche Luna](https://developers.openai.com/api/docs/models/gpt-5.6-luna)
  confirme les capacités utilisées ; aucun changement de modèle n'est prévu.
- Deux requêtes indépendantes simultanées ; aucun contexte inter-appels,
  scratchpad persistant ou raisonnement réinjecté.
- Pas d'optimisation des prompts ou de changement de seuil en fonction du taux
  de réussite du développement. Le passage au test dépend des contrôles
  mécaniques et de l'intégrité des appels, pas d'un effet favorable à H1.

## Analyse

Critère principal : orientation finale exacte à 24 déplacements. Contraste
principal : **Global-up informé − Full-24 informé**. Les deux répétitions sont
moyennées par seed ; l'unité statistique est la seed, pas l'appel.

Bootstrap percentile par seed, 10000 rééchantillonnages, IC95 %. Test unilatéral
apparié par inversion des signes, exact avec au plus 16 différences non nulles.
Le verdict H1 exige un test complet, une identité de modèle unique, les 16 seeds
appariées, un IC principal strictement positif et p≤0,05. Sinon H1 n'est pas
établie par ce pilote. Les contrôles non LLM et le développement ne peuvent
pas déclencher un verdict confirmatoire.

Contrastes secondaires exploratoires, sans correction pour multiplicité :

1. Global-up générique − Full-24 générique.
2. Informé − générique au sein de Global-up.
3. Informé − générique au sein de Full-24.
4. Interaction : gain de divulgation Global-up − gain de divulgation Full-24.

L'interaction utilise les quatre bras et les deux répétitions de chaque seed.
Une seed incomplète est exclue de ce contraste, pas artificiellement complétée.
Ces contrastes ne peuvent se substituer au critère principal. Une amélioration
du contraste principal avec divulgation n'établit pas à elle seule le mécanisme
de cette amélioration. Le protocole est un nouveau pilote informé par v1, pas
une réplication du protocole v1 ni une validation globale du benchmark.

Position, pose complète, validité, consommation et latence sont descriptifs.
Une réponse reçue incorrecte ou tronquée vaut zéro, sans retry. Les erreurs
d'infrastructure sont des données manquantes, jamais des erreurs de modèle.

## Contrôles et reprise

Avant les appels : tests de vérité des règles à chaque déplacement, mêmes
stimuli/attendus dans les deux conditions de divulgation, prompts réellement
envoyés égaux au manifeste, absence de gold dans les requêtes, contrôle exact
à 100 %, statistiques synthétiques et reprise préservant les bras.

Le manifeste est écrit avant le premier appel ; chaque essai conserve le
prompt exact, la réponse visible, l'horodatage de réception, l'identité, l'usage
et le routage. Les erreurs réseau arrêtent le run. Une reprise explicite dans
un nouveau répertoire ne complète que les réponses manquantes, avec paramètres
identiques et données reçues conservées. Toutes les reprises sont reportées ;
aucun rerun des réponses reçues ni arrêt sur significativité.

Amendement d'infrastructure avant tout appel de test : le développement a été
interrompu à neuf réponses par `SSLEOFError`, puis terminé par reprise explicite.
Pour le test, `--transport-retries 2` autorise au plus deux nouvelles tentatives
sur `SSLEOFError`, `ConnectionResetError` ou `TimeoutError` avant réception d'une
réponse, avec attente de 1 puis 2 secondes. Les tentatives sont horodatées dans
chaque essai ; l'épuisement arrête le run. Aucun retry d'erreur HTTP, de certificat,
de routage, de réponse mal formée ou tronquée. Les 128 appels désignent les
essais logiques ; au maximum 384 tentatives réseau sont possibles. Ce réglage
ne dépend pas des performances observées et ne change aucun paramètre du modèle.

Le premier pilote n'est pas réanalysé comme une partie du test v2. Les snapshots
immuables sous-jacents ne sont pas garantis par les slugs retournés. Le coût
rapporté couvre les réponses reçues, pas d'éventuels appels facturés sans réponse.

## Commandes

```sh
python -m maze_bench.h1 run --protocol disclosure-v2 --backend exact --output results/my-v2-control
python -m maze_bench.h1 run --protocol disclosure-v2 --backend openrouter --model openai/gpt-5.6-luna --seed-start 100 --seeds 4 --repeats 1 --split dev --concurrency 2 --output results/my-v2-dev
python -m maze_bench.h1 run --protocol disclosure-v2 --backend openrouter --model openai/gpt-5.6-luna --concurrency 2 --transport-retries 2 --output results/my-v2-test
python -m maze_bench.h1 analyze --output results/my-v2-test
```
