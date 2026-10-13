"""Model-independent bounded context, with no retained intermediate reasoning."""

from collections import deque
from copy import deepcopy

from .corridors import OrientationMode
from .environment import EnvironmentConfig, OdometryMode


QUEST_RULES = """Explore the chambers and complete the quest: Key 1, Chest 1, subsequent
keys and chests in order, then the Artifact, then return to the starting chamber
and declare home. Key 1 is picked up automatically. Each opened chest contains
the next key; the last chest contains the Artifact. Keys are consumed on opening.
Use exactly one JSON action: {"action":"move","exit":2},
{"action":"open","object":1}, or {"action":"declare_home"}.
Exit and object numbers refer only to the current observation. Every action,
including an invalid one, consumes one step. A wrong home declaration after
acquiring the Artifact ends the episode in failure. Returning home does not
automatically end the episode."""

FOUR_D_RULES = """You move through 4-dimensional space. Your local directions are forward,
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
interactions. Intermediate reasoning is not retained.
Full-192 mode: all accumulated rotations are preserved, including passage
rotations. There are 192 possible orientations."""


QUALITATIVE_ODOMETRY = """Traversal observations report every rotation exactly, but distances only
qualitatively: a short distance is 1 or 2 units, some distance is 3 or 4 units,
and a long distance is 5 units or more."""


CHAIN_QUEST = """Explore the chambers and complete the quest: Key 1, Chest 1, subsequent
keys and chests in order, then the Artifact, then return to the starting chamber
and declare home. Key 1 is picked up automatically. Each opened chest contains
the next key; the last chest contains the Artifact. Keys are consumed on opening."""
SCATTERED_QUEST = """Explore the chambers and complete the quest: find the keys, open every chest,
then return to the starting chamber with the Artifact and declare home. Keys
lie in chambers and are picked up automatically when you enter. Each key opens
only the chest with the same number; chests may be opened in any order, and a
key is consumed on opening. Opening the last closed chest gives the Artifact."""
UNLABELED_CHESTS = """Chests are shown without their number: you learn which key a chest takes only
by trying to open it, and opening without the matching key is an invalid action."""


def world_rules(text: str, quest_mode: str = "chain", chest_labels_visible: bool = True) -> str:
    """Adapt the quest paragraph to the world's quest variant; unchanged for the default."""
    if quest_mode == "chain" and chest_labels_visible:
        return text
    if CHAIN_QUEST not in text:
        raise AssertionError("Quest paragraph not found in prompt")
    paragraph = SCATTERED_QUEST if quest_mode == "scattered" else CHAIN_QUEST
    if not chest_labels_visible:
        paragraph += "\n" + UNLABELED_CHESTS
    return text.replace(CHAIN_QUEST, paragraph)


def system_prompt(config: EnvironmentConfig) -> str:
    if config.orientation == OrientationMode.FULL_192:
        if config.odometry == OdometryMode.EXACT:
            return (QUEST_RULES + "\n" + FOUR_D_RULES
                    + "\nTraversal observations report every rotation and exact integral distance.")
        if config.odometry == OdometryMode.QUALITATIVE:
            return QUEST_RULES + "\n" + FOUR_D_RULES + "\n" + QUALITATIVE_ODOMETRY
        # Nothing about a passage is reported: neither its rotations nor its length.
        rules = FOUR_D_RULES.replace(
            "Passages may also rotate you without changing forward; every such rotation is\nreported.",
            "Passages may also bend and rotate you without changing forward; in\nTopology-Only mode none of these rotations is reported.")
        return (QUEST_RULES + "\n" + rules + "\nTopology-Only mode: traversal odometry is omitted, including "
                "passage lengths\nand rotations; you only observe each chamber on arrival.")
    rules = """Explore the chambers and complete the quest: Key 1, Chest 1, subsequent
keys and chests in order, then the Artifact, then return to the starting chamber
and declare home. Key 1 is picked up automatically. Each opened chest contains
the next key; the last chest contains the Artifact. Keys are consumed on opening.
Use exactly one JSON action: {"action":"move","exit":2},
{"action":"open","object":1}, or {"action":"declare_home"}.
Exit and object numbers refer only to the current observation. Every action,
including an invalid one, consumes one step. A wrong home declaration after
acquiring the Artifact ends the episode in failure. Returning home does not
automatically end the episode.
All directions are relative to your current frame. To enter an exit: forward
requires no turn; back requires two yaw-right quarter-turns; left/right require
yaw left/right; up/down require pitch up/down. Yaw left rotates forward toward
left; pitch up rotates forward toward up. Clockwise roll is viewed while looking
forward, and rotates your up toward your right (positive right-hand rotation
around forward). Forward always follows the passage; arrival preserves the final
orientation, with the passage just left behind you. No compass or coordinates
are supplied. Maintain your own map relative to your initial frame.
Your scratchpad is the only persistent free-form memory outside the retained
interactions. Intermediate reasoning is not retained."""
    if config.orientation == OrientationMode.GLOBAL_UP:
        rules += """
Global-up mode: on horizontal segments your up is stabilized to the initial up.
On vertical segments, up is inherited by a standard pitch from the last
horizontal heading; on a vertical U-turn this inherited up reverses. Stabilizing
rolls may follow departure or bend turns. Corridor twists are disabled."""
    elif config.orientation == OrientationMode.FULL_24:
        rules += "\nFull-24 mode: all accumulated roll is preserved, including passage twists."
    else:
        rules += "\nPlanar mode: movement remains horizontal, with no twists."
    if config.odometry == OdometryMode.EXACT:
        rules += "\nTraversal observations report every rotation and exact integral distance."
    elif config.odometry == OdometryMode.QUALITATIVE:
        rules += "\n" + QUALITATIVE_ODOMETRY
    else:
        rules += "\nTopology-Only mode: traversal odometry is omitted; use local observations."
    return rules


class BoundedMemory:
    def __init__(self, instructions: str, *, last_k: int = 4, max_chars: int = 4000):
        if type(last_k) is not int or type(max_chars) is not int or last_k < 0 or max_chars < 0:
            raise ValueError("Memory limits must be nonnegative integers")
        self.instructions = instructions
        self.max_chars = max_chars
        self._scratchpad = ""
        self._interactions: deque[dict] = deque(maxlen=last_k)

    @property
    def scratchpad(self) -> str:
        return self._scratchpad

    def update_scratchpad(self, text: str) -> None:
        if not isinstance(text, str):
            raise TypeError("Scratchpad must be text")
        if len(text) > self.max_chars:
            raise ValueError(f"Scratchpad exceeds {self.max_chars} Unicode code points")
        self._scratchpad = text

    def record(self, action: object, observation: dict) -> None:
        # Only the structured action is persistent, never a model's reasoning field.
        visible_action = ({key: value for key, value in action.items()
                           if key in {"action", "exit", "object"}} if isinstance(action, dict) else None)
        self._interactions.append(deepcopy({"action": visible_action, "observation": observation}))

    def context(self, current: dict) -> dict:
        return deepcopy({
            "system": self.instructions,
            "inventory": current["inventory"],
            "current_observation": current,
            "last_interactions": list(self._interactions),
            "scratchpad": self._scratchpad,
            "scratchpad_limit_chars": self.max_chars,
        })
