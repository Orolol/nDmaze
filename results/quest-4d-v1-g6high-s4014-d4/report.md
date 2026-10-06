# Épisode LLM

{
  "environment": {
    "engine_version": "0.1.0",
    "scenario": "maze-gen-nd-v1-s4014",
    "renderer_version": "exact-en-nd-v1",
    "orientation": "full-192",
    "odometry": "exact",
    "aliasing": "low",
    "step_budget": 80,
    "recall_beta": 3.0,
    "path_cost": "corridor_moves",
    "recall_action_budget_rule": "ceil(beta * shortest_known_path) + 1",
    "homing_reference": "full_graph_at_artifact_acquisition",
    "steps": 29,
    "moves": 26,
    "travelled_units": 110,
    "invalid_action_rate": 0.0,
    "done": true,
    "outcome": "wrong_home",
    "quest_completion": 1.0,
    "homing_spl": 0.0,
    "homing_shortest": 2,
    "homing_travelled": 8,
    "corridors": {
      "unit_lengths": [
        1,
        1,
        1,
        1,
        1,
        2,
        2,
        4,
        4,
        5,
        7,
        7,
        8
      ],
      "mean": 3.3846153846153846,
      "max": 8
    },
    "recall": {
      "eligible_events": 1,
      "active_events": 0,
      "recall_success": 1.0,
      "recall_spl": 0.7142857142857143,
      "micro_path_ratio": 0.7142857142857143,
      "events": [
        {
          "chest": 2,
          "acquired_step": 12,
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
  "model_response_errors": 0,
  "calls": 29,
  "complete": true,
  "resolved_models": [
    "openai/gpt-6-luna"
  ],
  "homing_diagnostics": {
    "artifact_acquired": true,
    "reached_home_after_artifact": false,
    "home_observation_steps": [],
    "home_decision_opportunities": 0,
    "missed_home_declarations": 0,
    "declaration_success": false,
    "wrong_declaration": true,
    "interpretation": "Occupancy and actions only; no claim about internal pose or recognition"
  },
  "phase_complete": true,
  "stop_reason": "wrong_home",
  "input_tokens": 53972,
  "output_tokens": 18269,
  "reasoning_tokens": 13585,
  "cost_usd": 0.0158378
}
