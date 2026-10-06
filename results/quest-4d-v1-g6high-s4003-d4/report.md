# Épisode LLM

{
  "environment": {
    "engine_version": "0.1.0",
    "scenario": "maze-gen-nd-v1-s4003",
    "renderer_version": "exact-en-nd-v1",
    "orientation": "full-192",
    "odometry": "exact",
    "aliasing": "low",
    "step_budget": 80,
    "recall_beta": 3.0,
    "path_cost": "corridor_moves",
    "recall_action_budget_rule": "ceil(beta * shortest_known_path) + 1",
    "homing_reference": "full_graph_at_artifact_acquisition",
    "steps": 46,
    "moves": 40,
    "travelled_units": 181,
    "invalid_action_rate": 0.06521739130434782,
    "done": true,
    "outcome": "wrong_home",
    "quest_completion": 1.0,
    "homing_spl": 0.0,
    "homing_shortest": 1,
    "homing_travelled": 6,
    "corridors": {
      "unit_lengths": [
        1,
        1,
        2,
        3,
        4,
        4,
        5,
        5,
        5,
        7,
        7,
        8,
        8
      ],
      "mean": 4.615384615384615,
      "max": 8
    },
    "recall": {
      "eligible_events": 1,
      "active_events": 0,
      "recall_success": 1.0,
      "recall_spl": 1.0,
      "micro_path_ratio": 1.0,
      "events": [
        {
          "chest": 1,
          "acquired_step": 7,
          "shortest": 3,
          "observed_oracle_shortest": 2,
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
  "model_response_errors": 3,
  "calls": 46,
  "complete": true,
  "resolved_models": [
    "openai/gpt-6-luna"
  ],
  "homing_diagnostics": {
    "artifact_acquired": true,
    "reached_home_after_artifact": true,
    "home_observation_steps": [
      38,
      39,
      41,
      42
    ],
    "home_decision_opportunities": 4,
    "missed_home_declarations": 4,
    "declaration_success": false,
    "wrong_declaration": true,
    "interpretation": "Occupancy and actions only; no claim about internal pose or recognition"
  },
  "phase_complete": true,
  "stop_reason": "wrong_home",
  "input_tokens": 88460,
  "output_tokens": 56127,
  "reasoning_tokens": 44587,
  "cost_usd": 0.039074225
}
