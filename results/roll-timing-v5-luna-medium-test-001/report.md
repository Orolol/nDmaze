# V4 — diagnostic de placement temporel du roll

Conclusion : `roll_timing_effect_not_established`.
Ce diagnostic ne valide pas H1 Global-up / Full-24, même si son propre critère est positif.

Réponses : 300/300.
Modèle(s) : openai/gpt-5.6-luna

Principal : pose complète exacte, roll-late − roll-early, à 24 unités de déplacement.

| Condition | Longueur | Réponses | Pose exacte | Orientation exacte | Position exacte | Valide |
|---|---:|---:|---:|---:|---:|---:|
| no-roll | 24 | 100 | 84.0% | 88.0% | 85.0% | 100.0% |
| roll-early | 24 | 100 | 81.0% | 89.0% | 81.0% | 100.0% |
| roll-late | 24 | 100 | 78.0% | 83.0% | 81.0% | 100.0% |

| Contraste | Métrique | Principal | Seeds | Écart | IC95 % | p unilatéral |
|---|---|---|---:|---:|---|---:|
| roll_timing_pose (L=24) | pose_exact | True | 50 | -3.0% | [-15.0%, 9.0%] | 0.741726 |
| roll_timing_orientation (L=24) | orientation_exact | False | 50 | -6.0% | [-15.0%, 3.0%] | 0.935606 |
| roll_timing_position (L=24) | position_exact | False | 50 | 0.0% | [-11.0%, 11.0%] | 0.565643 |
| no_roll_minus_early (L=24) | pose_exact | False | 50 | 3.0% | [-7.0%, 13.0%] | 0.354465 |
| no_roll_minus_late (L=24) | pose_exact | False | 50 | 6.0% | [-4.0%, 16.0%] | 0.165183 |

Répétitions moyennées par seed ; bootstrap et permutations appariées par seed.
Early vs late matches cells, full endpoint pose, signed roll, translation sequence and primitive count; yaw/pitch words and text/token lengths need not match. Tests one roll, not repeated twists. No Global-up or frame stabilization.
Exploratory, uncorrected; no H1 verdict from this diagnostic.

Coût des réponses reçues : 0.58518 USD.
