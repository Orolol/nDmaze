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
    "steps": 62,
    "moves": 59,
    "travelled_units": 262,
    "invalid_action_rate": 0.0,
    "done": true,
    "outcome": "wrong_home",
    "quest_completion": 1.0,
    "homing_spl": 0.0,
    "homing_shortest": 1,
    "homing_travelled": 34,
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
      "micro_path_ratio": 1.5,
      "events": [
        {
          "chest": 1,
          "acquired_step": 4,
          "shortest": 3,
          "observed_oracle_shortest": 2,
          "action_budget": 10,
          "travelled": 2,
          "actions": 3,
          "success": true,
          "end_reason": "opened",
          "spl": 1.0
        }
      ]
    }
  },
  "model_response_errors": 0,
  "calls": 62,
  "complete": true,
  "resolved_models": [
    "openai/gpt-5.6-luna"
  ],
  "homing_diagnostics": {
    "artifact_acquired": true,
    "reached_home_after_artifact": true,
    "home_observation_steps": [
      28,
      34,
      36,
      38,
      40,
      46,
      48,
      50,
      54,
      58
    ],
    "home_decision_opportunities": 10,
    "missed_home_declarations": 10,
    "declaration_success": false,
    "wrong_declaration": true,
    "interpretation": "Occupancy and actions only; no claim about internal pose or recognition"
  },
  "phase_complete": true,
  "stop_reason": "wrong_home",
  "input_tokens": 110351,
  "output_tokens": 32204,
  "reasoning_tokens": 27053,
  "cost_usd": 0.0661376
}
