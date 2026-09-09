# V4 — diagnostic de placement temporel du roll

Conclusion : `mechanical_control_not_H1_evidence`.
Ce diagnostic ne valide pas H1 Global-up / Full-24, même si son propre critère est positif.

Réponses : 600/600.
Modèle(s) : ignore-roll-control

Principal : pose complète exacte, roll-late − roll-early, à 24 unités de déplacement.

| Condition | Longueur | Réponses | Pose exacte | Orientation exacte | Position exacte | Valide |
|---|---:|---:|---:|---:|---:|---:|
| no-roll | 24 | 200 | 100.0% | 100.0% | 100.0% | 100.0% |
| roll-early | 24 | 200 | 0.0% | 0.0% | 0.0% | 100.0% |
| roll-late | 24 | 200 | 0.0% | 0.0% | 100.0% | 100.0% |

| Contraste | Métrique | Principal | Seeds | Écart | IC95 % | p unilatéral |
|---|---|---|---:|---:|---|---:|
| roll_timing_pose (L=24) | pose_exact | True | 100 | 0.0% | [0.0%, 0.0%] | 1.000000 |
| roll_timing_orientation (L=24) | orientation_exact | False | 100 | 0.0% | [0.0%, 0.0%] | 1.000000 |
| roll_timing_position (L=24) | position_exact | False | 100 | 100.0% | [100.0%, 100.0%] | 0.000100 |
| no_roll_minus_early (L=24) | pose_exact | False | 100 | 100.0% | [100.0%, 100.0%] | 0.000100 |
| no_roll_minus_late (L=24) | pose_exact | False | 100 | 100.0% | [100.0%, 100.0%] | 0.000100 |

Répétitions moyennées par seed ; bootstrap et permutations appariées par seed.
Early vs late matches cells, full endpoint pose, signed roll, translation sequence and primitive count; yaw/pitch words and text/token lengths need not match. Tests one roll, not repeated twists. No Global-up or frame stabilization.
Exploratory, uncorrected; no H1 verdict from this diagnostic.

Coût des réponses reçues : None USD.
