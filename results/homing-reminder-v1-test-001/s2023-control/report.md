# Épisode LLM

{
  "environment": {
    "engine_version": "0.1.0",
    "scenario": "maze-gen-v1-s2023",
    "renderer_version": "exact-en-v1",
    "orientation": "full-24",
    "odometry": "exact",
    "aliasing": "low",
    "step_budget": 111,
    "recall_beta": 3.0,
    "path_cost": "corridor_moves",
    "recall_action_budget_rule": "ceil(beta * shortest_known_path) + 1",
    "homing_reference": "full_graph_at_artifact_acquisition",
    "steps": 87,
    "moves": 79,
    "travelled_units": 346,
    "invalid_action_rate": 0.05747126436781609,
    "done": true,
    "outcome": "wrong_home",
    "quest_completion": 1.0,
    "homing_spl": 0.0,
    "homing_shortest": 1,
    "homing_travelled": 15,
    "corridors": {
      "unit_lengths": [
        1,
        2,
        2,
        3,
        3,
        3,
        5,
        6,
        6,
        7,
        8,
        8,
        8
      ],
      "mean": 4.769230769230769,
      "max": 8
    },
    "recall": {
      "eligible_events": 2,
      "active_events": 0,
      "recall_success": 0.5,
      "recall_spl": 0.3333333333333333,
      "micro_path_ratio": 0.46153846153846156,
      "events": [
        {
          "chest": 1,
          "acquired_step": 55,
          "shortest": 4,
          "observed_oracle_shortest": 4,
          "action_budget": 13,
          "travelled": 6,
          "actions": 8,
          "success": true,
          "end_reason": "opened",
          "spl": 0.6666666666666666
        },
        {
          "chest": 2,
          "acquired_step": 63,
          "shortest": 2,
          "observed_oracle_shortest": 2,
          "action_budget": 7,
          "travelled": 7,
          "actions": 7,
          "success": false,
          "end_reason": "budget_expired",
          "spl": 0.0
        }
      ]
    }
  },
  "model_response_errors": 0,
  "calls": 16,
  "complete": true,
  "resolved_models": [
    "openai/gpt-5.6-luna"
  ],
  "homing_diagnostics": {
    "artifact_acquired": true,
    "reached_home_after_artifact": true,
    "home_observation_steps": [
      73,
      75,
      77,
      79
    ],
    "home_decision_opportunities": 4,
    "missed_home_declarations": 4,
    "declaration_success": false,
    "wrong_declaration": true,
    "interpretation": "Occupancy and actions only; no claim about internal pose or recognition"
  },
  "phase_complete": true,
  "stop_reason": "wrong_home",
  "input_tokens": 25447,
  "output_tokens": 6837,
  "reasoning_tokens": 5712,
  "cost_usd": 0.01456375
}
