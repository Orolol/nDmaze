# Épisode LLM

{
  "environment": {
    "engine_version": "0.1.0",
    "scenario": "maze-gen-v1-s5008",
    "renderer_version": "exact-en-v1",
    "orientation": "full-24",
    "odometry": "exact",
    "aliasing": "low",
    "step_budget": 80,
    "recall_beta": 3.0,
    "path_cost": "corridor_moves",
    "recall_action_budget_rule": "ceil(beta * shortest_known_path) + 1",
    "homing_reference": "full_graph_at_artifact_acquisition",
    "steps": 42,
    "moves": 38,
    "travelled_units": 174,
    "invalid_action_rate": 0.023809523809523808,
    "done": true,
    "outcome": "wrong_home",
    "quest_completion": 1.0,
    "homing_spl": 0.0,
    "homing_shortest": 1,
    "homing_travelled": 2,
    "corridors": {
      "unit_lengths": [
        2,
        2,
        3,
        3,
        4,
        4,
        5,
        5,
        5,
        6,
        6,
        7,
        7
      ],
      "mean": 4.538461538461538,
      "max": 7
    },
    "recall": {
      "eligible_events": 2,
      "active_events": 0,
      "recall_success": 1.0,
      "recall_spl": 0.478021978021978,
      "micro_path_ratio": 0.45,
      "events": [
        {
          "chest": 1,
          "acquired_step": 17,
          "shortest": 5,
          "observed_oracle_shortest": 4,
          "action_budget": 16,
          "travelled": 13,
          "actions": 14,
          "success": true,
          "end_reason": "opened",
          "spl": 0.38461538461538464
        },
        {
          "chest": 2,
          "acquired_step": 31,
          "shortest": 4,
          "observed_oracle_shortest": 3,
          "action_budget": 13,
          "travelled": 7,
          "actions": 8,
          "success": true,
          "end_reason": "opened",
          "spl": 0.5714285714285714
        }
      ]
    }
  },
  "model_response_errors": 0,
  "calls": 42,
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
  "input_tokens": 66332,
  "output_tokens": 9568,
  "reasoning_tokens": 5585,
  "cost_usd": 0.02797525
}
