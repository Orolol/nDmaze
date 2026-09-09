# H1 v3 — suivi multi-tours

Conclusion : `mechanical_control_not_H1_evidence`.

Réponses : 512/512 ; épisodes complets : 32/32.
Modèle : exact-turn-control

Moyennes ci-dessous sur les épisodes complets uniquement.

| Condition | Épisodes | Orientation tours 9–16 | Orientation finale | Pose tous tours |
|---|---:|---:|---:|---:|
| global-up-bounded | 8 | 100.0% | 100.0% | 100.0% |
| global-up-replay | 8 | 100.0% | 100.0% | 100.0% |
| full-24-bounded | 8 | 100.0% | 100.0% | 100.0% |
| full-24-replay | 8 | 100.0% | 100.0% | 100.0% |

Principal : Global-up borné − Full-24 borné, orientation moyenne tours 9–16.
Écart 0.0%, IC95 % [0.0%, 0.0%], p unilatéral = 1.000000, n = 8 seeds.

Erreurs de réponse : 0, sorties incomplètes : 0.
Coût des réponses reçues : None USD.

Inférence conditionnelle aux variantes de rotation rigide et twists d'une géométrie/route fixe
de dix salles ; les tours ne sont pas des réplications indépendantes. Global-up et Full-24
ont le même prompt générique mais diffèrent aussi par la stabilisation canonique.
Mémoire bornée ne signifie pas capacité saturée : une pose compacte tient dans les notes.
Aucun résultat de ce pilote ne mesure navigation libre, RecallSPL, HomingSPL ou reconnaissance.
Les contrastes replay/mémoire et les autres métriques sont exploratoires, sans correction multiple.
