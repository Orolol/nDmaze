# Épisode LLM

{
  "environment": {
    "engine_version": "0.1.0",
    "scenario": "maze-gen-v1-s2022",
    "renderer_version": "exact-en-v1",
    "orientation": "full-24",
    "odometry": "exact",
    "aliasing": "low",
    "step_budget": 84,
    "recall_beta": 3.0,
    "path_cost": "corridor_moves",
    "recall_action_budget_rule": "ceil(beta * shortest_known_path) + 1",
    "homing_reference": "full_graph_at_artifact_acquisition",
    "steps": 80,
    "moves": 77,
    "travelled_units": 379,
    "invalid_action_rate": 0.0,
    "done": true,
    "outcome": "wrong_home",
    "quest_completion": 1.0,
    "homing_spl": 0.0,
    "homing_shortest": 1,
    "homing_travelled": 35,
    "corridors": {
      "unit_lengths": [
        1,
        2,
        3,
        3,
        4,
        4,
        6,
        6,
        7,
        7,
        8,
        8,
        8
      ],
      "mean": 5.153846153846154,
      "max": 8
    },
    "recall": {
      "eligible_events": 2,
      "active_events": 0,
      "recall_success": 0.0,
      "recall_spl": 0.0,
      "micro_path_ratio": 0.30434782608695654,
      "events": [
        {
          "chest": 1,
          "acquired_step": 11,
          "shortest": 5,
          "observed_oracle_shortest": 3,
          "action_budget": 16,
          "travelled": 16,
          "actions": 16,
          "success": false,
          "end_reason": "budget_expired",
          "spl": 0.0
        },
        {
          "chest": 2,
          "acquired_step": 28,
          "shortest": 2,
          "observed_oracle_shortest": 1,
          "action_budget": 7,
          "travelled": 7,
          "actions": 7,
          "success": false,
          "end_reason": "budget_expired",
          "spl": 0.0
        }
      ]
    }
  },
  "model_response_errors": 0,
  "calls": 36,
  "complete": true,
  "resolved_models": [
    "openai/gpt-5.6-luna"
  ],
  "homing_diagnostics": {
    "artifact_acquired": true,
    "reached_home_after_artifact": true,
    "home_observation_steps": [
      45,
      65,
      73,
      75
    ],
    "home_decision_opportunities": 4,
    "missed_home_declarations": 4,
    "declaration_success": false,
    "wrong_declaration": true,
    "interpretation": "Occupancy and actions only; no claim about internal pose or recognition"
  },
  "phase_complete": true,
  "stop_reason": "wrong_home",
  "input_tokens": 56800,
  "output_tokens": 10315,
  "reasoning_tokens": 7512,
  "cost_usd": 0.026572600000000002
}
