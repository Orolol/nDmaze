# Épisode LLM

{
  "environment": {
    "engine_version": "0.1.0",
    "scenario": "maze-gen-v1-s5009",
    "renderer_version": "exact-en-v1",
    "orientation": "full-24",
    "odometry": "exact",
    "aliasing": "low",
    "step_budget": 80,
    "recall_beta": 3.0,
    "path_cost": "corridor_moves",
    "recall_action_budget_rule": "ceil(beta * shortest_known_path) + 1",
    "homing_reference": "full_graph_at_artifact_acquisition",
    "steps": 54,
    "moves": 51,
    "travelled_units": 169,
    "invalid_action_rate": 0.0,
    "done": true,
    "outcome": "wrong_home",
    "quest_completion": 1.0,
    "homing_spl": 0.0,
    "homing_shortest": 3,
    "homing_travelled": 20,
    "corridors": {
      "unit_lengths": [
        1,
        2,
        2,
        2,
        3,
        3,
        3,
        3,
        4,
        5,
        6,
        7,
        7
      ],
      "mean": 3.6923076923076925,
      "max": 7
    },
    "recall": {
      "eligible_events": 1,
      "active_events": 0,
      "recall_success": 1.0,
      "recall_spl": 0.4,
      "micro_path_ratio": 0.4,
      "events": [
        {
          "chest": 2,
          "acquired_step": 27,
          "shortest": 2,
          "observed_oracle_shortest": 1,
          "action_budget": 7,
          "travelled": 5,
          "actions": 6,
          "success": true,
          "end_reason": "opened",
          "spl": 0.4
        }
      ]
    }
  },
  "model_response_errors": 0,
  "calls": 54,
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
  "input_tokens": 85130,
  "output_tokens": 44513,
  "reasoning_tokens": 34659,
  "cost_usd": 0.032853775
}
