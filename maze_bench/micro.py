"""Two ten-room fixtures sharing cells, topology, landmarks and quest placement."""

from .corridors import Corridor, Twist
from .world import Edge, Room, World

SCENARIOS = ("twisted-cube", "bent-return")


def micro_world(name: str = "twisted-cube") -> World:
    if name not in SCENARIOS:
        raise ValueError(f"Unknown micro-environment: {name}")
    rooms = (
        Room("A", (0, 0, 0), "A chamber with a cracked stone bowl."),
        Room("B", (3, 0, 0), "A chamber with a copper bell."),
        Room("C", (3, 3, 0), "A chamber with a blue ceramic fish.", chest=1),
        Room("D", (0, 3, 0), "A chamber with a forked wooden pillar."),
        Room("E", (0, 0, 3), "A chamber with a silver mesh screen."),
        Room("F", (3, 0, 3), "A chamber with a red glass vase."),
        Room("G", (3, 3, 3), "A chamber with a spiral stone carving.", first_key=True),
        Room("H", (0, 3, 3), "A chamber with a bronze animal mask."),
        Room("I", (-3, 3, 0), "A chamber with a white marble ring.", chest=2),
        Room("J", (-3, 0, 3), "A chamber with a green tiled niche."),
    )
    positions = {room.id: room.position for room in rooms}
    edges = []
    for source, target in (("A", "B"), ("B", "C"), ("C", "D"), ("D", "A"),
                           ("E", "F"), ("F", "G"), ("G", "H"), ("H", "E"),
                           ("A", "E"), ("B", "F"), ("C", "G"), ("D", "H"), ("D", "I")):
        start, end = positions[source], positions[target]
        direction = tuple((b - a) // 3 for a, b in zip(start, end, strict=True))
        cells = tuple(tuple(a + step * d for a, d in zip(start, direction, strict=True))
                      for step in range(4))
        twists = (Twist(0, 1),) if (source, target) == ("B", "C") else ()
        if (source, target) == ("E", "F"):
            twists = (Twist(1, -1),)
        if name == "bent-return" and (source, target) == ("C", "G"):
            twists = (Twist(0, -1), Twist(2, 1))
        edges.append(Edge(source + target, source, target, Corridor(cells, twists)))
    # A bent spur: horizontal, vertical, horizontal, with twists at corners.
    spur = ((0, 0, 3), (-1, 0, 3), (-1, 0, 4), (-2, 0, 4),
            (-3, 0, 4), (-3, 0, 3))
    twists = ((Twist(0, 1), Twist(3, -1)) if name == "bent-return" else (Twist(1, 1),))
    edges.append(Edge("EJ", "E", "J", Corridor(spur, twists)))
    return World(rooms, tuple(edges), "A", name=name)


# Engine-private scripted demonstration, deliberately not an agent baseline.
# Both chests are seen before their keys; EJ is traversed in both directions.
DEMO_ROUTE = ("B", "C", "D", "I", "D", "A", "E", "J", "E", "F", "G", "C",
              "open", "D", "I", "open", "D", "A", "declare_home")
