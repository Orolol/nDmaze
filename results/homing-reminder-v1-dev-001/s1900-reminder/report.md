# Épisode LLM

{
  "environment": {
    "engine_version": "0.1.0",
    "scenario": "maze-gen-v1-s1900",
    "renderer_version": "exact-en-v1",
    "orientation": "full-24",
    "odometry": "exact",
    "aliasing": "low",
    "step_budget": 83,
    "recall_beta": 3.0,
    "path_cost": "corridor_moves",
    "recall_action_budget_rule": "ceil(beta * shortest_known_path) + 1",
    "homing_reference": "full_graph_at_artifact_acquisition",
    "steps": 45,
    "moves": 40,
    "travelled_units": 186,
    "invalid_action_rate": 0.044444444444444446,
    "done": true,
    "outcome": "success",
    "quest_completion": 1.0,
    "homing_spl": 1.0,
    "homing_shortest": 1,
    "homing_travelled": 1,
    "corridors": {
      "unit_lengths": [
        1,
        2,
        3,
        4,
        5,
        5,
        5,
        6,
        7,
        7,
        7,
        8,
        8
      ],
      "mean": 5.230769230769231,
      "max": 8
    },
    "recall": {
      "eligible_events": 2,
      "active_events": 0,
      "recall_success": 0.0,
      "recall_spl": 0.0,
      "micro_path_ratio": 0.3,
      "events": [
        {
          "chest": 1,
          "acquired_step": 17,
          "shortest": 4,
          "observed_oracle_shortest": 4,
          "action_budget": 13,
          "travelled": 13,
          "actions": 13,
          "success": false,
          "end_reason": "budget_expired",
          "spl": 0.0
        },
        {
          "chest": 2,
          "acquired_step": 31,
          "shortest": 2,
          "observed_oracle_shortest": 2,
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
  "calls": 2,
  "complete": true,
  "resolved_models": [
    "openai/gpt-5.6-luna"
  ],
  "homing_diagnostics": {
    "artifact_acquired": true,
    "reached_home_after_artifact": true,
    "home_observation_steps": [
      44,
      45
    ],
    "home_decision_opportunities": 1,
    "missed_home_declarations": 0,
    "declaration_success": true,
    "wrong_declaration": false,
    "interpretation": "Occupancy and actions only; no claim about internal pose or recognition"
  },
  "phase_complete": true,
  "stop_reason": "success",
  "input_tokens": 2993,
  "output_tokens": 359,
  "reasoning_tokens": 252,
  "cost_usd": 0.0011787500000000001
}
