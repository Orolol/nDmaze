# Épisode LLM

{
  "environment": {
    "engine_version": "0.1.0",
    "scenario": "maze-gen-v1-s2016",
    "renderer_version": "exact-en-v1",
    "orientation": "full-24",
    "odometry": "exact",
    "aliasing": "low",
    "step_budget": 84,
    "recall_beta": 3.0,
    "path_cost": "corridor_moves",
    "recall_action_budget_rule": "ceil(beta * shortest_known_path) + 1",
    "homing_reference": "full_graph_at_artifact_acquisition",
    "steps": 73,
    "moves": 66,
    "travelled_units": 302,
    "invalid_action_rate": 0.0547945205479452,
    "done": true,
    "outcome": "success",
    "quest_completion": 1.0,
    "homing_spl": 0.07407407407407407,
    "homing_shortest": 2,
    "homing_travelled": 27,
    "corridors": {
      "unit_lengths": [
        1,
        2,
        2,
        3,
        3,
        4,
        5,
        5,
        5,
        6,
        7,
        8,
        8
      ],
      "mean": 4.538461538461538,
      "max": 8
    },
    "recall": {
      "eligible_events": 2,
      "active_events": 0,
      "recall_success": 1.0,
      "recall_spl": 0.8333333333333333,
      "micro_path_ratio": 0.75,
      "events": [
        {
          "chest": 1,
          "acquired_step": 34,
          "shortest": 4,
          "observed_oracle_shortest": 4,
          "action_budget": 13,
          "travelled": 6,
          "actions": 7,
          "success": true,
          "end_reason": "opened",
          "spl": 0.6666666666666666
        },
        {
          "chest": 2,
          "acquired_step": 41,
          "shortest": 2,
          "observed_oracle_shortest": 2,
          "action_budget": 7,
          "travelled": 2,
          "actions": 3,
          "success": true,
          "end_reason": "opened",
          "spl": 1.0
        }
      ]
    }
  },
  "model_response_errors": 0,
  "calls": 29,
  "complete": true,
  "resolved_models": [
    "openai/gpt-5.6-luna"
  ],
  "homing_diagnostics": {
    "artifact_acquired": true,
    "reached_home_after_artifact": true,
    "home_observation_steps": [
      48,
      50,
      52,
      70,
      72,
      73
    ],
    "home_decision_opportunities": 5,
    "missed_home_declarations": 4,
    "declaration_success": true,
    "wrong_declaration": false,
    "interpretation": "Occupancy and actions only; no claim about internal pose or recognition"
  },
  "phase_complete": true,
  "stop_reason": "success",
  "input_tokens": 43363,
  "output_tokens": 10082,
  "reasoning_tokens": 7892,
  "cost_usd": 0.022934799999999998
}
