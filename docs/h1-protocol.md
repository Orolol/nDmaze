# H1 — protocole du pilote de composition de pose

Version : `pose-probe-v1`. Ce protocole est fixé avant les appels sur les seeds
de test. Il porte sur le mécanisme H1 (composition des rotations avec roll),
pas sur une différence de performance de quête complète.

## Hypothèse et plan

H1 opérationnelle : pour un modèle et une configuration de raisonnement fixés,
l'exactitude de l'orientation finale est plus faible en Full-24 qu'en Global-up
sur les mêmes trajectoires géométriques, avec odométrie exacte.

Le pilote par défaut comporte 12 seeds de test (10000 à 10011), trois longueurs
(8, 24, 64 déplacements unitaires), trois conditions et une répétition :
**108 appels**. Une seed définit une marche 3D sans auto-intersection et ses
twists. Les longueurs sont des préfixes de la même marche. Les trois premiers
déplacements parcourent les trois axes ; un twist précède le premier coude.
Le reste des twists est tiré avec probabilité 0,30 par segment, signe équiprobable.
Une marche coincée échoue explicitement avant les appels.

Les trois conditions sont :

- `global-up` : twists ignorés et stabilisation verticale explicite ;
- `transport-only` : transport libre du frame, sans twists ;
- `full-24` : transport libre et twists.

Chaque triplet partage exactement les mêmes cellules et la même position finale.
Les blocs seed/longueur/répétition sont mélangés, puis l'ordre des trois conditions
est mélangé dans chaque bloc avec une seed d'ordre fixe, 90210. Aucun résultat
n'intervient dans le choix des seeds, des longueurs ou de l'ordre.
Le pilote Luna soumet les appels dans cet ordre avec quatre requêtes HTTP
indépendantes simultanées, sans conversation partagée. Le journal suit l'ordre
de fin des appels ; l'analyse utilise leurs identifiants appariés, pas cet ordre.

## Observation, réponse et budgets

Le modèle reçoit le même prompt de conventions dans toutes les conditions,
puis une observation de traversée complète. Il ne reçoit ni le nom de la condition,
ni la seed, ni les cellules, ni la pose attendue. Il doit retourner trois triplets
entiers : `position`, `forward`, `up`, dans son repère initial. Il s'agit d'une
sonde d'évaluation : ce format de réponse ne change pas l'interface de navigation
du benchmark. Les coordonnées attendues ne sont jamais fournies au modèle.

Chaque sonde est un nouvel appel sans historique, scratchpad persistant,
raisonnement antérieur ou outil. C'est donc un test de composition sur une
trajectoire entièrement disponible en contexte, pas encore un test de mémoire
bornée sur plusieurs tours.

Deux accès sont implémentés et **ne sont pas mélangés dans un même contraste** :

| Accès | Raisonnement | Limite de génération | Identité du modèle |
|---|---|---|---|
| Responses API | effort explicite | `max_output_tokens`, raisonnement et sortie compris | champ `model` de la réponse |
| Codex CLI | effort explicite | défaut du fournisseur, pas de plafond distinct exposé par ce runner | modèle CLI demandé ; snapshot serveur immuable non exposé |

Le pilote demandé utilise **`openai/gpt-5.6-luna` via OpenRouter Responses API**, effort `low`,
`max_output_tokens=4096` (raisonnement et sortie compris), température omise et
aucun outil. Le modèle et les capacités sont vérifiés dans sa
[fiche officielle](https://developers.openai.com/api/docs/models/gpt-5.6-luna).
La clé sélectionnée est chargée depuis `.env` sans charger celles des autres
fournisseurs ; les variables déjà présentes dans l'environnement ont priorité.
Le fichier `.env` est ignoré par Git et n'entre jamais dans les artefacts.

La clé OpenAI directe est reconnue mais son solde est épuisé
(`credit_balance_exhausted`) ; aucun appel direct n'a produit de réponse de modèle.
OpenRouter utilise sa propre clé, avec un seul fournisseur autorisé (`openai`),
`allow_fallbacks=false`, `require_parameters=true`, plugins vides et troncature
désactivée. Les [métadonnées de routage](https://openrouter.ai/docs/guides/features/router-metadata)
sont exigées : changement de modèle, fallback, outil ou transformation du contexte
arrêtent le run. Le slug retourné et le fournisseur sont enregistrés ; cela ne
garantit pas un snapshot immuable du modèle sous-jacent. Le coût est conservé
quand il est renvoyé par l'API. L'interface respecte la
[documentation Responses OpenRouter](https://openrouter.ai/docs/api_reference/responses/basic-usage).

Les tentatives précédentes avec la connexion Codex n'ont produit aucune réponse
de modèle : l'authentification a été rejetée. Elles ne sont pas des observations H1.
L'adaptateur Codex reste disponible. Ses appels sont éphémères, démarrés dans un répertoire temporaire sans
le dépôt, avec remplacement des instructions du modèle, documents de projet
désactivés, shell, web, mémoire, plugins, connecteurs et délégation désactivés
lorsque configurables. Tout événement d'utilisation d'outil invalide le run.
Les instructions et métadonnées supplémentaires internes au CLI ne sont pas
assimilées à un appel Responses nu ; la version du CLI est enregistrée.

La documentation officielle a guidé l'adaptateur
[Responses](https://developers.openai.com/api/reference/python/resources/responses/methods/create),
les [sorties structurées](https://developers.openai.com/api/docs/guides/structured-outputs)
et le [mode non interactif Codex](https://learn.chatgpt.com/docs/non-interactive-mode).
Les options d'isolation proviennent de la
[référence de configuration](https://learn.chatgpt.com/docs/config-file/config-reference).

## Critère principal et analyse

Critère principal : orientation finale exacte (forward **et** up corrects), à
**24 déplacements**. Le contraste est `accuracy(Global-up) − accuracy(Full-24)`.
Position exacte, pose complète, forward, up, erreur L1 de position et validité
du JSON sont secondaires. Les longueurs 8 et 64 et le contrôle transport-only
sont exploratoires ; ils ne peuvent remplacer a posteriori le contraste principal.

Les réponses mal formées ou incomplètes, et les frames non physiques, valent
zéro. Une erreur de transport, de permissions ou d'infrastructure produit une
donnée manquante et un rapport incomplet, sans être attribuée au modèle.
Aucun retry gratuit ou changement silencieux de modèle/budget n'est effectué
par le runner. Le CLI peut effectuer ses propres reconnexions ; cette différence
avec l'adaptateur Responses est consignée.

Amendement d'infrastructure du 2026-09-08, sans inspection du contraste partiel :
une interruption réseau après 45 réponses du premier run Luna nécessite une
reprise explicite des seuls essais manquants. Un nouveau répertoire hérite des
réponses reçues à l'identique, y compris les erreurs du modèle et sorties limitées
par le budget. Le modèle, les paramètres de génération, les stimuli, les seeds
et le scoring doivent rester identiques. Le manifeste trace le parent et les
empreintes des données héritées. Aucun retry automatique n'est ajouté à l'API.
Cette reprise rompt la proximité temporelle de certains triplets ; elle doit
être signalée avec les résultats et n'est pas assimilée à un run ininterrompu.
Une seconde interruption à 70 réponses entraîne une seconde reprise, avec deux
appels simultanés au lieu de quatre. Aucun paramètre de génération ne change.

Les répétitions sont d'abord moyennées par seed et condition. L'intervalle
bootstrap percentile à 95 % rééchantillonne **les seeds**, 10000 fois. Un test
unilatéral apparié par inversion des signes est exact jusqu'à 16 différences
non nulles ; au-delà, il utilise 10000 permutations Monte Carlo avec correction
`(exceed + 1)/(samples + 1)`.

H1 est étayée pour ce modèle et ce protocole seulement si le run de test est
complet, possède au moins huit seeds appariées, utilise une identité de modèle
unique, et si l'IC principal est strictement positif avec p≤0,05. Les contrôles
non LLM et les seeds de développement ne peuvent jamais déclencher ce verdict.
Un résultat ne remplissant pas ces conditions ne prouve pas une absence d'effet.
Douze seeds donnent un pilote, pas une estimation précise généralisable à tous
les modèles, mondes ou horizons.

## Artefacts et contrôles

Le runner écrit avant le premier appel un manifeste contenant protocole, prompt,
schéma de réponse, ordre des essais, géométries hachées, réponses attendues
réservées à l'évaluateur, backend, budgets, versions et empreintes du code.
Chaque appel conserve le contexte exact envoyé, la réponse visible, l'usage
disponible et la latence dans `trials.jsonl`. Les rapports sont recalculables
depuis ces réponses. Aucun répertoire de run existant n'est écrasé.

Les contrôles sans réseau sont un intégrateur exact et un intégrateur auquel
on retire volontairement les rolls. Ils vérifient respectivement l'absence
d'erreur du générateur/renderer/scoring et la sensibilité à une erreur de roll.
Ils ne constituent pas des résultats H1 sur un modèle de langage.

Les seeds de développement sont <10000. Trois appels initiaux sur la seed 0
et la longueur 8 servent seulement à vérifier la connexion, le format et
l'absence d'outils. Ils n'entrent pas dans l'analyse confirmatoire.

## Runner de quête complémentaire

Le runner LLM de quête réinjecte système, inventaire, observation courante,
K dernières interactions et scratchpad borné. Chaque réponse contient une action
et le remplacement complet du scratchpad. Un dépassement ou une réponse mal
formée conserve l'ancien scratchpad et consomme une action invalide. Le raisonnement
intermédiaire n'est ni journalisé comme contenu de contexte ni réinjecté ; seuls
les compteurs disponibles sont conservés.

Les rapports de quête ne sont pas agrégés avec les sondes. Il faudra un protocole
séparé pour établir une différence de navigation à mémoire bornée, avec plusieurs
seeds de mondes, gestion de l'éligibilité des événements de rappel et répétitions.
