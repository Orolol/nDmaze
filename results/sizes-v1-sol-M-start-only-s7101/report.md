# Épisode LLM

{
  "environment": {
    "engine_version": "0.1.0",
    "scenario": "maze-gen-nd-v1-s7101-M-start-only",
    "renderer_version": "exact-en-nd-v1",
    "orientation": "full-192",
    "odometry": "exact",
    "aliasing": "low",
    "step_budget": 200,
    "recall_beta": 3.0,
    "path_cost": "corridor_moves",
    "recall_action_budget_rule": "ceil(beta * shortest_known_path) + 1",
    "homing_reference": "full_graph_at_artifact_acquisition",
    "steps": 55,
    "moves": 50,
    "travelled_units": 230,
    "invalid_action_rate": 0.0,
    "done": true,
    "outcome": "success",
    "quest_completion": 1.0,
    "homing_spl": 1.0,
    "homing_shortest": 1,
    "homing_travelled": 1,
    "corridors": {
      "unit_lengths": [
        1,
        1,
        1,
        2,
        2,
        3,
        3,
        3,
        3,
        3,
        3,
        4,
        4,
        4,
        4,
        5,
        5,
        5,
        5,
        5,
        6,
        6,
        6,
        6,
        7,
        7,
        7,
        7,
        7,
        7,
        7,
        7,
        8
      ],
      "mean": 4.666666666666667,
      "max": 8
    },
    "recall": {
      "eligible_events": 3,
      "active_events": 0,
      "recall_success": 1.0,
      "recall_spl": 1.0,
      "micro_path_ratio": 1.0,
      "events": [
        {
          "chest": 1,
          "acquired_step": 12,
          "shortest": 4,
          "observed_oracle_shortest": 4,
          "action_budget": 13,
          "travelled": 4,
          "actions": 5,
          "success": true,
          "end_reason": "opened",
          "spl": 1.0
        },
        {
          "chest": 3,
          "acquired_step": 45,
          "shortest": 3,
          "observed_oracle_shortest": 3,
          "action_budget": 10,
          "travelled": 3,
          "actions": 4,
          "success": true,
          "end_reason": "opened",
          "spl": 1.0
        },
        {
          "chest": 4,
          "acquired_step": 49,
          "shortest": 3,
          "observed_oracle_shortest": 3,
          "action_budget": 10,
          "travelled": 3,
          "actions": 4,
          "success": true,
          "end_reason": "opened",
          "spl": 1.0
        }
      ]
    }
  },
  "model_response_errors": 0,
  "calls": 55,
  "complete": true,
  "resolved_models": [
    "openai/gpt-6.1-sol"
  ],
  "homing_diagnostics": {
    "artifact_acquired": true,
    "reached_home_after_artifact": true,
    "home_observation_steps": [
      54,
      55
    ],
    "home_decision_opportunities": 1,
    "missed_home_declarations": 0,
    "declaration_success": true,
    "wrong_declaration": false,
    "interpretation": "Occupancy and actions only; no claim about internal pose or recognition"
  },
  "phase_complete": true,
  "stop_reason": "success",
  "input_tokens": 127986,
  "output_tokens": 43582,
  "reasoning_tokens": 11762,
  "cost_usd": 0.755333
}
