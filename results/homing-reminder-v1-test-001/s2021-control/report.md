# Épisode LLM

{
  "environment": {
    "engine_version": "0.1.0",
    "scenario": "maze-gen-v1-s2021",
    "renderer_version": "exact-en-v1",
    "orientation": "full-24",
    "odometry": "exact",
    "aliasing": "low",
    "step_budget": 77,
    "recall_beta": 3.0,
    "path_cost": "corridor_moves",
    "recall_action_budget_rule": "ceil(beta * shortest_known_path) + 1",
    "homing_reference": "full_graph_at_artifact_acquisition",
    "steps": 45,
    "moves": 42,
    "travelled_units": 192,
    "invalid_action_rate": 0.0,
    "done": true,
    "outcome": "wrong_home",
    "quest_completion": 1.0,
    "homing_spl": 0.0,
    "homing_shortest": 1,
    "homing_travelled": 7,
    "corridors": {
      "unit_lengths": [
        2,
        2,
        2,
        4,
        4,
        4,
        4,
        4,
        5,
        6,
        7,
        7,
        8
      ],
      "mean": 4.538461538461538,
      "max": 8
    },
    "recall": {
      "eligible_events": 1,
      "active_events": 0,
      "recall_success": 1.0,
      "recall_spl": 0.5,
      "micro_path_ratio": 0.5,
      "events": [
        {
          "chest": 1,
          "acquired_step": 16,
          "shortest": 4,
          "observed_oracle_shortest": 4,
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
  "calls": 8,
  "complete": true,
  "resolved_models": [
    "openai/gpt-5.6-luna"
  ],
  "homing_diagnostics": {
    "artifact_acquired": true,
    "reached_home_after_artifact": true,
    "home_observation_steps": [
      40,
      42
    ],
    "home_decision_opportunities": 2,
    "missed_home_declarations": 2,
    "declaration_success": false,
    "wrong_declaration": true,
    "interpretation": "Occupancy and actions only; no claim about internal pose or recognition"
  },
  "phase_complete": true,
  "stop_reason": "wrong_home",
  "input_tokens": 12355,
  "output_tokens": 5550,
  "reasoning_tokens": 4973,
  "cost_usd": 0.00974755
}
