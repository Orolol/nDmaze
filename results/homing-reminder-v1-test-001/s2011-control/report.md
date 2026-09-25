# Épisode LLM

{
  "environment": {
    "engine_version": "0.1.0",
    "scenario": "maze-gen-v1-s2011",
    "renderer_version": "exact-en-v1",
    "orientation": "full-24",
    "odometry": "exact",
    "aliasing": "low",
    "step_budget": 68,
    "recall_beta": 3.0,
    "path_cost": "corridor_moves",
    "recall_action_budget_rule": "ceil(beta * shortest_known_path) + 1",
    "homing_reference": "full_graph_at_artifact_acquisition",
    "steps": 44,
    "moves": 40,
    "travelled_units": 199,
    "invalid_action_rate": 0.022727272727272728,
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
        3,
        4,
        5,
        6,
        6,
        7,
        7,
        8,
        8,
        8,
        8
      ],
      "mean": 5.615384615384615,
      "max": 8
    },
    "recall": {
      "eligible_events": 2,
      "active_events": 0,
      "recall_success": 1.0,
      "recall_spl": 0.6666666666666666,
      "micro_path_ratio": 0.6666666666666666,
      "events": [
        {
          "chest": 1,
          "acquired_step": 17,
          "shortest": 4,
          "observed_oracle_shortest": 3,
          "action_budget": 13,
          "travelled": 3,
          "actions": 4,
          "success": true,
          "end_reason": "opened",
          "spl": 1.0
        },
        {
          "chest": 2,
          "acquired_step": 21,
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
  "calls": 16,
  "complete": true,
  "resolved_models": [
    "openai/gpt-5.6-luna"
  ],
  "homing_diagnostics": {
    "artifact_acquired": true,
    "reached_home_after_artifact": true,
    "home_observation_steps": [
      34,
      36,
      38
    ],
    "home_decision_opportunities": 3,
    "missed_home_declarations": 3,
    "declaration_success": false,
    "wrong_declaration": true,
    "interpretation": "Occupancy and actions only; no claim about internal pose or recognition"
  },
  "phase_complete": true,
  "stop_reason": "wrong_home",
  "input_tokens": 27864,
  "output_tokens": 4812,
  "reasoning_tokens": 3597,
  "cost_usd": 0.012738
}
