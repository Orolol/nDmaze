# Épisode LLM

{
  "environment": {
    "engine_version": "0.1.0",
    "scenario": "maze-gen-nd-v1-s4000",
    "renderer_version": "exact-en-nd-v1",
    "orientation": "full-192",
    "odometry": "exact",
    "aliasing": "low",
    "step_budget": 80,
    "recall_beta": 3.0,
    "path_cost": "corridor_moves",
    "recall_action_budget_rule": "ceil(beta * shortest_known_path) + 1",
    "homing_reference": "full_graph_at_artifact_acquisition",
    "steps": 80,
    "moves": 78,
    "travelled_units": 403,
    "invalid_action_rate": 0.0125,
    "done": true,
    "outcome": "step_budget_expired",
    "quest_completion": 0.5,
    "homing_spl": null,
    "homing_shortest": null,
    "homing_travelled": 0,
    "corridors": {
      "unit_lengths": [
        1,
        1,
        3,
        3,
        4,
        4,
        5,
        6,
        7,
        7,
        7,
        7,
        8
      ],
      "mean": 4.846153846153846,
      "max": 8
    },
    "recall": {
      "eligible_events": 1,
      "active_events": 0,
      "recall_success": 0.0,
      "recall_spl": 0.0,
      "micro_path_ratio": 1.0,
      "events": [
        {
          "chest": 2,
          "acquired_step": 77,
          "shortest": 3,
          "observed_oracle_shortest": 3,
          "action_budget": 10,
          "travelled": 3,
          "actions": 3,
          "success": false,
          "end_reason": "episode_ended",
          "spl": 0.0
        }
      ]
    }
  },
  "model_response_errors": 0,
  "calls": 80,
  "complete": true,
  "resolved_models": [
    "openai/gpt-5.6-luna"
  ],
  "homing_diagnostics": {
    "artifact_acquired": false,
    "reached_home_after_artifact": false,
    "home_observation_steps": [],
    "home_decision_opportunities": 0,
    "missed_home_declarations": 0,
    "declaration_success": false,
    "wrong_declaration": false,
    "interpretation": "Occupancy and actions only; no claim about internal pose or recognition"
  },
  "phase_complete": true,
  "stop_reason": "step_budget_expired",
  "input_tokens": 154042,
  "output_tokens": 18524,
  "reasoning_tokens": 9753,
  "cost_usd": 0.0606897
}
