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
    "steps": 53,
    "moves": 48,
    "travelled_units": 221,
    "invalid_action_rate": 0.03773584905660377,
    "done": true,
    "outcome": "wrong_home",
    "quest_completion": 1.0,
    "homing_spl": 0.0,
    "homing_shortest": 1,
    "homing_travelled": 3,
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
      "eligible_events": 1,
      "active_events": 0,
      "recall_success": 1.0,
      "recall_spl": 0.5,
      "micro_path_ratio": 0.5,
      "events": [
        {
          "chest": 2,
          "acquired_step": 40,
          "shortest": 4,
          "observed_oracle_shortest": 1,
          "action_budget": 13,
          "travelled": 8,
          "actions": 9,
          "success": true,
          "end_reason": "opened",
          "spl": 0.5
        }
      ]
    }
  },
  "model_response_errors": 0,
  "calls": 53,
  "complete": true,
  "resolved_models": [
    "openai/gpt-5.6-luna"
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
  "input_tokens": 95921,
  "output_tokens": 12090,
  "reasoning_tokens": 7227,
  "cost_usd": 0.0384439
}
