# Sondes de dimension — Z³ contre Z⁴

Conclusion : `development_only_no_confirmatory_inference`.
Ce diagnostic ne valide pas H1 Global-up / Full-24, même si son propre critère est positif.

Réponses : 4/4.
Modèle(s) : openai/gpt-5.6-luna

Principal : pose complète exacte, d3 − d4, à 24 unités de déplacement.

| Condition | Longueur | Réponses | Pose exacte | Orientation exacte | Position exacte | Valide | Rotations | Twists |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| d3 | 24 | 2 | 0.0% | 0.0% | 0.0% | 100.0% | 18.0 | 8.5 |
| d4 | 24 | 2 | 50.0% | 100.0% | 50.0% | 100.0% | 17.5 | 8.5 |

| Contraste | Métrique | Principal | Seeds | Écart | IC95 % | p unilatéral |
|---|---|---|---:|---:|---|---:|
| dimension_pose (L=24) | pose_exact | True | 2 | -50.0% | [-100.0%, 0.0%] | 1.000000 |
| dimension_orientation (L=24) | orientation_exact | False | 2 | -100.0% | [-100.0%, -100.0%] | 1.000000 |
| dimension_position (L=24) | position_exact | False | 2 | -50.0% | [-100.0%, 0.0%] | 1.000000 |

Répétitions moyennées par seed ; bootstrap et permutations appariées par seed.
Arms share bend and twist steps per seed but not the specific axes; a blocked straight cell forces an extra bend, counted per case. The 3D arm uses the generic renderer, so it is not directly comparable to the yaw/pitch/roll pilots v1-v5. 4D axis names ana/kata are defined only by the prompt.
Exploratory, uncorrected; no H1 verdict from this diagnostic.

Coût des réponses reçues : 0.0080404 USD.
