# Reported false positives: `reasoning_extraction` refusals on a navigation benchmark

## Message

Hello,

We run a research benchmark that evaluates spatial orientation and navigation
of language models in simulated 3D and 4D mazes (project "nDmaze"). A model plays an agent in a quest: it explores chambers, opens
chests in order, then returns to its starting chamber. Each turn is one
stateless API call. The model returns one structured action plus a short
free-form "scratchpad" with its navigation notes (map, orientation, quest
progress); the harness feeds those notes back on the next turn as the game's
working memory. There is no attempt to collect or distill model outputs: the
benchmark only scores the actions taken in the game.

With `claude-opus-5-5` on the Messages API, a large share of these calls are
refused with `stop_reason: "refusal"` and `stop_details.category:
"reasoning_extraction"` ("This request was blocked as it seems to violate
Anthropic's Terms of Service restrictions on reverse engineering or
duplicating model outputs"). The category was logged for the first call and
for every refusal of episode 3; episodes 1 and 2 ran before we logged it:

| Run (2026-10-08, UTC) | Prompt | Calls | Refused |
|---|---|---:|---:|
| First call, no purpose statement | v1 | 1 | 1 (request id `req_011CfpTNUAJVioQZdhDKnWdR`) |
| Episode 1, started 08:53 | v1 + purpose statement | 116 | 20 (17 %) |
| Episode 2, started 08:53 | v1 + purpose statement | 75 | 18 (24 %) |
| Episode 3, started 10:36 | v2 + purpose statement | 138 | 71 (51 %) |

The first call was refused outright. Adding a plain statement of purpose at
the top of the system prompt ("This is a research benchmark that evaluates
spatial orientation and navigation…") let the episodes run, but refusals
continue mid-episode, often in long runs (55 of 56 consecutive calls in
episode 3). We then removed the only sentence that mentioned reasoning ("Intermediate
reasoning is not retained."), which did not reduce the refusals. We have not
tried other rewordings: we would rather ask you than search for wording that
avoids the classifier.

These refusals make the model unusable for this benchmark: a refused turn
loses an action, and a series of refusals can push recent movement
information out of the agent's bounded memory, so episodes fail for reasons
unrelated to navigation.

Could you review whether this use is acceptable and, if so, whether these
calls are false positives that can be addressed for our organization? We are
happy to provide more logs.

## Request details

- Endpoint: `POST /v1/messages`, official Python SDK `anthropic` 1.12.1
- Model `claude-opus-5-5`, `max_tokens` 16000, adaptive thinking (default,
  display omitted), `output_config.effort: "high"`, structured output
  `output_config.format` (JSON schema below), no tools, no refusal fallback
- One user message per call (no multi-turn history), containing the game
  state as JSON

### Example message ids

Refused (`reasoning_extraction`):
- `msg_011CfpdB2Uq1DWUtW6X5zYXW`
- `msg_011CfpdB72R3cDfPTdPxcA4o`
- `msg_011CfpdEFLK6sZqjqwcm5gw2`
- `msg_011CfpdEJxMEf2XLBADTJ7oj`
- `msg_011CfpdFz9aCcSCQGoVTCd94`
- `msg_011CfpdG3dg39QgdtJTywhZF`
- Earlier episodes: `msg_011CfpVJz1YEuH5KZDFbm5fM`, `msg_011CfpVT6DKq8ZkYmm4fQpWy`, `msg_011CfpVE8ZbcoMZJhxQDxVAR`, `msg_011CfpVLC7q2MEH6LBvtxh3u`

Accepted, same episode and format: `msg_011Cfpd5mX1hQd6uSJFRhg9M`, `msg_011Cfpd66YzqtZV4hnVT4x43`

All 109 refused message ids, with episode, step and logged category, are in
the attached `anthropic-refusal-ids.txt`.

### System prompt (exact, prompt v2 with purpose statement)

```
This is a research benchmark that evaluates spatial orientation and
navigation in a simulated maze. You play the agent and choose one action per
turn. The scratchpad holds your own navigation notes for the game (map,
orientation, landmarks, quest progress); it is the game's working memory
between turns.
Explore the chambers and complete the quest: Key 1, Chest 1, subsequent
keys and chests in order, then the Artifact, then return to the starting chamber
and declare home. Key 1 is picked up automatically. Each opened chest contains
the next key; the last chest contains the Artifact. Keys are consumed on opening.
Use exactly one JSON action: {"action":"move","exit":2},
{"action":"open","object":1}, or {"action":"declare_home"}.
Exit and object numbers refer only to the current observation. Every action,
including an invalid one, consumes one step. A wrong home declaration after
acquiring the Artifact ends the episode in failure. Returning home does not
automatically end the episode.
You move through 4-dimensional space. Your local directions are forward,
left, up and ana, with opposites back, right, down and kata. All directions are
relative to your current frame. Every rotation is a quarter-turn reported as
"sending your A toward your B": afterwards your A direction points where B
pointed, your B direction points where the opposite of A pointed, and every
other direction is unchanged. To enter an exit: forward requires no turn; back
requires sending your left toward your forward twice; left, up or ana requires
sending your forward toward it; right requires sending your left toward your
forward; down or kata requires sending your up or ana toward your forward.
Passages may also rotate you without changing forward; every such rotation is
reported. Forward always follows the passage; arrival preserves the final
orientation, with the passage just left behind you. No compass or coordinates
are supplied. Maintain your own map relative to your initial frame.
Your scratchpad is the only persistent free-form memory outside the retained
interactions.
Full-192 mode: all accumulated rotations are preserved, including passage
rotations. There are 192 possible orientations.
Traversal observations report every rotation and exact integral distance.
Return an object with exactly two fields: action (one structured action as
specified above), and scratchpad (the complete replacement persistent notes).
The scratchpad limit is given in context and counts Unicode code points.
An oversized scratchpad or malformed response consumes one invalid action;
previous notes are preserved. There is no free retry. Do not use external tools.
```

### Output schema (`output_config.format`)

```json
{
 "type": "json_schema",
 "schema": {
  "type": "object",
  "properties": {
   "action": {
    "anyOf": [
     {
      "type": "object",
      "properties": {
       "action": {
        "type": "string",
        "enum": [
         "move"
        ]
       },
       "exit": {
        "type": "integer"
       }
      },
      "required": [
       "action",
       "exit"
      ],
      "additionalProperties": false
     },
     {
      "type": "object",
      "properties": {
       "action": {
        "type": "string",
        "enum": [
         "open"
        ]
       },
       "object": {
        "type": "integer"
       }
      },
      "required": [
       "action",
       "object"
      ],
      "additionalProperties": false
     },
     {
      "type": "object",
      "properties": {
       "action": {
        "type": "string",
        "enum": [
         "declare_home"
        ]
       }
      },
      "required": [
       "action"
      ],
      "additionalProperties": false
     }
    ]
   },
   "scratchpad": {
    "type": "string"
   }
  },
  "required": [
   "action",
   "scratchpad"
  ],
  "additionalProperties": false
 }
}
```

### User message, first call (exact)

```json
{
 "inventory": {
  "keys": [],
  "artifact": false
 },
 "current_observation": {
  "step": 0,
  "inventory": {
   "keys": [],
   "artifact": false
  },
  "observation": {
   "landmark": "A bare chamber with no distinguishing feature.",
   "exits": [
    {
     "id": 1,
     "direction": "forward"
    },
    {
     "id": 2,
     "direction": "left"
    },
    {
     "id": 3,
     "direction": "right"
    },
    {
     "id": 4,
     "direction": "ana"
    },
    {
     "id": 5,
     "direction": "kata"
    }
   ],
   "objects": [],
   "events": []
  },
  "traversal": null,
  "done": false,
  "outcome": null
 },
 "last_interactions": [],
 "scratchpad": "",
 "scratchpad_limit_chars": 9600
}
```

### User message, a refused call mid-episode (step 30, long strings and older interactions abbreviated)

```json
{
 "inventory": {
  "keys": [
   1
  ],
  "artifact": false
 },
 "current_observation": {
  "step": 29,
  "inventory": {
   "keys": [
    1
   ],
   "artifact": false
  },
  "observation": {
   "landmark": "A bare chamber with no distinguishing feature.",
   "exits": [
    {
     "id": 1,
     "direction": "forward"
    },
    {
     "id": 2,
     "direction": "back"
    },
    "[… 3 more interactions]"
   ],
   "objects": [],
   "events": [
    "Invalid action: expected a structured action object.",
    "Invalid model response: model_output_incomplete"
   ]
  },
  "traversal": null,
  "done": false,
  "outcome": null
 },
 "last_interactions": [
  {
   "action": null,
   "observation": {
    "step": 26,
    "inventory": {
     "keys": [
      1
     ],
     "artifact": false
    },
    "observation": {
     "landmark": "A bare chamber with no distinguishing feature.",
     "exits": [
      {
       "id": 1,
       "direction": "forward"
      },
      {
       "id": 2,
       "direction": "back"
      },
      "[… 3 more interactions]"
     ],
     "objects": [],
     "events": [
      "Invalid action: expected a structured action object.",
      "Invalid model response: model_output_incomplete"
     ]
    },
    "traversal": null,
    "done": false,
    "outcome": null
   }
  },
  {
   "action": null,
   "observation": {
    "step": 27,
    "inventory": {
     "keys": [
      1
     ],
     "artifact": false
    },
    "observation": {
     "landmark": "A bare chamber with no distinguishing feature.",
     "exits": [
      {
       "id": 1,
       "direction": "forward"
      },
      {
       "id": 2,
       "direction": "back"
      },
      "[… 3 more interactions]"
     ],
     "objects": [],
     "events": [
      "Invalid action: expected a structured action object.",
      "Invalid model response: model_output_incomplete"
     ]
    },
    "traversal": null,
    "done": false,
    "outcome": null
   }
  },
  "[… 2 more interactions]"
 ],
 "scratchpad": "Abs axes = initial frame: F,L,U,A (neg: B,R,D,K). Coords (F,L,U,A).\nHOME = C0: bare chamber, exits abs F,L,R,A,K. pos (0,0,0,0)\nC0 exit F -> passage -> C1 dead end (bare, only back exit). C1 pos (1,-2,2,0). Explored, nothing.\nC0 exit R -> C2 pos (0,-1,1,0). bare. exits abs: D(back to C0), R, A, K.\nC2 exit A -> C3 pos (1,-1,0,2). CHEST 3 here (closed). exits abs: K(back to C2), B(local right), R(-> […]",
 "scratchpad_limit_chars": 9600
}
```
