# Épisode LLM

{
  "environment": {
    "engine_version": "0.1.0",
    "scenario": "maze-gen-nd-v1-s990",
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
    "travelled_units": 267,
    "invalid_action_rate": 0.0,
    "done": true,
    "outcome": "step_budget_expired",
    "quest_completion": 1.0,
    "homing_spl": 0.0,
    "homing_shortest": 2,
    "homing_travelled": 65,
    "corridors": {
      "unit_lengths": [
        1,
        1,
        1,
        2,
        2,
        3,
        4,
        4,
        4,
        5,
        6,
        7,
        8
      ],
      "mean": 3.6923076923076925,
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
          "acquired_step": 4,
          "shortest": 1,
          "observed_oracle_shortest": 1,
          "action_budget": 4,
          "travelled": 1,
          "actions": 2,
          "success": true,
          "end_reason": "opened",
          "spl": 1.0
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
    "artifact_acquired": true,
    "reached_home_after_artifact": true,
    "home_observation_steps": [
      22,
      30,
      32,
      34,
      36,
      38,
      49,
      51,
      55
    ],
    "home_decision_opportunities": 9,
    "missed_home_declarations": 9,
    "declaration_success": false,
    "wrong_declaration": false,
    "interpretation": "Occupancy and actions only; no claim about internal pose or recognition"
  },
  "phase_complete": true,
  "stop_reason": "step_budget_expired",
  "input_tokens": 136160,
  "output_tokens": 38526,
  "reasoning_tokens": 31638,
  "cost_usd": 0.08022285
}
