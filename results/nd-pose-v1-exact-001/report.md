# Sondes de dimension — Z³ contre Z⁴

Conclusion : `mechanical_control_not_H1_evidence`.
Ce diagnostic ne valide pas H1 Global-up / Full-24, même si son propre critère est positif.

Réponses : 400/400.
Modèle(s) : nd-exact-integrator

Principal : pose complète exacte, d3 − d4, à 24 unités de déplacement.

| Condition | Longueur | Réponses | Pose exacte | Orientation exacte | Position exacte | Valide | Rotations | Twists |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| d3 | 24 | 200 | 100.0% | 100.0% | 100.0% | 100.0% | 20.7 | 8.3 |
| d4 | 24 | 200 | 100.0% | 100.0% | 100.0% | 100.0% | 20.7 | 8.3 |

| Contraste | Métrique | Principal | Seeds | Écart | IC95 % | p unilatéral |
|---|---|---|---:|---:|---|---:|
| dimension_pose (L=24) | pose_exact | True | 100 | 0.0% | [0.0%, 0.0%] | 1.000000 |
| dimension_orientation (L=24) | orientation_exact | False | 100 | 0.0% | [0.0%, 0.0%] | 1.000000 |
| dimension_position (L=24) | position_exact | False | 100 | 0.0% | [0.0%, 0.0%] | 1.000000 |

Répétitions moyennées par seed ; bootstrap et permutations appariées par seed.
Arms share bend and twist steps per seed but not the specific axes; a blocked straight cell forces an extra bend, counted per case. The 3D arm uses the generic renderer, so it is not directly comparable to the yaw/pitch/roll pilots v1-v5. 4D axis names ana/kata are defined only by the prompt.
Exploratory, uncorrected; no H1 verdict from this diagnostic.

Coût des réponses reçues : None USD.
