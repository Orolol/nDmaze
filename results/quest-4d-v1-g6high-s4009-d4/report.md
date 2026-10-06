# Épisode LLM

{
  "environment": {
    "engine_version": "0.1.0",
    "scenario": "maze-gen-nd-v1-s4009",
    "renderer_version": "exact-en-nd-v1",
    "orientation": "full-192",
    "odometry": "exact",
    "aliasing": "low",
    "step_budget": 80,
    "recall_beta": 3.0,
    "path_cost": "corridor_moves",
    "recall_action_budget_rule": "ceil(beta * shortest_known_path) + 1",
    "homing_reference": "full_graph_at_artifact_acquisition",
    "steps": 56,
    "moves": 50,
    "travelled_units": 232,
    "invalid_action_rate": 0.05357142857142857,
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
        3,
        3,
        4,
        4,
        5,
        6,
        6,
        7,
        7,
        7
      ],
      "mean": 4.461538461538462,
      "max": 7
    },
    "recall": {
      "eligible_events": 2,
      "active_events": 0,
      "recall_success": 1.0,
      "recall_spl": 0.7272727272727273,
      "micro_path_ratio": 0.5384615384615384,
      "events": [
        {
          "chest": 1,
          "acquired_step": 39,
          "shortest": 5,
          "observed_oracle_shortest": 3,
          "action_budget": 16,
          "travelled": 11,
          "actions": 12,
          "success": true,
          "end_reason": "opened",
          "spl": 0.45454545454545453
        },
        {
          "chest": 2,
          "acquired_step": 51,
          "shortest": 2,
          "observed_oracle_shortest": 2,
          "action_budget": 7,
          "travelled": 2,
          "actions": 3,
          "success": true,
          "end_reason": "opened",
          "spl": 1.0
        }
      ]
    }
  },
  "model_response_errors": 1,
  "calls": 56,
  "complete": true,
  "resolved_models": [
    "openai/gpt-6-luna"
  ],
  "homing_diagnostics": {
    "artifact_acquired": true,
    "reached_home_after_artifact": true,
    "home_observation_steps": [
      55,
      56
    ],
    "home_decision_opportunities": 1,
    "missed_home_declarations": 0,
    "declaration_success": true,
    "wrong_declaration": false,
    "interpretation": "Occupancy and actions only; no claim about internal pose or recognition"
  },
  "phase_complete": true,
  "stop_reason": "success",
  "input_tokens": 106807,
  "output_tokens": 40350,
  "reasoning_tokens": 31181,
  "cost_usd": 0.033503775
}
