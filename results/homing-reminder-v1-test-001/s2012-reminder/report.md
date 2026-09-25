# Épisode LLM

{
  "environment": {
    "engine_version": "0.1.0",
    "scenario": "maze-gen-v1-s2012",
    "renderer_version": "exact-en-v1",
    "orientation": "full-24",
    "odometry": "exact",
    "aliasing": "low",
    "step_budget": 69,
    "recall_beta": 3.0,
    "path_cost": "corridor_moves",
    "recall_action_budget_rule": "ceil(beta * shortest_known_path) + 1",
    "homing_reference": "full_graph_at_artifact_acquisition",
    "steps": 69,
    "moves": 65,
    "travelled_units": 342,
    "invalid_action_rate": 0.028985507246376812,
    "done": true,
    "outcome": "step_budget_expired",
    "quest_completion": 1.0,
    "homing_spl": 0.0,
    "homing_shortest": 1,
    "homing_travelled": 40,
    "corridors": {
      "unit_lengths": [
        1,
        3,
        4,
        4,
        5,
        5,
        6,
        6,
        7,
        7,
        8,
        8,
        8
      ],
      "mean": 5.538461538461538,
      "max": 8
    },
    "recall": {
      "eligible_events": 2,
      "active_events": 0,
      "recall_success": 1.0,
      "recall_spl": 0.41666666666666663,
      "micro_path_ratio": 0.4,
      "events": [
        {
          "chest": 1,
          "acquired_step": 17,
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
          "acquired_step": 22,
          "shortest": 2,
          "observed_oracle_shortest": 2,
          "action_budget": 7,
          "travelled": 6,
          "actions": 7,
          "success": true,
          "end_reason": "opened",
          "spl": 0.3333333333333333
        }
      ]
    }
  },
  "model_response_errors": 0,
  "calls": 40,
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
    "wrong_declaration": false,
    "interpretation": "Occupancy and actions only; no claim about internal pose or recognition"
  },
  "phase_complete": true,
  "stop_reason": "step_budget_expired",
  "input_tokens": 68242,
  "output_tokens": 20960,
  "reasoning_tokens": 17954,
  "cost_usd": 0.0422065
}
