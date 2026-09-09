# H1 v3 — suivi multi-tours

Conclusion : `H1_not_established_by_this_experiment`.

Réponses : 512/512 ; épisodes complets : 32/32.
Modèle : openai/gpt-5.6-luna

Moyennes ci-dessous sur les épisodes complets uniquement.

| Condition | Épisodes | Orientation tours 9–16 | Orientation finale | Pose tous tours |
|---|---:|---:|---:|---:|
| global-up-bounded | 8 | 37.5% | 37.5% | 44.5% |
| global-up-replay | 8 | 18.8% | 25.0% | 43.8% |
| full-24-bounded | 8 | 35.9% | 37.5% | 45.3% |
| full-24-replay | 8 | 18.8% | 12.5% | 32.8% |

Principal : Global-up borné − Full-24 borné, orientation moyenne tours 9–16.
Écart 1.6%, IC95 % [-53.1%, 56.2%], p unilatéral = 0.500000, n = 8 seeds.

Erreurs de réponse : 2, sorties incomplètes : 0.
Coût des réponses reçues : 0.32229285 USD.

Inférence conditionnelle aux variantes de rotation rigide et twists d'une géométrie/route fixe
de dix salles ; les tours ne sont pas des réplications indépendantes. Global-up et Full-24
ont le même prompt générique mais diffèrent aussi par la stabilisation canonique.
Mémoire bornée ne signifie pas capacité saturée : une pose compacte tient dans les notes.
Aucun résultat de ce pilote ne mesure navigation libre, RecallSPL, HomingSPL ou reconnaissance.
Les contrastes replay/mémoire et les autres métriques sont exploratoires, sans correction multiple.
