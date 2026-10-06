# Épisode LLM

{
  "environment": {
    "engine_version": "0.1.0",
    "scenario": "maze-gen-nd-v1-s4001",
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
    "travelled_units": 419,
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
        4,
        4,
        4,
        5,
        5,
        5,
        5,
        6,
        6,
        8,
        8,
        8
      ],
      "mean": 5.3076923076923075,
      "max": 8
    },
    "recall": {
      "eligible_events": 2,
      "active_events": 0,
      "recall_success": 0.5,
      "recall_spl": 0.20833333333333334,
      "micro_path_ratio": 0.42105263157894735,
      "events": [
        {
          "chest": 1,
          "acquired_step": 60,
          "shortest": 5,
          "observed_oracle_shortest": 5,
          "action_budget": 16,
          "travelled": 12,
          "actions": 13,
          "success": true,
          "end_reason": "opened",
          "spl": 0.4166666666666667
        },
        {
          "chest": 2,
          "acquired_step": 73,
          "shortest": 3,
          "observed_oracle_shortest": 3,
          "action_budget": 10,
          "travelled": 7,
          "actions": 7,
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
    "openai/gpt-6-luna"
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
  "input_tokens": 166170,
  "output_tokens": 40963,
  "reasoning_tokens": 26652,
  "cost_usd": 0.04122855
}
