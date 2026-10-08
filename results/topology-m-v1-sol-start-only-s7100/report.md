# Épisode LLM

{
  "environment": {
    "engine_version": "0.1.0",
    "scenario": "maze-gen-nd-v1-s7100-M-start-only",
    "renderer_version": "exact-en-nd-v1",
    "orientation": "full-192",
    "odometry": "topology-only",
    "aliasing": "low",
    "step_budget": 200,
    "recall_beta": 3.0,
    "path_cost": "corridor_moves",
    "recall_action_budget_rule": "ceil(beta * shortest_known_path) + 1",
    "homing_reference": "full_graph_at_artifact_acquisition",
    "steps": 86,
    "moves": 81,
    "travelled_units": 350,
    "invalid_action_rate": 0.0,
    "done": true,
    "outcome": "success",
    "quest_completion": 1.0,
    "homing_spl": 1.0,
    "homing_shortest": 2,
    "homing_travelled": 2,
    "corridors": {
      "unit_lengths": [
        1,
        1,
        1,
        2,
        2,
        2,
        2,
        2,
        3,
        3,
        3,
        3,
        4,
        4,
        4,
        4,
        4,
        5,
        5,
        5,
        5,
        5,
        5,
        5,
        6,
        6,
        7,
        7,
        7,
        8,
        8,
        8,
        8
      ],
      "mean": 4.393939393939394,
      "max": 8
    },
    "recall": {
      "eligible_events": 4,
      "active_events": 0,
      "recall_success": 1.0,
      "recall_spl": 0.6388888888888888,
      "micro_path_ratio": 0.5714285714285714,
      "events": [
        {
          "chest": 1,
          "acquired_step": 51,
          "shortest": 8,
          "observed_oracle_shortest": 8,
          "action_budget": 25,
          "travelled": 12,
          "actions": 13,
          "success": true,
          "end_reason": "opened",
          "spl": 0.6666666666666666
        },
        {
          "chest": 2,
          "acquired_step": 64,
          "shortest": 5,
          "observed_oracle_shortest": 5,
          "action_budget": 16,
          "travelled": 9,
          "actions": 10,
          "success": true,
          "end_reason": "opened",
          "spl": 0.5555555555555556
        },
        {
          "chest": 3,
          "acquired_step": 74,
          "shortest": 1,
          "observed_oracle_shortest": 1,
          "action_budget": 4,
          "travelled": 1,
          "actions": 2,
          "success": true,
          "end_reason": "opened",
          "spl": 1.0
        },
        {
          "chest": 4,
          "acquired_step": 76,
          "shortest": 2,
          "observed_oracle_shortest": 2,
          "action_budget": 7,
          "travelled": 6,
          "actions": 7,
          "success": true,
          "end_reason": "opened",
          "spl": 0.3333333333333333
        }
      ]
    }
  },
  "model_response_errors": 0,
  "calls": 86,
  "complete": true,
  "resolved_models": [
    "openai/gpt-6.1-sol"
  ],
  "homing_diagnostics": {
    "artifact_acquired": true,
    "reached_home_after_artifact": true,
    "home_observation_steps": [
      85,
      86
    ],
    "home_decision_opportunities": 1,
    "missed_home_declarations": 0,
    "declaration_success": true,
    "wrong_declaration": false,
    "interpretation": "Occupancy and actions only; no claim about internal pose or recognition"
  },
  "phase_complete": true,
  "stop_reason": "success",
  "input_tokens": 197689,
  "output_tokens": 108056,
  "reasoning_tokens": 18711,
  "cost_usd": 1.5738115
}
