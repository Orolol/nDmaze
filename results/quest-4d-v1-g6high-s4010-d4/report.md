# Épisode LLM

{
  "environment": {
    "engine_version": "0.1.0",
    "scenario": "maze-gen-nd-v1-s4010",
    "renderer_version": "exact-en-nd-v1",
    "orientation": "full-192",
    "odometry": "exact",
    "aliasing": "low",
    "step_budget": 80,
    "recall_beta": 3.0,
    "path_cost": "corridor_moves",
    "recall_action_budget_rule": "ceil(beta * shortest_known_path) + 1",
    "homing_reference": "full_graph_at_artifact_acquisition",
    "steps": 75,
    "moves": 70,
    "travelled_units": 257,
    "invalid_action_rate": 0.02666666666666667,
    "done": true,
    "outcome": "wrong_home",
    "quest_completion": 1.0,
    "homing_spl": 0.0,
    "homing_shortest": 1,
    "homing_travelled": 47,
    "corridors": {
      "unit_lengths": [
        1,
        1,
        2,
        2,
        2,
        3,
        3,
        5,
        5,
        5,
        6,
        7,
        7
      ],
      "mean": 3.769230769230769,
      "max": 7
    },
    "recall": {
      "eligible_events": 2,
      "active_events": 0,
      "recall_success": 1.0,
      "recall_spl": 0.8571428571428572,
      "micro_path_ratio": 0.7777777777777778,
      "events": [
        {
          "chest": 1,
          "acquired_step": 15,
          "shortest": 2,
          "observed_oracle_shortest": 2,
          "action_budget": 7,
          "travelled": 2,
          "actions": 4,
          "success": true,
          "end_reason": "opened",
          "spl": 1.0
        },
        {
          "chest": 2,
          "acquired_step": 19,
          "shortest": 5,
          "observed_oracle_shortest": 1,
          "action_budget": 16,
          "travelled": 7,
          "actions": 8,
          "success": true,
          "end_reason": "opened",
          "spl": 0.7142857142857143
        }
      ]
    }
  },
  "model_response_errors": 1,
  "calls": 75,
  "complete": true,
  "resolved_models": [
    "openai/gpt-6-luna"
  ],
  "homing_diagnostics": {
    "artifact_acquired": true,
    "reached_home_after_artifact": true,
    "home_observation_steps": [
      48,
      50,
      54,
      72
    ],
    "home_decision_opportunities": 4,
    "missed_home_declarations": 4,
    "declaration_success": false,
    "wrong_declaration": true,
    "interpretation": "Occupancy and actions only; no claim about internal pose or recognition"
  },
  "phase_complete": true,
  "stop_reason": "wrong_home",
  "input_tokens": 139563,
  "output_tokens": 69801,
  "reasoning_tokens": 54904,
  "cost_usd": 0.05232205
}
