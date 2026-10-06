# Épisode LLM

{
  "environment": {
    "engine_version": "0.1.0",
    "scenario": "maze-gen-nd-v1-s4014",
    "renderer_version": "exact-en-nd-v1",
    "orientation": "full-192",
    "odometry": "exact",
    "aliasing": "low",
    "step_budget": 80,
    "recall_beta": 3.0,
    "path_cost": "corridor_moves",
    "recall_action_budget_rule": "ceil(beta * shortest_known_path) + 1",
    "homing_reference": "full_graph_at_artifact_acquisition",
    "steps": 57,
    "moves": 54,
    "travelled_units": 195,
    "invalid_action_rate": 0.0,
    "done": true,
    "outcome": "wrong_home",
    "quest_completion": 1.0,
    "homing_spl": 0.0,
    "homing_shortest": 2,
    "homing_travelled": 23,
    "corridors": {
      "unit_lengths": [
        1,
        1,
        1,
        1,
        1,
        2,
        2,
        4,
        4,
        5,
        7,
        7,
        8
      ],
      "mean": 3.3846153846153846,
      "max": 8
    },
    "recall": {
      "eligible_events": 2,
      "active_events": 0,
      "recall_success": 1.0,
      "recall_spl": 0.5,
      "micro_path_ratio": 0.5,
      "events": [
        {
          "chest": 1,
          "acquired_step": 25,
          "shortest": 2,
          "observed_oracle_shortest": 2,
          "action_budget": 7,
          "travelled": 4,
          "actions": 5,
          "success": true,
          "end_reason": "opened",
          "spl": 0.5
        },
        {
          "chest": 2,
          "acquired_step": 30,
          "shortest": 1,
          "observed_oracle_shortest": 1,
          "action_budget": 4,
          "travelled": 2,
          "actions": 3,
          "success": true,
          "end_reason": "opened",
          "spl": 0.5
        }
      ]
    }
  },
  "model_response_errors": 0,
  "calls": 57,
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
  "input_tokens": 102168,
  "output_tokens": 16947,
  "reasoning_tokens": 12291,
  "cost_usd": 0.04578845
}
