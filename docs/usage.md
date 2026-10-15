# Mode d'emploi détaillé

Guide complet des commandes, protocoles et interfaces. Le [README](../README.md)
résume le projet ; l'[index des résultats](RESULTS.md) liste les pilotes.

## Exécuter

Depuis la racine du dépôt, sans installation :

```sh
python -m unittest discover -v
python -m maze_bench demo --matrix
python -m maze_bench baseline --matrix
python -m maze_bench play --orientation full-24 --odometry exact
```

`demo --matrix` rejoue un parcours de vérification dans deux micro-environnements
de dix salles, chacun dans les quatre conditions : Global-up / Full-24 ×
odométrie exacte / Topology-Only. Le parcours observe les deux coffres en avance,
traverse un couloir coudé dans les deux sens, ouvre les coffres et revient déclarer
le départ. Ce rejeu utilise les identités internes et est identifié comme un test
du moteur, pas comme une baseline agent.

`baseline --matrix` fait jouer un agent déterministe dans les deux conditions
à odométrie exacte. Cet agent reçoit **uniquement les observations publiques**,
intègre les rotations et construit sa propre carte. Sa mémoire structurée est
illimitée : il sert de référence fonctionnelle, pas de concurrent à budget mémoire
égal pour les LLM. Il n'utilise pas les landmarks pour se localiser. Les égalités
entre sorties à explorer sont départagées dans son repère initial reconstruit :
le même scénario produit ainsi le même parcours sous Global-up et Full-24.

Pour afficher chaque action et son observation :

```sh
python -m maze_bench demo --scenario bent-return --verbose
python -m maze_bench baseline --orientation global-up --verbose
```

`play` affiche le prompt et l'observation initiale, puis lit une action JSON par
ligne sur l'entrée standard :

```json
{"action": "move", "exit": 2}
{"action": "open", "object": 1}
{"action": "declare_home"}
```

Les identifiants de sorties sont locaux à l'observation courante et peuvent
changer après un roll. Une entrée JSON mal formée consomme une action invalide.
La fin de l'entrée standard arrête le client sans inventer un résultat d'épisode.
En fin d'épisode, un rapport séparé est destiné à l'évaluateur.

Options principales : `--step-budget 200`, `--recall-beta 3`,
`--odometry topology-only`, `--scenario twisted-cube|bent-return`.

## Mondes générés

`--seed N` sur `baseline` et `play` remplace la fixture par un monde procédural
déterministe (voir [generator.md](generator.md)). **Les mondes générés sont en
4D par défaut** (Z⁴, mode `full-192`) ; `--dimension 3` redonne exactement les
mondes 3D de `maze-gen-v1`, avec `full-24` ou `global-up`. Les deux fixtures
restent tridimensionnelles. `python -m maze_bench.generate show --seed N`
affiche la description complète d'un monde et le résultat de la baseline ;
`select` produit une liste auditable de seeds acceptées et rejetées.

```sh
python -m maze_bench play --seed 1001                     # 4D, full-192
python -m maze_bench baseline --seed 1001 --dimension 3 --orientation global-up
```

En 4D, les directions locales sont forward, left, up, ana et leurs opposés
back, right, down, kata. Toute rotation est rendue dans le langage uniforme des
sondes de dimension (« sending your A toward your B », renderer
`exact-en-nd-v1`). Global-up et Planar n'existent qu'en 3D.

## Ce qui est implémenté

- Rotations entières du cube, orientation initiale forward=+X, left=+Y, up=+Z.
- Couloirs géométriques, twists attachés aux segments, départ déterministe,
  traversée inverse avec ordre et signe local corrigés.
- Full-24 ; Global-up avec stabilisation explicite ; noyau Planar pour les
  mondes plans fournis via l'API (les deux fixtures CLI sont tridimensionnelles).
- Renderer anglais exact et parser strict, avec rotations de stabilisation
  incluses. Aucune odométrie en Topology-Only.
- Graphe validé : salles distinctes, intérieurs disjoints, sorties non ambiguës,
  connexité et chaîne de coffres cohérente.
- Clés, coffres dormants, artefact, homing déclaratif, erreurs déterministes,
  budget global et événements de rappel avec budget propre.
- Métriques RecallSuccess, RecallSPL, ratio micro, HomingSPL, complétion de quête,
  actions invalides et distribution des longueurs de couloir.
- Composant de contexte borné : dernières K interactions et scratchpad de
  4000 caractères par défaut, sans persistance du raisonnement intermédiaire.
- Runner LLM de quête, adaptateurs Responses API / Codex CLI, sorties structurées
  et journalisation des contextes, réponses visibles, budgets et usages.
- Sondes H1 appariées, contrôle transport-only, séparation dev/test,
  bootstrap par seed et test unilatéral apparié, rapports JSON et Markdown.
- Suivi de pose multi-tours à route forcée, mémoire bornée vs historique complet,
  reprise des épisodes interrompus et audit intégral des contextes réinjectés.

## Tester H1

Le [protocole H1](h1-protocol.md) fixe le critère principal, les seeds, les
conditions, les limites d'interprétation et les différences entre backends.
Le pilote par défaut comporte **108 appels**, à effort de raisonnement constant.
Le critère principal est l'orientation finale exacte à 24 déplacements ; les
longueurs 8 et 64 sont exploratoires. Il teste la composition de pose, pas encore
la performance de navigation libre à mémoire bornée.

Le [protocole v2](h1-disclosure-v2-protocol.md) isole ensuite l'information
sur la règle d'orientation : Global-up / Full-24 × prompt générique / règle
explicitée. Il prévoit 16 seeds nouvelles, deux répétitions et **128 réponses**
à 24 déplacements. Le pilote v1 et ses artefacts restent inchangés.

```sh
python -m maze_bench.h1 run --protocol disclosure-v2 --backend openrouter --model openai/gpt-5.6-luna --concurrency 2 --transport-retries 2 --output results/my-disclosure-v2
python -m maze_bench.audit results/my-disclosure-v2
```

L'audit est en lecture seule : référence géométrique indépendante, fidélité des
requêtes et scores, identifiants de réponse uniques et conservation des données
lors des reprises. `--transport-retries 2` ne réémet que les requêtes interrompues
par certaines erreurs réseau transitoires, au maximum deux fois, en journalisant
les tentatives. Une réponse reçue, même incorrecte ou tronquée, n'est jamais rejouée.
Le réglage par défaut reste zéro retry. Pour reprendre un run, fournir les mêmes
options de modèle et de reprise réseau que dans son manifeste.

### Pilote multi-tours v3

Le [protocole v3](h1-multiturn-v3-protocol.md) compare les mêmes parcours
physiques sous Global-up / Full-24, avec historique borné (K=4) ou complet.
Chaque appel reçoit seulement le mouvement courant, les interactions autorisées
et les dernières notes du modèle (4000 caractères maximum). Il n'y a ni feedback
de correction ni réinjection du raisonnement. Le plan comporte **512 réponses** :
8 variantes de rotation/twists des micro-fixtures × 4 bras × 16 traversées.
Ce sont des variantes d'une géométrie fixe, pas 8 labyrinthes indépendants.
Le critère principal est l'orientation moyenne aux tours 9–16, Global-up borné
moins Full-24 borné, avec inférence au niveau de la seed.

```sh
python -m maze_bench.multiturn run --backend exact --concurrency 4 --output results/my-v3-control
python -m maze_bench.multiturn run --backend openrouter --model openai/gpt-5.6-luna --concurrency 4 --transport-retries 2 --output results/my-v3-test
python -m maze_bench.multiturn audit --output results/my-v3-test
```

Vérification technique sur une seed de développement : ajouter `--split dev
--seed-start 200 --seeds 1` au run (64 réponses). Reprise explicite d'un run
incomplet : commande `resume --source-run results/source --output results/new`,
avec les mêmes paramètres de backend, modèle et retries. Les états des épisodes
sont reconstruits depuis les réponses déjà reçues, jamais depuis leurs gold.
L'audit vérifie aussi tous les contextes réinjectés et les préfixes de pose avec
un intégrateur indépendant. Les commandes v1/v2 et leurs données sont inchangées.

### Diagnostic de placement du roll v4

16 seeds nouvelles × 2 répétitions × 3 bras = **96 réponses de test** à 24 unités.
Les trois bras sont en transport libre Full-24, sans stabilisation : roll avant
le premier coude, roll après le dernier déplacement, et témoin sans roll. Le
critère principal est la **pose complète exacte**, late − early. Un éventuel
signal est étiqueté diagnostic de placement, pas validation de H1 Global-up / Full-24.

```sh
python -m maze_bench.h1 run --protocol timing-v4 --backend exact --output results/my-v4-control
python -m maze_bench.h1 run --protocol timing-v4 --backend openrouter --model openai/gpt-5.6-luna --concurrency 4 --transport-retries 2 --output results/my-v4-test
python -m maze_bench.audit results/my-v4-test
```

L'audit reproduit aussi les stimuli et vérifie l'appariement des poses et comptes
d'opérations. Développement technique : `--split dev --seed-start 300 --seeds 2
--repeats 1` (6 réponses). La commande `resume` existante conserve toutes les
réponses reçues, même fausses, après une interruption d'infrastructure.

### Sondes de dimension Z³ / Z⁴ (`nd-v1`)

La même tâche de pose dans Z³ et dans Z⁴, avec un seul langage de rotation
(« sending your A toward your B ») et une marche auto-évitante dont les pas de
rotation sont partagés entre les deux bras d'une seed. Le bras `d4` a 192
orientations et 12 rotations élémentaires, dont trois impliquent le quatrième
axe `ana`/`kata`. Protocole : [nd-pose-v1-protocol.md](nd-pose-v1-protocol.md).
Géométrie n-D : `maze_bench/ndgeometry.py` (repères en permutations signées,
pont exact vers `geometry.py` pour n = 3).

```sh
python -m maze_bench.h1 run --protocol nd-v1 --backend exact --output results/my-nd-control
python -m maze_bench.h1 run --protocol nd-v1 --backend ignore-roll --output results/my-nd-ignore-twist
python -m maze_bench.h1 run --protocol nd-v1 --backend openrouter --model openai/gpt-5.6-luna --reasoning-effort medium --concurrency 8 --transport-retries 2 --output results/my-nd-test
python -m maze_bench.audit results/my-nd-test
```

Avec `nd-v1`, `--backend ignore-roll` ignore tous les twists (rotations sans
forward), pas seulement les rolls. Les seeds de test sont ≥ 60000 ; les seeds
de développement restent < 10000. L'audit recalcule chaque pose attendue par
un intégrateur n-D indépendant et reconstruit le plan.

Contrôles sans réseau (choisir un nouveau répertoire à chaque exécution) :

```sh
python -m maze_bench.h1 run --backend exact --output results/my-exact-control
python -m maze_bench.h1 run --backend ignore-roll --output results/my-roll-control
```

Avec une connexion Codex valide :

```sh
python -m maze_bench.h1 run --backend codex --model gpt-6-astra --reasoning-effort low --output results/my-h1-pilot
```

Avec `OPENAI_API_KEY` configurée dans `.env` ou dans l'environnement, pour le
modèle retenu pour le premier pilote :

```sh
python -m maze_bench.h1 run --backend openai --model gpt-5.6-luna --reasoning-effort low --max-output-tokens 4096 --output results/my-api-pilot
```

L'API plafonne ensemble raisonnement et sortie. Le CLI n'expose pas ce plafond
dans ce runner : ses limites par défaut sont indiquées comme telles dans le
manifeste. Ces deux configurations ne sont pas mélangées dans un contraste.
Ne jamais enregistrer de clé ou de jeton dans les fichiers de résultats.
Le runner lit uniquement la clé sélectionnée dans `.env` (ou `--env-file`),
sans expansion shell ; les autres clés fournisseurs ne sont pas chargées.
Les variables déjà définies dans l'environnement sont prioritaires.

Avec `OPENROUTER_API_KEY`, le même modèle via un fournisseur épinglé et sans fallback :

```sh
python -m maze_bench.h1 run --backend openrouter --model openai/gpt-5.6-luna --provider openai --reasoning-effort low --max-output-tokens 4096 --concurrency 4 --output results/my-router-pilot
```

Le runner exige les métadonnées de routage et rejette les changements de modèle,
fallbacks et transformations du contexte. Le coût disponible est journalisé.

Chaque run produit `manifest.json`, `trials.jsonl`, `report.json` et `report.md`.
Le manifeste précède les appels et contient le prompt exact et les empreintes
du code. Les erreurs d'infrastructure laissent un rapport incomplet ; les
réponses incorrectes ou mal formées restent des erreurs du modèle. Aucun run
existant n'est écrasé et aucun résultat de contrôle ne peut établir H1.

Une interruption d'infrastructure peut être reprise explicitement dans un nouveau
répertoire, sans rejouer aucune réponse reçue (même incorrecte). Le modèle,
ses paramètres et le code expérimental doivent rester identiques :

```sh
python -m maze_bench.h1 resume --source-run results/my-router-pilot --backend openrouter --model openai/gpt-5.6-luna --concurrency 4 --output results/my-router-pilot-resumed
```

Le plan de seeds et de stimuli vient exclusivement du manifeste source. La
reprise conserve les données originales et trace leur empreinte et le parent.

Recalculer un rapport depuis les réponses conservées :

```sh
python -m maze_bench.h1 analyze --output results/my-h1-pilot
```

Faire jouer un modèle avec mémoire bornée dans un micro-environnement (3D), ou
dans un monde généré avec `--seed` (4D par défaut, `--dimension 3` sinon) :

```sh
python -m maze_bench.h1 quest --backend codex --model gpt-6-astra --orientation full-24 --step-budget 80 --last-k 4 --scratchpad-chars 4000 --output results/my-quest
python -m maze_bench.h1 quest --backend openrouter --model openai/gpt-5.6-luna --reasoning-effort medium --seed 1001 --step-budget 80 --output results/my-4d-quest
```

Le runner refuse un dépassement mémoire sans conserver les nouvelles notes et
consomme une action invalide. Il n'ajoute jamais la réponse de raisonnement au
contexte suivant. L'adaptateur Codex utilise des sessions éphémères isolées et
refuse tout événement d'utilisation d'outil.

## Retour avec rappel du landmark initial

Le [protocole homing-reminder v1](homing-reminder-v1-protocol.md) compare deux
continuations du même préfixe LLM arrêté à l'artefact. `prepare` est sans réseau ;
`run` utilise Luna à effort `medium` via OpenRouter et applique le garde de coût
gelé dans le manifeste. Il refuse un code modifié après préparation ou un run
déjà commencé. Ne pas réutiliser un répertoire existant.

```sh
python -m maze_bench.homing prepare --output results/my-homing-test
python -m maze_bench.homing run --output results/my-homing-test
python -m maze_bench.homing analyze --output results/my-homing-test
python -m maze_bench.audit results/my-homing-test
```

`analyze` et `audit` ne font aucun appel LLM. Ils rejouent les préfixes et
continuations, vérifient les contextes bornés, le seul ajout autorisé dans le
bras reminder, les empreintes de parenté et les rapports. `audit` accepte aussi
les quêtes individuelles dont le manifeste contient le monde complet :

```sh
python -m maze_bench.audit results/quest-smoke-v1-s1001-full-24
```

Les diagnostics de présence réelle au départ et de déclaration sont réservés
à l'évaluateur. Ils ne constituent pas une mesure directe de la pose estimée ou
de la reconnaissance interne du modèle. Les seeds sans artefact ne sont pas
remplacées ; un test interrompu ou avec moins de 16 paires reste descriptif.

## Choix qui précisent ou corrigent la v0.3

Les règles exactes et leurs implications sont détaillées dans
[docs/decisions.md](decisions.md).

1. Le twist inverse conserve son signe **local**, mais s'applique avant le
   déplacement inverse du segment, avec inversion de l'ordre des événements.
2. Global-up a 12 orientations atteignables avec la règle d'héritage vertical.
   Retirer les twists ne suffit pas : les remises à niveau sont explicites.
3. Le coût de navigation vaut **une traversée de couloir**. Le budget d'un rappel
   vaut `ceil(beta * l_i) + 1` actions, ouverture comprise ; toute erreur consomme
   une action de ce budget.
4. La distance sur sorties observées est une **borne inférieure oracle**,
   réservée au rapport d'évaluation. Le graphe connu est figé à l'acquisition
   de la clé. Aucun événement éligible donne un score `null`, pas 0 ou 1.
5. « Caractères » signifie points de code Unicode (`len(str)` en Python).
   Un dépassement du scratchpad est refusé sans troncature ni modification.

## API minimale

```python
from maze_bench.environment import EnvironmentConfig, MazeEnvironment
from maze_bench.memory import BoundedMemory, system_prompt
from maze_bench.micro import micro_world

config = EnvironmentConfig(orientation="full-24", odometry="exact")
env = MazeEnvironment(micro_world(), config)
memory = BoundedMemory(system_prompt(config), last_k=4, max_chars=4000)

observation = env.observe()
context = memory.context(observation)  # Contexte utilisé par le runner LLM.
action = {"action": "move", "exit": 1}
observation = env.step(action)
memory.record(action, observation)
memory.update_scratchpad("Notes persistantes de l'agent.")
```

Seuls `observe()` et `step()` produisent l'information de l'agent. Les attributs
du moteur et `report()` sont réservés à l'évaluateur. Chaque nouvel épisode
utilise une nouvelle instance. `BoundedMemory` est utilisé par le runner
LLM ; le client manuel et la baseline structurée ne prétendent pas appliquer ce
budget à un modèle.

## Validation et suite

Les tests couvrent les 24 orientations, les invariants I1–I4 pour tous les
couloirs des deux fixtures, la stabilisation verticale, les conventions de signe,
le roundtrip texte, les observations après roll, les délais de rappel, les
déclarations de départ et les interfaces CLI.

Restent à développer : protocole de navigation LLM à plus grande échelle,
générateur procédural de labyrinthes et sélection des seeds, odométrie bruitée,
aliasing fort et baseline à état de croyance. Aucune conclusion sur H1 n'est
tirée des parcours de vérification ou des contrôles mécaniques.

## Campagnes de quêtes : lancement, reprise, coût

```sh
# plusieurs épisodes en parallèle, plafond de dépense, détachés de la session
scripts/detach.sh results/my-run.watch.log scripts/run_quests.sh 10 my-run "7300 7301" -- \
  --backend openrouter --model openai/gpt-6.1-sol --reasoning-effort high --max-output-tokens 16000 \
  --transport-retries 2 --size XL --layout stretched --landmarks none --odometry topology-only \
  --quest scattered --chest-labels unlabeled --purpose-statement --max-calls 500

# reprendre un épisode interrompu (mêmes options de modèle), dans un nouveau répertoire
python -m maze_bench.h1 quest-resume --source-run results/my-run-s7300 \
  --backend openrouter --model openai/gpt-6.1-sol --reasoning-effort high --max-output-tokens 16000 \
  --transport-retries 2 --max-calls 500 --output results/my-run-s7300-resumed
```

Le prompt v4 (défaut) envoie un contexte compact et des notes par entrées
nommées mises à jour incrémentalement ; `--prompt-version v3` reproduit
l'ancien format. Les plafonds de `run_quests.sh` portent sur le solde
OpenRouter, ou sur le coût calculé dans les journaux pour l'API Anthropic.
